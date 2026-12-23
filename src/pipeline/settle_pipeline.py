from __future__ import annotations

import argparse
import time
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session as OrmSession

from src.storage.db import get_state_engine, BetTicket, save_race_result, RaceResult
from src.results.fetch_results import RaceCancelledError, fetch_race_result, refund_tickets, settle_tickets
from src.reporting.report import session_report, daily_report, session_breakdown, cumulative_report, format_report, CUMULATIVE_START, experiment_report, format_experiment
from src.notify.notifier import notify_console, notify_discord


KINDS = (("rule", "江戸川・津"), ("main", "本予想"))


def race_review(engine, target_date: date, session_name: str, kind: str = "rule") -> str | None:
    rows = race_rows(engine, target_date, session_name, kind)
    if not rows:
        return None
    lines = ["【レース振り返り】"]
    for r in rows:
        if r["status"] == "wait":
            lines.append(f"{r['name']} 結果待ち")
        elif r["status"] == "hit":
            lines.append(f"{r['name']} {r['order']} 的中🎯 {r['payout']:,}円")
        else:
            lines.append(f"{r['name']} {r['order']} ハズレ")
    return "\n".join(lines)


def yen_s(v: int) -> str:
    return f"{v:+,}"


def race_rows(engine, target_date: date, session_name: str, kind: str = "rule") -> list[dict]:
    """セッションの各レースの振り返り(結果の3連単と、的中なら払戻額)。

    例:
      丸亀1R 136 ハズレ
      浜名湖3R 165 的中🎯 12,600円
    """
    import json
    import os
    from src.pipeline.session_pipeline import STADIUM_NAMES, plan_path

    with OrmSession(engine) as db:
        tickets = list(db.scalars(select(BetTicket).where(
            BetTicket.race_date == str(target_date), BetTicket.session == session_name)).all())
        results = {
            (str(r.stadium_code).zfill(2), r.race_number): r.finish_order
            for r in db.scalars(select(RaceResult).where(RaceResult.race_date == str(target_date)))
        }
    if not tickets:
        return []

    from src.reporting.report import _main_only
    tickets = _main_only(tickets, kind)
    if not tickets:
        return []
    races: dict = {}
    for t in tickets:
        races.setdefault((str(t.stadium_code).zfill(2), t.race_number), []).append(t)

    deadlines = {}
    for path in (plan_path(target_date, session_name), os.path.join("plans", f"{target_date}_rules.json")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for r in json.load(f):
                    deadlines.setdefault((r["stadium_code"], r["race_number"]), r.get("deadline") or "")

    out = []
    for key in sorted(races, key=lambda k: (deadlines.get(k, "99:99"), k)):
        ts = races[key]
        status = "wait" if any(t.result is None for t in ts) else (
            "hit" if any(t.result == "hit" for t in ts) else
            "refund" if all(t.result == "refund" for t in ts) else "miss")
        # 2026-11-21夜 ご主人様「収支報告は各レースごとに出す事！俺が分析出来ないよ！」: 3連単・3連複を分けて出す
        tan = [t for t in ts if t.bet_type != "gen_trio"]
        tri = [t for t in ts if t.bet_type == "gen_trio"]
        def _part(xs):
            if not xs:
                return None
            if any(t.result is None for t in xs):
                return "待ち"
            pr = sum(t.payout or 0 for t in xs) - sum(t.amount for t in xs)
            hit = any(t.result == "hit" for t in xs)
            return ("○" if hit else "返" if all(t.result == "refund" for t in xs) else "×") + (yen_s(pr) if hit else "")
        out.append({"name": f"{STADIUM_NAMES.get(key[0], key[0])}{key[1]}R",
                     "order": (results.get(key) or "").replace("-", ""),
                     "stake": sum(t.amount for t in ts),
                     "payout": sum(t.payout or 0 for t in ts), "status": status,
                     "tan": _part(tan), "trio": _part(tri),
                     "buy": " ".join(t.combination for t in tan) + (f" / {tri[0].combination}" if tri else ""),
                     # 2026-10-22: 当たった買い目の100円あたり払戻(30倍以上なら大穴として目立たせる)
                     "hit_per100": max((int((t.payout or 0) * 100 / t.amount) for t in ts
                                        if t.result == "hit" and t.amount), default=0)})
    return out


def koro_message(engine, target_date: date, bt: str = "v_koro", goal: int = 2, title: str = "コロガシ(練習・紙上)") -> str | None:
    """2026-11-21夜 ご主人様「コロガシも出す事！俺が分析出来ないよ！」: その日のコロガシをレースごとに(紙上)。
    2026-11-22 ご主人様「各レースごとに出す事！」「見づらい！表にして！」: 1レース1行の収支表と、1レース1行の買い目表。"""
    from src.pipeline.session_pipeline import STADIUM_NAMES
    from src.reporting.discord_format import table
    with OrmSession(engine) as db:
        ts = list(db.scalars(select(BetTicket).where(
            BetTicket.race_date == str(target_date), BetTicket.bet_type == bt)).all())
        results = {(str(r.stadium_code).zfill(2), r.race_number): r.finish_order
                   for r in db.scalars(select(RaceResult).where(RaceResult.race_date == str(target_date)))}
    if not ts:
        return None
    races: dict = {}
    for t in sorted(ts, key=lambda t: (t.created_at, t.id)):
        races.setdefault((str(t.stadium_code).zfill(2), t.race_number), []).append(t)
    rows, brows, chain, new_money, inv, ret, best = [], [], 0, 0, 0, 0, 0
    riding = 0  # 次のレースへ転がし中のお金(まだ手元に無い)
    # 前日から持ち越した連チャンは、その続きから数える(11/24は徳山4Rが2戦目なのに1戦目と出ていた)
    try:
        import json as _json, os as _os
        from src.tools import korogashi as _K
        _cfg = {c["bt"]: c for c in (_K.KORO, _K.KORO_S, _K.KORO_T2, _K.YUME, _K.YUME_S)}.get(bt, _K.KORO)
        _p = _os.path.join(_cfg["dir"], f"{target_date}.json")
        if _os.path.exists(_p):
            _st = _json.load(open(_p, encoding="utf-8"))
            if _st.get("carried_from"):
                chain = int(_st.get("carried_chain", 1))
    except Exception as e:
        print(f"コロガシの持ち越し確認の失敗: {e}")
    for key, xs in races.items():
        stake = sum(t.amount for t in xs)
        pay = sum(t.payout or 0 for t in xs)
        n = chain + 1
        if n == 1:
            new_money += stake
        name = f"{STADIUM_NAMES.get(key[0], key[0])}{key[1]}R"
        brows.append([name] + [x for t in xs for x in (t.combination, f"{t.amount:,}")])
        order = (results.get(key) or "-").replace("-", "")
        if any(t.result is None for t in xs):
            rows.append([name, str(n), order, f"{stake:,}", "-", "-", "⏳"])
            riding = stake
            continue
        inv += stake
        ret += pay
        riding = 0
        if any(t.result == "hit" for t in xs):
            chain += 1
            best = max(best, chain)
            mark = f"🎉{goal}連成功" if chain >= goal else "○次へ"
            if chain >= goal:
                chain = 0
            else:
                riding = pay
        elif all(t.result == "refund" for t in xs):
            mark, chain = "返還", 0
        else:
            mark, chain = "×", 0
        rows.append([name, str(n), order, f"{stake:,}", f"{pay:,}", f"{pay - stake:+,}", mark])
    # 2026-11-27 ご主人様「コロガシは1500円×4で6000円じゃない？」: 投資・払戻の合計は転がしたお金を何度も数えて
    # 紛らわしい(11/27 投資14,100・回収率203%)。合計は「元手 → 手元 → 利益」で出す。
    # 利益 = 払戻の合計 − 賭けた額の合計(転がした分は打ち消し合う)。手元 = 元手 + 利益 − 転がし中
    profit = ret - inv
    hand = new_money + profit - riding
    w = max(len(r) for r in brows)
    brows = [r + [""] * (w - len(r)) for r in brows]
    bh = ["レース"] + ["買い目", "金額"] * ((w - 1) // 2)
    lines = [f"**🎲 {title} {target_date.month}/{target_date.day}**",
             table(["レース", "戦", "結果", "投資", "払戻", "収支", ""], rows),
             (f"**元手 {new_money:,}円 → 手元 {hand:,}円 + 転がし中 {riding:,}円 → 利益 {profit:+,}円**"
              f"\n(転がし中は次のレースで精算。外れれば利益は {hand - new_money:+,}円)" if riding else
              f"**元手 {new_money:,}円 → 手元 {hand:,}円 → 利益 {profit:+,}円**"
              + (f"(元手の{hand / new_money * 100:.0f}%)" if new_money else ""))
             + f"\n最高{best}連チャン",
             "**買い目**",
             table(bh, brows)]
    return "\n".join(lines)


def run_settle(session_name: str, target_date: date | None = None, is_last_session_of_day: bool = False,
               quiet: bool = False) -> None:
    # date.today()はサーバー(GitHub Actions)のUTC時刻を使ってしまい、
    # 日本時間とズレて前日/翌日の日付になることがあるため、
    # 明示的に日本時間(JST)の「今日」を使う。
    target_date = target_date or datetime.now(ZoneInfo("Asia/Tokyo")).date()
    engine = get_state_engine()

    session_name_ja = {"morning": "モーニング", "day": "デイ", "nighter": "ナイター"}.get(session_name, session_name)

    # 2026-11-10 ご主人様「今日の万舟は練習。データに入れない」: 11/10の荒天万舟枠は練習扱い(集計外)に付け替える
    try:
        from sqlalchemy import text
        with engine.begin() as con:
            con.execute(text("update bet_tickets set bet_type='v_are_p' where bet_type='v_are' and race_date='2026-11-10'"))
    except Exception as e:
        print(f"練習扱いへの付け替え失敗: {e}")

    with OrmSession(engine) as db:
        # セッションに関係なく、その日の未確定の買い目をすべて精算する
        # (展示後予想にしたことで、セッションの精算時刻より後に締切の
        # レースもあるため。取りこぼしは次の精算で拾われる)
        stmt = select(BetTicket).where(
            BetTicket.race_date == str(target_date),
            BetTicket.result.is_(None),
        )
        pending_tickets = list(db.scalars(stmt).all())

        races = {}
        for t in pending_tickets:
            races.setdefault((t.stadium_code, t.race_number), []).append(t)

        for (stadium_code, race_number), tickets in races.items():
            try:
                result = fetch_race_result(target_date, stadium_code, race_number)
            except RaceCancelledError as e:
                # 2026-11-21 ご主人様「返還も計算に入れるんだよ」: 中止レースの買い目は全部返還
                refund_tickets(tickets)
                print(f"{e} → 買い目{len(tickets)}点を返還")
                continue
            except Exception as e:
                print(f"結果取得失敗 {stadium_code=} {race_number=}: {e}")
                continue
            settle_tickets(tickets, result)
            if result.refund_boats:
                from src.results.refund import save as save_refund
                save_refund(target_date, stadium_code, race_number, result.refund_boats)
            save_race_result(engine, RaceResult(
                race_date=target_date,
                stadium_code=stadium_code,
                race_number=race_number,
                finish_order=result.finish_order,
                trifecta_payout=result.trifecta_payout,
            ))
        db.commit()

    # 2026-12-23 ご主人様「何をしても良いけど回収率上げろよ！」(精算漏れの直し): 22時のナイター精算より後に締切の
    # レース(12/21 若松12R・12/22 若松11R/12R)が精算されずに残っていた。23:10頃にもう一度、通知なしで精算だけ行う(--late)
    if quiet:
        print(f"{target_date} 遅いレースの精算だけ(通知なし) 対象{len(races)}R")
        return

    # 2026-10-14 ご主人様指示: セッションごとの報告は本予想だけ。
    # 江戸川・津と検証枠は、ナイター後の最終収支報告でまとめて出す。
    # 2026-10-17 ご主人様指示: 見やすく・分析しやすい表示に作り直し
    from src.reporting.discord_format import session_message
    summary = session_report(engine, target_date, session_name, "main")
    report = session_message(session_name_ja, f"{target_date.month}/{target_date.day}", summary,
                             race_rows(engine, target_date, session_name, "main"))
    notify_console(report)
    notify_discord(report)
    # 2026-12-13 ご主人様「夢は辞めるか!」: 12/14から夢コロガシ(v_koro3)は紙上の記録だけなので、夜の報告に出さない
    _koro_kinds = [{}] + ([{"bt": "v_koro3", "goal": 3, "title": "夢コロガシ(10,000円・3連チャン目標・紙上)"}]
                          if str(target_date) < "2026-12-14" else [])
    for _kargs in _koro_kinds:
        try:
            km = koro_message(engine, target_date, **_kargs)
            if km:
                time.sleep(1.2)
                notify_console(km)
                notify_discord(km)
        except Exception as e:
            print(f"コロガシ報告の失敗: {e}")

    if is_last_session_of_day:
        # 2026-10-17 ご主人様指示: 最終振り返りはモーニング・デイ・ナイター・合計の収支を出す
        msgs = [session_breakdown(engine, target_date, "main")]  # 当日・累積・日別推移を1通で
        # 2026-12-08 ご主人様「今日から実験枠の報告は終了とする！但しデータとしては蓄積するように!」:
        # 検証枠・実験枠のまとめ(verify_summary)はDiscordに出さない。紙上の記録(bet_tickets)はこれまでどおり続ける
        # msgs.append(verify_summary(engine, target_date))
        # 2026-10-22 ご主人様指示: 予想屋さん(スクショから書き起こした分)も今日の収支に出す
        # 2026-11-04 ご主人様指示で予想屋さんの収支報告はやめる
        for msg in msgs:
            notify_console(msg)
            notify_discord(msg)
            time.sleep(1.2)


# 本予想への昇格ライン(2026-10-14 ご主人様と決定): 10/14以降で 30R以上・的中3R以上・回収率115%以上
PROMOTE_SINCE = date(2026, 10, 14)
PROMOTE_MIN_RACES, PROMOTE_MIN_HITS, PROMOTE_MIN_RATE = 30, 3, 115.0


def verify_summary(engine, target_date: date) -> str:
    """検証枠(紙上)の10/14以降の累積を1通にまとめ、昇格ラインを満たした枠に印を付ける。"""
    from src.pipeline.final_pipeline import VERIFY_RULES
    from src.reporting.report import cumulative_report as _cum
    from src.reporting.discord_format import verify_message
    S = PROMOTE_SINCE

    # 2026-10-20 ご主人様指示: 本日分と累積を並べて出す
    def item(title, *args):
        r = experiment_report(engine, target_date, *args, since=S)
        today = experiment_report(engine, target_date, *args, since=target_date)
        ok = (r["races"] >= PROMOTE_MIN_RACES and r["hit_races"] >= PROMOTE_MIN_HITS
              and r["recovery_rate"] >= PROMOTE_MIN_RATE)
        return (title, r, ok, today)

    items = [
        # 江戸川 B級1〜4R 1-456-456 は 2026-11-06 停止(新システムへ)
        # 津の2枠は 2026-10-17 停止(万舟頼みで実力なし)
    ]
    for bt, *_rest, title in VERIFY_RULES:
        items.append(item(title, bt))
    from src.pipeline.final_pipeline import WIND_RULES, WEATHER_RULES
    from src.pipeline.final_pipeline import MANSHU_RULES
    from src.pipeline.final_pipeline import OUTER_RULES, LIKELY_RULES, BOX456_RULES, BOX1456_RULES, EDO15_RULES, VENUE_RULES, AI3_RULES, ARE_RULES, KORO_RULES, WATCH_RULES, MINAMO_RULES, HIT80_RULES, NEW_IDEA_RULES
    for bt, title in MANSHU_RULES + OUTER_RULES + [(b, t) for b, _c, _th, t in LIKELY_RULES] + BOX456_RULES + BOX1456_RULES + EDO15_RULES + VENUE_RULES + AI3_RULES + ARE_RULES + KORO_RULES + WATCH_RULES + MINAMO_RULES + HIT80_RULES + NEW_IDEA_RULES:
        items.append(item(title, bt))
    for bt, _st, _w, _c, title in WIND_RULES + WEATHER_RULES:
        items.append(item(title, bt))
    items.append(item("実験枠(モデル期待値)", "exp"))
    items.append(item("実験枠② 見落とし補正AI(割安度0.9以上)", "exp2"))
    rule = _cum(engine, target_date, "rule")
    extra = (f"(参考)江戸川・津 旧本番ルール: {rule['race_count']}R 的中{rule['hit_race_count']}R "
             f"回収率{rule['recovery_rate']:.0f}%")
    return verify_message(f"{S.month}/{S.day}", f"{target_date.month}/{target_date.day}",
                          f"昇格ライン: {PROMOTE_MIN_RACES}R以上・的中{PROMOTE_MIN_HITS}R以上・回収率{PROMOTE_MIN_RATE:.0f}%以上",
                          items, extra)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", choices=["morning", "day", "nighter"], required=True)
    parser.add_argument("--last-of-day", action="store_true")
    parser.add_argument("--date", default=None, help="精算する日(YYYY-MM-DD)。省略時は日本時間の今日")
    parser.add_argument("--late", action="store_true", help="精算だけして通知しない(22時より後のレース用)")
    args = parser.parse_args()
    run_settle(args.session, target_date=date.fromisoformat(args.date) if args.date else None,
               is_last_session_of_day=args.last_of_day, quiet=args.late)
