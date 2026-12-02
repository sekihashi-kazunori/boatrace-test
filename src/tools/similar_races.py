"""似たレースの本命率(2026-12-02夜 ご主人様「こんな感じのアプリ作ってみて！」「的中率が高いアプリを作りたかった！」「良いよ！」)。

締切前の3連単オッズの人気上位10点から、オッズの形を10個の数字にして、過去7.6万R(2025年6月〜2026年10月の締切時オッズ・
models/similar_races.npz)の中で一番近い30件を探し、そのうち配当1,000円未満(本命決着)だった割合を返す。
claude.ai の「競艇 似たレース検索」アプリと同じ計算。

答え合わせ(2026年6〜10月の2.2万Rを、その前の5.5万Rで判定): 本命率40%以上 → 人気上位の3連複2点 53%・3連単6点 57%、
60%以上 → 59%・64%(全レースでは43%・41%)。11/21〜12/2の本予想207Rでは 40%以上 71R で3連単2点38%・3連複1点44%、
20%未満 34R で15%・29%。ただし回収率はどの帯でも約76〜81%で変わらない(当てやすいレースを選ぶ道具。儲けの道具ではない)。

    from src.tools.similar_races import honmei_rate
    honmei_rate({"1-2-3": 4.5, ...})  # -> 0.43(0〜1)。オッズが10点に満たなければ None
"""
from __future__ import annotations

import math
import os

import numpy as np

PATH = os.path.join(os.path.dirname(__file__), "..", "..", "models", "similar_races.npz")
K = 30
_DB = None


def _load():
    global _DB
    if _DB is None:
        z = np.load(PATH)
        _DB = ((z["feats"] - z["mu"]) / z["sd"], z["pay"], z["mu"], z["sd"])
    return _DB


def feats(top: list[tuple[str, float]]) -> list[float]:
    o = [x for _c, x in top]
    g = [math.log(o[i + 1] / o[i]) for i in range(9)]
    mg = max(g)
    return [math.log(o[0]), math.log(o[1] / o[0]), math.log(o[2] / o[0]), math.log(o[4] / o[0]),
            math.log(o[9] / o[0]), mg, g.index(mg) + 1, sum(c[0] == "1" for c, _x in top),
            sum(x <= 10 for x in o), sum(x <= 20 for x in o)]


def honmei_rate(odds: dict) -> float | None:
    """odds: {"1-2-3": 4.5, ...} または {(1,2,3): 4.5, ...}。似た30件のうち本命決着(配当1,000円未満)の割合。"""
    try:
        top = []
        for k, v in (odds or {}).items():
            c = "-".join(map(str, k)) if isinstance(k, tuple) else str(k)
            v = float(v) if v else 0.0
            if v >= 1.0:
                top.append((c, v))
        top.sort(key=lambda t: t[1])
        top = top[:10]
        if len(top) < 10:
            return None
        Z, pay, mu, sd = _load()
        z = (np.array(feats(top)) - mu) / sd
        d = ((Z - z) ** 2).sum(1)
        nn = np.argpartition(d, K)[:K]
        return float((pay[nn] < 1000).mean())
    except Exception as e:
        print(f"似たレースの本命率の計算失敗: {e}")
        return None
