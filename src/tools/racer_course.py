"""選手のコース別成績(2026-12-18 ご主人様「良い🙆」: 各個人のデータ = コース別成績・今節成績・直近の調子の取得を始める)。

openapi_data(boatraceopenapi の1艇1行・月ごと)から、選手ごと・実際に入ったコース(1〜6)ごとに
直近365日の 出走数・1着率・2連対率・3連対率・平均ST を数え、plans/racer_course.csv に保存する。
あわせて選手ごとの直近30日の 出走数・平均着順・1着率(直近の調子)を plans/racer_form.csv に保存する。
今はまだ予想には使わない(データを集めて、作り直す頭脳で今と比べてから。CLAUDE.md の決まり)。

    python -m src.tools.racer_course            # 今日(日本時間)の前日までで作る
    python -m src.tools.racer_course --date 2026-12-18
"""
from __future__ import annotations

import argparse
import glob
import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

SRC = "openapi_data"
OUT_COURSE = os.path.join("plans", "racer_course.csv")
OUT_FORM = os.path.join("plans", "racer_form.csv")
COLS = ["race_date", "stadium_code", "race_number", "racer_number", "result_course", "finish_place", "result_st"]


def load(start: date, end: date) -> pd.DataFrame:
    frames = []
    for p in sorted(glob.glob(os.path.join(SRC, "*.csv.gz"))):
        m = os.path.basename(p)[:7]
        if m < f"{start:%Y-%m}" or m > f"{end:%Y-%m}":
            continue
        try:
            df = pd.read_csv(p, usecols=lambda c: c in COLS, dtype={"stadium_code": str})
        except Exception as e:
            print(f"{p} が読めない: {e}")
            continue
        frames.append(df)
    if not frames:
        return pd.DataFrame(columns=COLS)
    df = pd.concat(frames, ignore_index=True)
    df = df[(df.race_date >= str(start)) & (df.race_date <= str(end))]
    df["finish_place"] = pd.to_numeric(df["finish_place"], errors="coerce")
    df["result_course"] = pd.to_numeric(df["result_course"], errors="coerce")
    df["result_st"] = pd.to_numeric(df["result_st"], errors="coerce")
    return df.dropna(subset=["racer_number", "result_course", "finish_place"])


def build(d: date) -> tuple[int, int]:
    end = d - timedelta(days=1)
    df = load(end - timedelta(days=365), end)
    if df.empty:
        print("openapi_data に対象の行がありません")
        return 0, 0
    df = df[df.finish_place.between(1, 6)]
    df["racer_number"] = df["racer_number"].astype(int)
    df["result_course"] = df["result_course"].astype(int)
    g = df.groupby(["racer_number", "result_course"])
    out = pd.DataFrame({
        "n": g.size(),
        "win": g.finish_place.apply(lambda s: (s == 1).mean()).round(3),
        "top2": g.finish_place.apply(lambda s: (s <= 2).mean()).round(3),
        "top3": g.finish_place.apply(lambda s: (s <= 3).mean()).round(3),
        "st": g.result_st.mean().round(3),
    }).reset_index().rename(columns={"racer_number": "racer", "result_course": "course"})
    out.insert(0, "asof", str(end))
    os.makedirs("plans", exist_ok=True)
    out.to_csv(OUT_COURSE, index=False)
    rec = df[df.race_date >= str(end - timedelta(days=30))]
    f = rec.groupby("racer_number")
    form = pd.DataFrame({"n30": f.size(), "avg_fin30": f.finish_place.mean().round(2),
                         "win30": f.finish_place.apply(lambda s: (s == 1).mean()).round(3),
                         "last_date": f.race_date.max()}).reset_index().rename(columns={"racer_number": "racer"})
    form.insert(0, "asof", str(end))
    form.to_csv(OUT_FORM, index=False)
    print(f"{OUT_COURSE}: {len(out)}行(選手{out.racer.nunique()}人・{df.race_date.min()}〜{df.race_date.max()}) / "
          f"{OUT_FORM}: {len(form)}人")
    return len(out), len(form)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    a = ap.parse_args()
    d = date.fromisoformat(a.date) if a.date else datetime.now(ZoneInfo("Asia/Tokyo")).date()
    build(d)


if __name__ == "__main__":
    main()
