from __future__ import annotations

import argparse
import os
import time
from datetime import date, datetime
from zoneinfo import ZoneInfo

import lightgbm as lgb
import pandas as pd

from src.collectors.official_site import (
    fetch_today_stadiums,
    fetch_race_card,
    fetch_odds_3rentan,
    fetch_race_deadline_times,
    fetch_before_info,
)
from src.storage.db import get_engine, get_state_engine, init_db, save_entries, save_bet_tickets, BetTicket
from src.features.build_features import build_feature_dataframe
from src.models.predict import predict_win_probabilities, add_original_index
from src.betting.allocation import build_bet_plan
from src.notify.notifier import notify_console, notify_discord

SESSION_RACE_NUMBERS = {
    "morning": range(1, 11),
    "day": range(1, 11),
    "nighter": range(1, 13),
}

STADIUM_NAMES = {
    "01": "桐生", "02": "戸田", "03": "江戸川", "04": "平和島",
    "05": "多摩川", "06": "浜名湖", "07": "蒲郡", "08": "常滑",
    "09": "津", "10": "三国", "11": "びわこ", "12": "住之江",
    "13": "尼崎", "14": "鳴門", "15": "丸亀", "16": "児島",
    "17": "宮島", "18": "徳山", "19": "下関", "20": "若松",
    "21": "芦屋", "22": "福岡", "23": "唐津", "24": "大村",
}


def build_message(
    session_name_ja: str,
    stadium_name: str,
    race_number: int,
    bet_plans,
    deadline_time: str | None = None,
) -> str:
    now_str = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%H:%M")
    stake_total = sum(plan.stake for plan in bet_plans)

    combo_lines = "\n".join(
        f"・{plan.category} {plan.combination}：{plan.stake}円"
        + (f"（{plan.odds}倍）" if plan.odds is not None else "（オッズ取得失敗）")
        for plan in bet_plans
    )

    # 「1号艇が軸」などが買い目ごとに重複して並ばないよう、要素単位でまとめる
    unique_reasons = []
    for plan in bet_plans:
        for part in plan.reason.split(" / "):
            if part and part not in unique_reasons:
                unique_reasons.append(part)
    reason_text = " / ".join(unique_reasons)

    race_header = f"{stadium_name}{race_number}R"
    if deadline_time:
        race_header += f"（締切{deadline_time}）"

    return (
        f"【{now_str} 予想生成】\n\n"
        f"{session_name_ja}　{race_header}\n\n"
        f"{combo_lines}\n\n"
        f"投資：{stake_total}円／{len(bet_plans)}点\n\n"
        f"根拠\n{reason_text}"
    )


def run_session(
    session_name: str,
    target_date: date | None = None,
    model_path: str = "model.txt",
    db_path: str = "boatrace.db",
    max_races: int | None = 7,
    plan_only: bool = True,
) -> None:
    """
    plan_only=True(既定): セッション開始時は「どのレースを狙うか」だけを
    厳選して plans/日付_セッション.json に保存し、Discordに一覧を流す。
    実際の買い目は締切直前に final_pipeline が展示タイム・直前オッズ込みで
    予想し直して通知する(2026-10-10〜 的中率アップのため)。
    plan_only=False: 従来どおりこの場で買い目を確定・通知する。
    """
    # date.today()はサーバー(GitHub Actions)のUTC時刻を使ってしまい、
    # 日本時間とズレて前日/翌日の日付になることがあるため、
    # 明示的に日本時間(JST)の「今日」を使う。
    target_date = target_date or datetime.now(ZoneInfo("Asia/Tokyo")).date()

    engine = get_engine(db_path)
    init_db(engine)
    session_name_ja = {"morning": "モーニング", "day": "デイ", "nighter": "ナイター"}.get(session_name, session_name)

    stadium_codes = fetch_today_stadiums(target_date, session=session_name)

    if not os.path.exists(model_path):
        print(f"モデルファイルが見つかりません: {model_path} セッションを中断します。")
        return
    model = lgb.Booster(model_file=model_path)

    # 厳選ロジック: 全レースをいったんここに貯めて、モデルの確信度(本命の
    # 予測確率)が高い順に上位 max_races 件だけ後段で通知・ベットする。
    # (stadium_code, race_number, stadium_name, bet_plans, deadline_time, score)
    race_candidates: list[tuple[str, int, str, list, str | None, float]] = []

    for stadium in stadium_codes:
        stadium_code = stadium["stadium_code"]

        fetched_race_numbers = []
        for race_number in SESSION_RACE_NUMBERS[session_name]:
            try:
                card = fetch_race_card(stadium_code, race_number, target_date)
            except Exception as e:
                print(f"取得失敗 {stadium_code=} {race_number=}: {e}")
                continue

            try:
                before_info = fetch_before_info(stadium_code, race_number, target_date)
            except Exception as e:
                print(f"直前情報取得失敗 {stadium_code=} {race_number=}: {e}")
                before_info = None

            entries = to_race_entries(card, target_date, stadium_code, race_number, before_info=before_info)
            print(f"抽出結果: {len(entries)}件 中身={entries[:1]}")
            save_entries(engine, entries)
            fetched_race_numbers.append(race_number)

        if not fetched_race_numbers:
            continue

        df = build_feature_dataframe(engine, race_date=target_date)

        # exhibition_time/tilt/start_timingがDB上は文字列(object型)で
        # 保存されてしまい、LightGBMの予測時に
        # "pandas dtypes must be int, float or bool" で全滅する問題への対処。
        # 数値化できない値はNaNにしてモデル側の欠損値処理に任せる。
        for col in ("exhibition_time", "tilt", "start_timing"):
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # fetch_today_stadiums が開催時間帯判定のために既に取得済みなので使い回す
        # (無ければ念のためここで取り直す)
        deadline_times = stadium.get("deadline_times") or {}
        if not deadline_times:
            try:
                deadline_times = fetch_race_deadline_times(stadium_code, target_date)
            except Exception as e:
                print(f"締切予定時刻取得失敗 {stadium_code=}: {e}")
                deadline_times = {}

        for race_number in fetched_race_numbers:
            race_df = df[
                (df.stadium_code == stadium_code) & (df.race_number == race_number)
            ]
            if race_df.empty:
                print(f"race_df空 stadium_code={stadium_code} race_number={race_number} df全体件数={len(df)}")
                continue

            try:
                odds_map = fetch_odds_3rentan(stadium_code, race_number, target_date)
            except Exception as e:
                print(f"オッズ取得失敗 {stadium_code=} {race_number=}: {e}")
                odds_map = {}

            try:
                predicted = predict_win_probabilities(model, race_df)
                indexed = add_original_index(predicted)
                bet_plans = build_bet_plan(
                    indexed,
                    total_stake=1000,
                    odds_map=odds_map,
                )
            except Exception as e:
                print(f"予想/買い目生成失敗 {stadium_code=} {race_number=}: {e}")
                continue

            print(f"買い目件数: {len(bet_plans)}件 indexed件数={len(indexed)}")

            stadium_name = STADIUM_NAMES.get(stadium_code, stadium_code)

            # 見送り(買い目が0件)のレースは厳選対象にも入れない。
            if not bet_plans:
                print(f"【{session_name_ja} {stadium_name} {race_number}R】見送りのため候補外")
                continue

            # 厳選スコア = このレースの買い目の中で最も期待値(確率×オッズ)が
            # 高い点の期待値。以前は「本命の予測確率」で選んでいたが、それだと
            # オッズが低い(=当たっても儲からない)本命系のレースばかり選んで
            # しまい、回収率が伸びなかった(2026-10-09発覚)。
            # オッズが取れていない点しか無いレースは、確率を期待値の代わりに
            # 使う(オッズ未取得時のフォールバック。スケールが異なり厳密な
            # 比較にはならないが、他に手がかりが無いための次善策)。
            # 厳選スコア = このレースの的中確率(買い目の予測確率の合計)。
            # 「まずは的中率を上げる」方針(2026-10-10)。
            score = sum(plan.predicted_prob for plan in bet_plans) / 100

            race_candidates.append((
                stadium_code,
                race_number,
                stadium_name,
                bet_plans,
                deadline_times.get(race_number),
                score,
            ))

    # 確信度(本命の予測確率)が高い順に並べ、上位 max_races 件だけを採用する。
    # max_races が None の場合は厳選せず全レースを対象にする(従来挙動)。
    race_candidates.sort(key=lambda c: c[5], reverse=True)
    selected = race_candidates if max_races is None else race_candidates[:max_races]
    # 2026-10-12 再構築: 本番は「会場×1号艇の級」の条件ルール(江戸川・津)だけ。
    # 汎用モデルの厳選レース(gen)は紙上の参考枠として記録を続ける。
    gen_keys = {(c[0], c[1]) for c in selected}
    rule_races = [c for c in race_candidates if c[0] in RULE_STADIUMS]
    selected = sorted(rule_races, key=lambda c: c[4] or "99:99")
    skipped_count = len(race_candidates) - len(selected)
    print(
        f"厳選結果: 候補{len(race_candidates)}レース中 "
        f"{len(selected)}レースを採用 ({skipped_count}レースを見送り)"
    )

    if plan_only:
        # 2027-01-02: 開催場があるのに候補0R(出走表がまだ出ていない深夜など)の時は保存しない。
        # 空のファイルが残ると見張りが当日の厳選を飛ばし、そのセッションの本予想が全滅する。
        if not race_candidates and stadium_codes:
            print(f"開催{len(stadium_codes)}場なのに候補0R → 厳選を保存しない(後で取り直す)")
            return
        save_plan(target_date, session_name, selected, race_candidates, gen_keys)
        # 2026-10-14: 江戸川・津は検証扱いになったため、セッション開始時の案内はDiscordに流さない
        notify_console(f"【{session_name_ja}】江戸川・津の対象 {len(selected)}R")
        return

    if not selected:
        msg = f"【{session_name_ja}】買い目を組めるレースが無いため、全レース見送り"
        notify_console(msg)
        try:
            notify_discord(msg)
        except Exception as e:
            print(f"通知失敗: {e}")

    all_tickets: list[BetTicket] = []
    for stadium_code, race_number, stadium_name, bet_plans, deadline_time, score in selected:
        for plan in bet_plans:
            ticket = BetTicket(
                race_date=target_date,
                session=session_name,
                stadium_code=stadium_code,
                race_number=race_number,
                combination=plan.combination,
                amount=plan.stake,
            )
            all_tickets.append(ticket)

        message = build_message(
            session_name_ja,
            stadium_name,
            race_number,
            bet_plans,
            deadline_time=deadline_time,
        )
        try:
            notify_console(message)
            notify_discord(message)
            # Discordのレート制限(429)を避けるため、通知の間隔を空ける
            time.sleep(1.2)
        except Exception as e:
            print(f"通知失敗 {stadium_code=} {race_number=}: {e}")

    if all_tickets:
        save_bet_tickets(get_state_engine(), all_tickets)


def plan_path(target_date: date, session_name: str) -> str:
    return os.path.join("plans", f"{target_date}_{session_name}.json")


RULE_STADIUMS = ("03", "09")  # 江戸川・津


def save_plan(target_date: date, session_name: str, selected, candidates=None, gen_keys=None) -> None:
    """厳選レース(main=True)に加え、実験枠の検証用に残りの候補(main=False)も保存する。"""
    import json
    os.makedirs("plans", exist_ok=True)
    main_keys = {(c[0], c[1]) for c in selected}
    data = [
        {
            "stadium_code": stadium_code,
            "race_number": race_number,
            "stadium_name": stadium_name,
            "deadline": deadline_time,
            "score": round(score, 4),
            "main": (stadium_code, race_number) in main_keys,
            "gen": (stadium_code, race_number) in (gen_keys or set()),
        }
        for stadium_code, race_number, stadium_name, _plans, deadline_time, score in (candidates or selected)
    ]
    with open(plan_path(target_date, session_name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"厳選レースを保存: {plan_path(target_date, session_name)} ({len(data)}R)")


def to_race_entries(card, target_date, stadium_code, race_number, before_info=None):
    from src.storage.db import RaceEntry

    def g(obj, *names, default=None):
        for name in names:
            if isinstance(obj, dict):
                if name in obj:
                    return obj[name]
            elif hasattr(obj, name):
                return getattr(obj, name)
        return default

    entries = []
    odds_by_lane = {g(o, "lane_number", "boat_number", default=None): g(o, "odds", default=None) for o in card.get("odds", [])}
    # before_infoはcardの中身ではなく、fetch_before_info()で別途取得した
    # 直前情報(展示タイム/チルト)をrun_session側から渡してもらう。
    before_by_lane = {
        g(b, "lane_number", "boat_number", "pit_number", "lane", default=None): b
        for b in (before_info or [])
    }

    for entry in card.get("racers", []):
        lane = g(entry, "lane", "lane_number", "boat_number", "pit_number")
        before = before_by_lane.get(lane)
        entries.append(RaceEntry(
            race_date=target_date,
            stadium_code=stadium_code,
            race_number=race_number,
            lane_number=lane,
            racer_id=g(entry, "racer_registration_number", "racer_id", "number"),
            national_win_rate=g(entry, "national_win_rate"),
            local_win_rate=g(entry, "local_win_rate"),
            motor_2rate=g(entry, "motor_2nd_place_rate", "motor_2rate"),
            boat_2rate=g(entry, "boat_2nd_place_rate", "boat_2rate"),
            exhibition_time=g(before, "exhibition_time") if before else None,
            tilt=g(before, "tilt") if before else None,
            start_timing=g(before, "start_timing", "average_start_timing") if before else None,
            win_odds=odds_by_lane.get(lane),
            finish_position=None,
        ))
    return entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", choices=["morning", "day", "nighter"], required=True)
    parser.add_argument("--action", choices=["predict", "settle"], default="predict")
    parser.add_argument(
        "--max-races",
        type=int,
        default=7,
        help="1セッションあたり厳選して採用するレース数(3セッションで1日最大21R。バックテストで1日20R前後が最も回収率が良かった)(0以下を指定すると厳選せず全レース対象)",
    )
    parser.add_argument("--immediate", action="store_true", help="展示を待たずにこの場で買い目を確定する(旧方式)")
    # 2026-12-26: 見張りの裏で走る厳選が、見張りの git checkout/pull で boatrace.db が差し替わると
    # 「attempt to write a readonly database」で落ちていた(12/24〜12/26 デイの厳選が全滅)。見張りからは写しを渡す
    parser.add_argument("--db", default="boatrace.db", help="使う boatrace.db のパス")
    args = parser.parse_args()

    if args.action == "settle":
        print("settleアクションは未実装です。結果照合・回収率集計ロジックを別途実装する必要があります。")
    else:
        max_races = args.max_races if args.max_races and args.max_races > 0 else None
        run_session(args.session, model_path="model.txt", db_path=args.db, max_races=max_races, plan_only=not args.immediate)
