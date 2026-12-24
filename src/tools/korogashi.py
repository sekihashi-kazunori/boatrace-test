"""コロガシの練習(2026-11-10 ご主人様「Sレースで2連チャンの練習してみるか」・紙上・集計外)。

1戦目は自信Sの本予想レースで、10,000円から転がす(2026-11-27夜 ご主人様「これからコロガシ2連ちゃんは1万で行きましょう」。それまでは1,500円)。
  1戦目: 本予想と同じ鉄板6点+穴1点を10,000円で
  当たったら、払戻を全部、次の自信Sの本予想レースで2戦目(2026-12-07夜から。それまでは自信を問わなかった)。2連勝したら成功として記録し、10,000円からやり直し
  (2026-11-23 ご主人様「コロガシは必ずやりなさい！1レースやって2レース目をやらないなんてお門違い」。
   その日に本予想レースが残っていなければ、翌日の最初の本予想レースへ持ち越す)
  外れたら失敗として記録し、次の自信Sのレースで10,000円からやり直し
前のコロガシのレースの結果がまだ出ていない時は、そのレースは見送る(次の本予想レースで)。
状態は plans/korogashi/日付.json。買い目は bet_type "v_koro"(紙上・集計外)。
"""
from __future__ import annotations

import json
import os
from datetime import date

DIR = os.path.join("plans", "korogashi")
START = 10000  # 2026-11-27夜 ご主人様「これからコロガシ2連ちゃんは1万で行きましょう」(11/27までは1,500円)
GOAL = 2  # 2連チャン

# 2026-11-25 ご主人様「10000円を3回くらいコロガシすれば500万くらいになるんじゃ無い？」「やってみるか！」:
# 夢コロガシ(紙上・集計外)。1戦目は自信Sの本予想レースで10,000円、当たれば払戻を全部次の本予想レースへ、3連チャンで成功。
# 普通のコロガシと同じレース・同じ買い目で並べて記録する(状態は plans/korogashi_yume/日付.json、bet_type "v_koro3")
# 2026-12-07夜 ご主人様「コロガシの時はSのレースで！」: 通常のコロガシ(2連チャン)も2戦目を自信Sのレースだけで買う(s_only)。
# 当たった払戻は次の自信Sまで持ち越す(その日に無ければ翌日の自信Sへ。通常のコロガシは日またぎの持ち越しあり)
# 2026-12-09夜 ご主人様「大きく儲けるシステムだからコロガシで確実な利益を出そう！」→ 比較表を見て「良いよ!」:
# 通常のコロガシ(v_koro)は、自信Sだけでなく本予想の全レースで買う(1戦目も2戦目も)。比較(本予想の実際の記録 11/21〜12/9・
# 元手1万円・3連単2点・2連チャン・実際の配当): 本予想の全レース 239回 成功29 回収110%(前半11/21〜30 100% / 後半12/1〜9 126%)、
# 自信Sだけ 26回 成功5 回収139%(120% / 152%、数が少ない)、自信S・A 91回 回収97%。
# 自信Sだけのコロガシは比較のため KORO_S(v_koro_s・plans/korogashi_s)として紙上で並べて続ける。
# 2026-12-13 ご主人様「コロガシの2連チャン目、毎回外してるけど、マジで注意して確実に的中する様に！」→ 比較表を見て
# 「Sは的中率良くないから3連複にしてみるか！」: 12/14から、通常のコロガシの2戦目(最後のレース)は、本予想と同じ3艇の
# 3連複1点に払戻の全額を賭ける(trio_last。1戦目は今までどおり3連単2点)。
# 比較(本予想の実際の記録 11/21〜12/12・元手1万円・1戦目は3連単2点・3連複は gen_trio/v_trio の実際の配当。
# 3連単2点の配分は記録の odds で払戻そろえの推定。条件は結果を見て選んだものではない):
#   今(2戦目も3連単2点): 235回 2戦目の的中41% 成功12.3% 成功時 中央約8.4万円 回収114.8%(前半11/21〜12/1 103.1% / 後半12/2〜12/12 129.5%)
#   2戦目 3連複1点      : 235回 2戦目の的中53% 成功15.7% 成功時 中央約7.2万円 回収113.1%(前半 97.1% / 後半 133.3%)
#   2戦目は自信Sだけ    : 2戦目の的中36% 成功10.3% 回収99.8%(11/28〜12/12)
# 実際の記録の2戦目の的中は 11/28〜12/13朝で 16回中5回(約31%)。今までのやり方は KORO_T2(v_koro_t2)として紙上で並べて続ける。
# 2026-12-23 ご主人様(12/22 コロガシ12回で成功0・−119,940円の翌朝、比較表を見て)「何をしても良いけど回収率上げろよ！」:
# 12/23から本番のコロガシ・夢も「本予想で頭にした艇の展示タイムが6艇中1〜2位のレースだけ」で買う(ex_cond・ex_from)。
# 展示が3位以下(6艇そろわない時も)のレースは、どの戦目も買わずに次の本予想レースを待つ(払戻はそのまま)。
# 比較(12/18〜12/22 の実際の配当・答えを見ていない期間・元手1万):
#   コロガシ 今(全レース)   : 挑戦55回 成功5(9.1%) 成功時 3.1万〜11.8万円 元手550,000→手元448,090 回収81%
#   コロガシ 頭の展示1〜2位 : 挑戦32回 成功4(12.5%) 成功時 5.3万〜10.4万円 元手320,000→手元374,600 回収117%
#   夢 今 回収7%(元手500,000→37,070) / 夢 頭の展示1〜2位 回収124%(元手300,000→370,650)
# 本予想全体でも 頭の展示3位以下は 11/21〜12/18 回収75%・12/19〜22 18R 回収19% と負けていた。
# 今までのやり方(全レースで買う)は KORO_ALL(v_koro_all)・YUME_ALL(v_koro3_all)として紙上で並べて続ける。
KORO = {"dir": DIR, "start": START, "goal": GOAL, "label": "コロガシ", "bt": "v_koro", "s_only": False, "all_main": True,
        "no_carry": True, "trio_last": True, "trio_from": "2026-12-14", "ex_cond": True, "ex_from": "2026-12-23"}
KORO_ALL = {"dir": os.path.join("plans", "korogashi_all"), "start": START, "goal": GOAL,
            "label": "コロガシ(12/22までの全レース版・比較)", "bt": "v_koro_all", "s_only": False, "all_main": True,
            "no_carry": True, "quiet": True, "trio_last": True, "trio_from": "2026-12-14"}
KORO_T2 = {"dir": os.path.join("plans", "korogashi_t2"), "start": START, "goal": GOAL,
           "label": "コロガシ(2戦目も3連単2点・比較)", "bt": "v_koro_t2", "s_only": False, "all_main": True,
           "no_carry": True, "quiet": True}
KORO_S = {"dir": os.path.join("plans", "korogashi_s"), "start": START, "goal": GOAL, "label": "コロガシ(自信Sだけ・比較)",
          "bt": "v_koro_s", "s_only": True}
# 2026-11-27夜 ご主人様「3連ちゃんはS評価のみでやるように！」: 夢コロガシは1戦目だけでなく2戦目・3戦目も自信Sのレースだけで買う
# (当たった払戻は、次の自信Sのレースまで持ち越す。その日に無ければ翌日の自信Sへ)
# 2026-11-29 ご主人様「3連目のレースはオッズ低くても良いから的中しなさい🎯」(100万でなくて良い):
# 夢コロガシの3戦目(最後のレース)だけは、3連単2点ではなく、同じ3艇の3連複1点に払戻の全額を賭ける。
# 11/21〜29の自信Sのコロガシ37Rで 3連単2点の的中18R(49%) / 同じ3艇の3連複1点 22R(59%)。3連複は平均2.2倍と低いが、1点なのでトリガミは無い
# 2026-12-09夜 ご主人様「良いけど的中率下がらないか？」(比較表を見て): 夢コロガシも本予想の全レースで買い、3戦目も3連単2点にする。
# 比較(本予想の実際の記録 11/21〜12/9・元手1万円・日またぎ無し・実際の配当):
#   全レース・3戦目3連単2点: 221回 成功8(3.6%) 回収132%(前半11/21〜30 128% / 後半12/1〜9 136%)、成功時 約11万〜61万円
#   全レース・3戦目3連複1点: 221回 成功9(4.1%) 回収107%(100% / 116%)、成功時 約8万〜45万円
#   3戦目1Rの的中率は 3連単2点 32.6% / 3連複1点 39.2%(的中率は下がるが、回収率と成功額は3連単2点が上)
# 今までの夢(自信Sだけ・3戦目3連複1点)は比較のため YUME_S(v_koro3_s・plans/korogashi_yume_s)として紙上で並べて続ける。
YUME = {"dir": os.path.join("plans", "korogashi_yume"), "start": 10000, "goal": 3, "label": "夢コロガシ", "bt": "v_koro3",
        "s_only": False, "all_main": True, "trio_last": False, "no_carry": True, "quiet_from": "2026-12-14",
        "quiet_until": "2026-12-17", "ex_cond": True, "ex_from": "2026-12-23"}  # 12/23から頭の展示1〜2位だけ(KORO の上の注を参照)
YUME_ALL = {"dir": os.path.join("plans", "korogashi_yume_all"), "start": 10000, "goal": 3,
            "label": "夢コロガシ(12/22までの全レース版・比較)", "bt": "v_koro3_all", "s_only": False, "all_main": True,
            "trio_last": False, "no_carry": True, "quiet": True}
# 2026-12-17夜 ご主人様「今日くらいの払い戻しが、あるとありがたい！」(12/17 夢 浜名湖5R→尼崎6R→浜名湖7R 1万円→241,080円)
# 「戻す！」「当てて！」: 12/18から夢コロガシの通知を戻す(quiet_until)。買い方は今までどおり(本予想の全レース・3戦とも3連単2点)。
# 2026-12-13 ご主人様「夢は辞めるか!」(11/25〜12/12の55回で3連チャン成功3回・元手550,000円→手元557,770円、
# 今週12/7〜12/12は元手300,000円→手元261,970円・回収87.3%): 12/14から夢コロガシは本番(報告・合計・口座の帳簿・通知)をやめる。
# 記録は bet_type v_koro3 のまま紙上で続ける(quiet_from の日から通知しない)。
YUME_S = {"dir": os.path.join("plans", "korogashi_yume_s"), "start": 10000, "goal": 3, "label": "夢コロガシ(自信Sだけ・比較)",
          "bt": "v_koro3_s", "s_only": True, "trio_last": True, "no_carry": True}
# 2026-12-11 ご主人様「コロガシも今の2点掛けだと難しいと思う！」→ 比較表を見て「良いけど」:
# 4点版のコロガシ(紙上・比較・通知なし)。本予想の全レースで、混ぜた確率の3連単 上位4点に均等(final_pipeline の _blend_top4)。
# 2連チャン・日またぎ持ち越しありは通常のコロガシと同じ。比較(11/21〜12/10・元手1万・実際の配当):
#   今の2点 成功10〜14%・成功時 約8.7万円・回収 前半86%/後半125% / 4点 成功28〜36%・成功時 約2.3〜3.2万円・回収76%/112%
KORO4 = {"dir": os.path.join("plans", "korogashi4"), "start": START, "goal": GOAL, "label": "コロガシ4点(紙上・比較)",
         "bt": "v_koro4", "s_only": False, "all_main": True, "quiet": True, "no_carry": True}
# 2026-12-17夜 ご主人様「コロガシが確実に上手く行く様にシステム作って下さい」→ 比較表を見て「回収率上がるならやってみなよ」:
# 本番のコロガシ(KORO)はそのまま。次の2つを12/18から紙上(通知なし)で並べて記録し、実際の配当で確かめる。
# 比較(本予想448R 11/21〜12/17・元手1万・2連チャン・払戻は各目に同じ額ずつの試算。前半11/21〜12/10 / 後半12/11〜12/17):
#   今(1戦目3連単2点→2戦目3連複1点): 2戦目の的中51%/40% 成功14.3%/12.2% 成功時 約6.4万/6.2万円 回収104%/95%
#   KORO_FLOW 2戦目は流れの良い場だけ: 「その場で1号艇が負けていない」116%/114%、「全場で1号艇6割以上」105%/124%(数は少ない)
#   KORO_TRIO2 1戦目も3連複1点       : 成功17.2%/14.5% 成功時 約5.3万/4.7万円 回収99%/93%
# どちらも前半・後半とも今を上回るとは言えないので、紙上で測ってから比較表をご主人様に見せる。
KORO_FLOW = {"dir": os.path.join("plans", "korogashi_flow"), "start": START, "goal": GOAL,
             "label": "コロガシ(2戦目は流れの良い場だけ・比較)", "bt": "v_koro_flow", "s_only": False, "all_main": True,
             "no_carry": True, "quiet": True, "trio_last": True, "trio_from": "2026-12-14", "roll_cond": "flow"}
KORO_TRIO2 = {"dir": os.path.join("plans", "korogashi_trio2"), "start": START, "goal": GOAL,
              "label": "コロガシ(1戦目も3連複・比較)", "bt": "v_koro_trio2", "s_only": False, "all_main": True,
              "no_carry": True, "quiet": True, "trio_all": True}
# 2026-12-18 ご主人様「コロガシはゼロじゃん！悪い要因は消して！」→ 比較表を見て「良い🙆」(まず紙上で測る):
# 本予想で頭にした艇の展示タイムが6艇中3位以下のレース(展示が6艇そろわないレースも)は、コロガシ・夢とも買わない(ex_cond)。
# 1戦目・2戦目・3戦目すべてに当てはめ、合わなければ前のレースの精算だけして、払戻はそのまま次の本予想レースへ。
# 本番(KORO・YUME)は変えない。紙上(通知なし)で並べて記録する。
# 試算(本予想の記録・深淵の保存データの展示タイム・元手1万円・どの戦目も3連単2点・実際の配当。前半11/21〜12/6 / 後半12/7〜12/17):
#   コロガシ 今      : 1戦目の的中30%/32% 成功11.4%/12.0% 成功時 約9.7万/6.5万円 回収112.7%/103.9%
#   コロガシ 展示1〜2位: 1戦目の的中33%/36% 成功12.4%/12.8% 成功時 約9.7万/8.3万円 回収126.2%/133.1%
#   夢 今            : 1戦目の的中31%/34% 成功3.5%/3.3% 成功時 約32万/23万円 回収122.8%/79.3%
#   夢 展示1〜2位    : 1戦目の的中33%/36% 成功3.9%/4.2% 成功時 約33万/24万円 回収141.9%/118.1%
# 「展示3位以下」の線は 12/17 の結果を見てから選んだ形。答えを見ていない12/18からの実際の配当で確かめる。
KORO_EX = {"dir": os.path.join("plans", "korogashi_ex"), "start": START, "goal": GOAL,
           "label": "コロガシ(頭の展示1〜2位だけ・比較)", "bt": "v_koro_ex", "s_only": False, "all_main": True,
           "no_carry": True, "quiet": True, "trio_last": True, "trio_from": "2026-12-14", "ex_cond": True}
YUME_EX = {"dir": os.path.join("plans", "korogashi_yume_ex"), "start": 10000, "goal": 3,
           "label": "夢コロガシ(頭の展示1〜2位だけ・比較)", "bt": "v_koro3_ex", "s_only": False, "all_main": True,
           "no_carry": True, "quiet": True, "trio_last": False, "ex_cond": True}
# 2026-12-24 ご主人様「特にコロガシが外れると辛くなるから的中できる様に工夫してよ！」→ 執事の「紙上の記録として始めてよいか」に
# 「通知は出しなよ！」: 直線コロガシ(紙上・通知あり・お金の合計には入れない)。本番のコロガシ(KORO)と同じ買い方
# (1戦目3連単2点→2戦目3連複1点・2連チャン・日またぎ無し・頭の展示1〜2位だけ)に加えて、
# 頭にした艇のオリジナル展示の「直線」が6艇中1位(同タイム含む)のレースだけで買う(ch_cond。直線を測らない場では買わない)。
# 根拠(本予想の2点・実際の配当。前半11/21〜12/10 / 後半12/11〜12/23): 頭が直線1位 的中34%/41%・回収117%/112%(100R/56R)、
# 本予想全体 31%/29%・95%/85%。ただし両方の期間を見てから選んだ形で、2025/6〜2026/10 全レースでは直線1位の1号艇の1着率は
# 59%(他56%)と差は小さい。12/24からの実際の配当で、本番のコロガシと 1戦目の的中・成功率・成功時の額・回収率 を比べる。
KORO_CH = {"dir": os.path.join("plans", "korogashi_choku"), "start": START, "goal": GOAL,
           "label": "直線コロガシ(紙上の試し)", "bt": "v_koro_ch", "s_only": False, "all_main": True,
           "no_carry": True, "trio_last": True, "trio_from": "2026-12-14", "ex_cond": True, "ch_cond": True}
# 2026-12-04夜 ご主人様「あと夢は日にち持ち越ししたらダメだよ！」: 夢コロガシは日をまたいで持ち越さない(no_carry)。
# その日のうちに3連チャンにならなかった連チャンは、翌朝 前日の log に「日またぎ終了」(final=その時の払戻)として閉じ、
# 今日は10,000円の1戦目からやり直す(手元に戻った額として数える)。
# 2026-12-11夜 ご主人様「持ち越しは、ややこしくなるから辞めなさい！」「18000円は勝った金額にカウントします！」
# 「実際のボートレースでは翌日持ち越し出来ません！自分のボートレース口座の金額は自動で銀行口座に振り込まれます！」:
# 通常のコロガシ(v_koro)も no_carry にする(4点版の比較記録 v_koro4 も同じ決まりにそろえる)。その日に2連チャンにならなかった
# 連チャンは翌朝「日またぎ終了」(final=その時の払戻)として閉じ、当日の手元に戻った額として数える。
# 比較(今までに日をまたいだのは2回だけ・どちらも翌日の2戦目が的中): 持ち越しあり 5,600+21,080=26,680円 / 持ち越し無し
# 2,380+10,300=12,680円。2回しかないので良し悪しは言えない。実際の口座では持ち越せないので、ご主人様の指示で入れる。


def _path(d: date, cfg: dict | None = None) -> str:
    return os.path.join((cfg or KORO)["dir"], f"{d}.json")


def load(d: date, cfg: dict | None = None) -> dict:
    cfg = cfg or KORO
    p = _path(d, cfg)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    st = {"bank": cfg["start"], "chain": 0, "pending": None, "log": []}
    # 2026-11-23: 前日に1戦目が当たったまま(または結果待ちのまま)終わっていたら、2戦目を今日へ持ち越す
    try:
        from datetime import timedelta
        prev_d = d - timedelta(days=1)
        if os.path.exists(_path(prev_d, cfg)):
            with open(_path(prev_d, cfg), encoding="utf-8") as f:
                prev = json.load(f)
            if prev.get("pending"):
                ok, _msg = resolve(prev_d, prev, cfg)
                if not ok:
                    return st
                save(prev_d, prev, cfg)
            if int(prev.get("chain", 0)) >= 1 and cfg.get("no_carry"):
                prev["log"].append({"result": "日またぎ終了", "races": list(prev.get("chain_races", [])),
                                    "final": int(prev["bank"])})
                print(f"{cfg['label']}: {prev_d} の{prev['chain']}連チャン({int(prev['bank']):,}円)は持ち越さず終了")
                prev["bank"], prev["chain"], prev["chain_races"] = cfg["start"], 0, []
                save(prev_d, prev, cfg)
            elif int(prev.get("chain", 0)) >= 1:
                st.update(bank=int(prev["bank"]), chain=int(prev["chain"]),
                          chain_races=list(prev.get("chain_races", [])), carried_from=str(prev_d),
                          carried_chain=int(prev["chain"]))
    except Exception as e:
        print(f"コロガシの持ち越し確認の失敗: {e}")
    return st


def save(d: date, st: dict, cfg: dict | None = None) -> None:
    cfg = cfg or KORO
    os.makedirs(cfg["dir"], exist_ok=True)
    with open(_path(d, cfg), "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


def resolve(d: date, st: dict, cfg: dict | None = None) -> tuple[bool, str]:
    """前のコロガシのレースを精算する。(進めてよいか, 報告文)"""
    cfg = cfg or KORO
    lab, start, goal = cfg["label"], cfg["start"], cfg["goal"]
    pend = st.get("pending")
    if not pend:
        return True, ""
    from src.tools.day_trend import result
    rd = date.fromisoformat(pend["date"]) if pend.get("date") else d
    name = f"{pend['name']}{pend['race_number']}R"
    if any("=" in c for c, _a in pend["alloc"]):
        # 2026-11-29: 3連複(夢コロガシ3戦目)は公式の結果ページで3連複の払戻・返還・中止まで見て精算する
        from src.results.fetch_results import RaceCancelledError, fetch_race_result
        from src.results.refund import is_refund
        try:
            rr = fetch_race_result(rd, pend["stadium_code"], int(pend["race_number"]))
        except RaceCancelledError:
            rr = None
        except Exception:
            return False, ""
        if rr is not None and not rr.trio_payout and not rr.refund_boats:
            return False, ""  # 3連複の払戻がまだ読めない
        refund = rr is None or any(is_refund(c, rr.refund_boats) for c, _a in pend["alloc"])
        if refund:
            # 中止・返還: 掛け金がそのまま戻る。連チャンは進めず、同じ金額で次の自信Sにもう一度挑む
            st["pending"] = None  # bank は賭ける前のまま(賭けた時に減らしていない)
            return True, f"🎲 {lab} {name} 返還(中止・欠場)。{pend['stake']:,}円が戻ったので、次の自信Sでもう一度{st['chain'] + 1}戦目"
        tri = rr.finish_order
        back = sum(a * rr.trio_payout // 100 for c, a in pend["alloc"]
                   if "=" in c and sorted(c.split("=")) == sorted(tri.split("-")))
        back += sum(a * rr.trifecta_payout // 100 for c, a in pend["alloc"] if c == tri)
        pay = rr.trio_payout or rr.trifecta_payout
    else:
        r = result(pend["stadium_code"], int(pend["race_number"]), rd)
        if not r:
            return False, ""
        tri, pay = r
        back = sum(a * pay // 100 for c, a in pend["alloc"] if c == tri)
    if back:
        st["chain"] += 1
        st["bank"] = back
        msg = f"🎲 {lab} {name} ◎的中 {tri}({pay:,}円) → {pend['stake']:,}円が{back:,}円に！ {st['chain']}連チャン"
        if st["chain"] >= goal:
            st["log"].append({"result": "成功", "races": pend.get("chain_races", []) + [name], "final": back})
            msg += f"\n🎉 {goal}連チャン成功！ {start:,}円 → {back:,}円。次は{start:,}円からやり直し"
            st["bank"], st["chain"] = start, 0
            st["chain_races"] = []
        else:
            st["chain_races"] = pend.get("chain_races", []) + [name]
    else:
        st["log"].append({"result": "失敗", "races": pend.get("chain_races", []) + [name], "final": 0})
        msg = f"🎲 {lab} {name} ×外れ(結果{tri})。{st['chain']}連チャンで終了、次は{start:,}円から"
        st["bank"], st["chain"] = start, 0
        st["chain_races"] = []
    st["pending"] = None
    return True, msg
