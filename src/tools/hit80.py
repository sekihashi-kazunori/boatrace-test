"""的中率80%を目指す仕組み(2026-12-07夜 ご主人様「諦めないで的中率80%を目指すシステムを作りなさい！」)。

レースごとに、執事のボートの見立て(odds_snapshots.probs_json = 展示・モーター・選手・場×枠から出した3連単の確率)と
世間の見立て(締切前の3連単オッズから出した確率)を半分ずつ混ぜ、券種ごとに「一番来そうな1点」の確率を出す。
その確率がしきい値以上のレースだけを「🎯80%候補」とする。

答え合わせ(11/4〜12/7 の 4,322R。しきい値は 11/4〜25 で決め、11/26〜12/7 の答えを見ていない分で確かめた):
  単勝(ほぼ1号艇)   確率0.676以上 → 1日約15R・的中83%
  拡連複(1-2・1-3など) 確率0.548以上 → 1日約8R・的中82%
  参考: 3連単2点(裏表)はどの絞り方でも最高35%前後、3連複1点は45%前後、2連複1点は上位1%で70%前後。
        3着まで当てる券種では80%に届かない(世間のオッズが一番固いレースでも同じ)。
2026-12-07夜 ご主人様「3連単と3連複と新システムで組んでみれば？」: 拡連複の候補レース(1日約8R)で、混ぜた確率の
  3連複 上位4点 → 的中81%(推定回収83〜87%)、3連単 上位4点 → 的中52〜56%・回収91〜97%(3連単は実際の配当で計算)。
  3連単だけで80%にするには上位16点が要り、回収は65〜74%に落ちる。組み合わせは kind "3連複4点"・"3連単4点" として記録する。
注意: 単勝・拡連複の配当(1.1〜1.5倍ほど)はこの環境のデータに無いので、回収率はまだ分からない。紙上で測る。

    python -m src.tools.hit80 2026-12-07          # その日の候補と答え合わせを表示し plans/hit80/日付.csv に保存
    python -m src.tools.hit80 2026-11-26 2026-12-07  # 期間の集計
"""
from __future__ import annotations

import csv
import itertools
import json
import os
import sqlite3
import sys
from collections import defaultdict
from datetime import date, timedelta

W_MARKET = 0.5
THR = {"単勝": 0.676, "拡連複": 0.548}
P3 = ["-".join(map(str, x)) for x in itertools.permutations(range(1, 7), 3)]
SN = {"01": "桐生", "02": "戸田", "03": "江戸川", "04": "平和島", "05": "多摩川", "06": "浜名湖", "07": "蒲郡", "08": "常滑",
      "09": "津", "10": "三国", "11": "びわこ", "12": "住之江", "13": "尼崎", "14": "鳴門", "15": "丸亀", "16": "児島",
      "17": "宮島", "18": "徳山", "19": "下関", "20": "若松", "21": "芦屋", "22": "福岡", "23": "唐津", "24": "大村"}


def blend(odds: dict, probs: dict) -> dict | None:
    """3連単の オッズ{組:倍率} と 執事の確率{組:確率} → 混ぜた確率{組:確率}。データが足りなければ None"""
    inv = {a: 1 / float(odds[a]) for a in P3 if odds.get(a)}
    if len(inv) < 100 or len(probs) < 100:
        return None
    zi = sum(inv.values())
    zp = sum(float(probs.get(a, 0)) for a in P3)
    return {a: W_MARKET * inv.get(a, 0) / zi + (1 - W_MARKET) * float(probs.get(a, 0)) / zp for a in P3}


def best(p: dict) -> dict:
    """券種ごとの一番来そうな1点 {券種: (買い目, 確率)}"""
    m = defaultdict(lambda: defaultdict(float))
    for t, v in p.items():
        a, b, c = t.split("-")
        m["単勝"][a] += v
        for x, y in itertools.combinations(sorted(a + b + c), 2):
            m["拡連複"][f"{x}={y}"] += v
    return {k: max(d.items(), key=lambda x: x[1]) for k, d in m.items()}


def pick(odds: dict, probs: dict) -> list[tuple[str, str, float]]:
    """80%候補 [(券種, 買い目, 確率)]。無ければ []"""
    p = blend(odds, probs)
    if p is None:
        return []
    out = [(k, tk, v) for k, (tk, v) in best(p).items() if v >= THR[k]]
    if any(k == "拡連複" for k, _t, _v in out):
        t3, tr = combos(p)
        out += [("3連単4点", " ".join(t3), sum(p[t] for t in t3)), ("3連複4点", " ".join(tr), sum(v for t, v in p.items() if "=".join(sorted(t.split("-"))) in tr))]
    return out


def combos(p: dict, n: int = 4) -> tuple[list[str], list[str]]:
    """混ぜた確率の 3連単 上位n点 と 3連複 上位n点"""
    tri = defaultdict(float)
    for t, v in p.items():
        tri["=".join(sorted(t.split("-")))] += v
    return sorted(p, key=lambda t: -p[t])[:n], sorted(tri, key=lambda t: -tri[t])[:n]


def hit(kind: str, tk: str, tri: str) -> bool:
    a, b, c = tri.split("-")
    if kind == "3連単4点":
        return tri in tk.split(" ")
    if kind == "3連複4点":
        return "=".join(sorted(tri.split("-"))) in tk.split(" ")
    if kind == "単勝":
        return tk == a
    return set(tk.split("=")) <= {a, b, c}


def run_day(d: str, db: str = "state.db") -> list[dict]:
    con = sqlite3.connect(db)
    last = {}
    for s, n, o, p in con.execute("select stadium_code,race_number,odds_json,probs_json from odds_snapshots "
                                  "where race_date=? order by id", (d,)):
        last[(s, int(n))] = (o, p)
    res, pay = {}, {}
    rp = os.path.join("plans", "day_results", f"{d}.csv")
    if os.path.exists(rp):
        for r in csv.DictReader(open(rp, encoding="utf-8")):
            res[(r["stadium_code"], int(r["race_number"]))] = r["trifecta"]
            pay[(r["stadium_code"], int(r["race_number"]))] = int(r["payout"] or 0)
    out = []
    for k, (o, p) in sorted(last.items()):
        try:
            cand = pick(json.loads(o), json.loads(p or "{}"))
        except Exception:
            continue
        for kind, tk, v in cand:
            tri = res.get(k, "")
            out.append(dict(stadium_code=k[0], race_number=k[1], kind=kind, ticket=tk, prob=round(v, 3),
                            result=tri, hit=("" if not tri or len(tri) != 5 else int(hit(kind, tk, tri))),
                            tri_pay=(pay.get(k, "") if kind == "3連単4点" else "")))
    if out:
        os.makedirs(os.path.join("plans", "hit80"), exist_ok=True)
        with open(os.path.join("plans", "hit80", f"{d}.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0]))
            w.writeheader()
            w.writerows(out)
    return out


def main(argv: list[str]) -> None:
    a = date.fromisoformat(argv[0])
    b = date.fromisoformat(argv[1]) if len(argv) > 1 else a
    tot = defaultdict(lambda: [0, 0, 0])
    d = a
    while d <= b:
        rows = run_day(str(d))
        if a == b:
            for r in rows:
                print(f"{SN.get(r['stadium_code'], r['stadium_code'])}{r['race_number']}R {r['kind']} {r['ticket']} "
                      f"確率{r['prob']:.0%} 結果{r['result'] or '待ち'} {'○' if r['hit'] == 1 else ('×' if r['hit'] == 0 else '')}")
        for r in rows:
            if r["hit"] != "":
                tot[r["kind"]][0] += 1
                tot[r["kind"]][1] += r["hit"]
                if r["kind"] == "3連単4点" and r["hit"]:
                    tot[r["kind"]][2] += int(r["tri_pay"] or 0)
        d += timedelta(days=1)
    for k, (n, h, ret) in tot.items():
        extra = f" 回収{ret / (n * 400):.0%}" if k == "3連単4点" and n else ""
        print(f"【{a}〜{b}】{k}: {n}R 的中{h} 的中率{h / n:.0%}{extra}" if n else f"{k}: 0R")


if __name__ == "__main__":
    main(sys.argv[1:])


def trio_odds_est(odds: dict) -> dict:
    """3連単オッズから3連複の倍率を見積もる(3連複のオッズは取っていないため。0.75÷世間の確率)"""
    inv = {a: 1 / float(odds[a]) for a in P3 if odds.get(a)}
    z = sum(inv.values()) or 1.0
    m = defaultdict(float)
    for a, v in inv.items():
        m["=".join(sorted(a.split("-")))] += v / z
    return {k: 0.75 / v for k, v in m.items() if v > 0}


def alloc80(odds: dict, probs: dict, total: int) -> list[tuple[str, int]]:
    """2026-12-07夜 ご主人様「10000円を、その4パターンで配分すれば」「まずはやってみましょう」:
    3連複 上位4点に7割・3連単 上位4点に3割。それぞれの中は、どれが当たっても払戻がそろうように 1/オッズ で配分(100円単位)。
    答え合わせ(拡連複の候補 99R): 的中81%・当たって増えた率54%・回収87%(3連複の配当は推定)。"""
    p = blend(odds, probs)
    if p is None or total < 800:
        return []
    t3, tr = combos(p)
    to = trio_odds_est(odds)
    o = {t: float(odds[t]) for t in t3 if odds.get(t)}
    o.update({s: to[s] for s in tr if s in to})
    if len(o) < 8:
        return []
    a = sum(1 / o[s] for s in tr)
    b = sum(1 / o[t] for t in t3)
    w = {**{s: 0.7 * (1 / o[s]) / a for s in tr}, **{t: 0.3 * (1 / o[t]) / b for t in t3}}
    units = total // 100
    alloc = {t: max(1, int(units * w[t])) for t in w}
    while sum(alloc.values()) > units:  # 多すぎたら一番厚い目から減らす
        k = max(alloc, key=lambda t: alloc[t])
        alloc[k] -= 1
    rest = units - sum(alloc.values())
    for t in sorted(w, key=lambda t: -w[t])[:rest]:  # 余りは確率の高い順に100円ずつ
        alloc[t] += 1
    while sum(alloc.values()) < units:
        alloc[tr[0]] += 1
    return [(t, n * 100) for t, n in alloc.items() if n > 0]


def alloc_tan4(odds: dict, probs: dict, total: int, n: int = 4) -> list[tuple[str, int]]:
    """2026-12-09夜 ご主人様「良いよ！」(🎯80%候補の買い目を3連単4点だけにする):
    混ぜた確率の3連単 上位4点に、どれが当たっても払戻がそろうよう 1/オッズ で配分(100円単位)。3連複は買わない。
    比較(11/4〜12/9 の候補241R・1レース1万円・3連単は実際の配当。前半11/4〜25で見て、後半11/26〜12/9で確かめ):
      今まで(3連複4点7割+3連単4点3割): 的中 約80%・当たって増えた率46〜56%・倍率中央1.1倍・回収 80.9% / 87.0%(3連複は推定配当)
      3連単4点だけ                      : 的中 50〜58%・当たって増えた率46〜56%・倍率中央1.6倍・回収 79.5% / 95.5%
    前半・後半とも100%を超える買い目はまだ無い。紙上で測り続ける。"""
    p = blend(odds, probs)
    if p is None or total < 100 * n:
        return []
    t3 = [t for t in sorted(p, key=lambda t: -p[t])[:n] if odds.get(t)]
    if len(t3) < n:
        return []
    # 2026-12-11夜 ご主人様「10000から1000にしてガミるのは君の配分のミスです！金額のせいにしないで欲しい！」:
    # 100円単位の割り振りを「各目1枚(100円)から始め、その時点で払戻が一番少ない目に100円ずつ足す」に直す
    # (どれが当たっても一番少ない払戻が最大になる = 払戻そろえを100円単位で正しくやる)。今までは比率を切り捨ててから
    # 余りを足していたので、1,000円だと低いオッズの目が足りずトリガミが出た。
    # 比較(12/8〜12/11 の候補36R・記録の odds・実際の配当。的中はどれも22/36で同じ):
    #   1,000円  今まで 回収97.5%・当たって増えた20/36・トリガミ2 / 直した後 回収108.6%・増えた22/36・トリガミ0
    #   10,000円 今まで 回収100.5%・増えた22/36・トリガミ0       / 直した後 回収101.3%・増えた22/36・トリガミ0
    o = {t: float(odds[t]) for t in t3}
    units = total // 100
    alloc = {t: 1 for t in t3}
    while sum(alloc.values()) < units:
        k = min(t3, key=lambda t: (alloc[t] * o[t], o[t]))
        alloc[k] += 1
    return [(t, a * 100) for t, a in alloc.items() if a > 0]
