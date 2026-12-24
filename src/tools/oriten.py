"""オリジナル展示データ(一周・まわり足・直線など)を集める。

2026-12-23 ご主人様「他のAIが見ていないデータを使う」「展示航走の…独自データで『人気はないが実は気配が良い艇』を見つけ出す！」
→ 執事の「各場の細かい展示データを毎日集める仕組みを作ってよいか」に「良いよ！」。
公式の映像サービス BOATCAST(race.boatcast.jp)が、全場・全レースのオリジナル展示データを1レース1ファイルで出している
(同サイトの OriginalDisplayData.js が読む /txt/{場}/bc_oriten_{YYYYMMDD}_{場}_{RR}.txt)。過去の日付も取れる。
各場が独自に測った値なので、項目(一周・半周・まわり足・直線)と測り方は場ごとに違う(BOATCASTの注記: 周回展示1周目の計測)。

ファイルの形(例 唐津 2026-12-23 1R):
    data=
    1	3
    一　周	まわり足	直　線
    1	末永　　和也	36.50	5.00	7.87
    ...(6艇)
保存先: oriten/YYYY-MM.csv.gz(1艇1行。race_date, stadium_code, race_number, lane, racer_name, items, v1..v4,
        isshu(一周), hanshu(半周), mawari(まわり足), chokusen(直線))。計測できなかった値は空。

使い方:
    python -m src.tools.oriten --start 2026-12-22 --end 2026-12-22       # その日の全場・全レース(レース一覧は openapi_data)
    python -m src.tools.oriten --start 2025-06-01 --end 2025-06-30 --sleep 0.3
"""
from __future__ import annotations

import argparse
import gzip
import csv
import io
import os
import time
from datetime import date, timedelta

import requests

OUT = "oriten"
BASE = "https://race.boatcast.jp/txt/{jo}/bc_oriten_{ymd}_{jo}_{rr}.txt"
H = {"User-Agent": "Mozilla/5.0 (boatrace-test research)"}
COLS = ["race_date", "stadium_code", "race_number", "lane", "racer_name", "items",
        "v1", "v2", "v3", "v4", "isshu", "hanshu", "mawari", "chokusen"]


def _num(s: str):
    s = (s or "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def _norm(name: str) -> str | None:
    n = name.replace("　", "").replace(" ", "")
    if "まわり" in n or "回り" in n:
        return "mawari"
    if "半周" in n:
        return "hanshu"
    if "一周" in n or "1周" in n:
        return "isshu"
    if "直線" in n:
        return "chokusen"
    return None


def parse(text: str) -> tuple[list[str], list[dict]] | None:
    """BOATCAST の bc_oriten テキストを (項目名, 6艇の行) にする。形が違えば None。"""
    if not text.startswith("data="):
        return None
    lines = [ln for ln in text.splitlines()[1:] if ln.strip()]
    if len(lines) < 3:
        return None
    items = [x.strip() for x in lines[1].split("\t") if x.strip()]
    rows = []
    for ln in lines[2:]:
        f = ln.split("\t")
        if not f or not f[0].strip().isdigit():
            continue
        lane = int(f[0])
        if not 1 <= lane <= 6:
            continue
        vals = [_num(x) for x in f[2:2 + len(items)]]
        r = {"lane": lane, "racer_name": f[1].replace("　", "").strip() if len(f) > 1 else ""}
        for i in range(4):
            r[f"v{i + 1}"] = vals[i] if i < len(vals) else None
        for nm, v in zip(items, vals):
            k = _norm(nm)
            if k and r.get(k) is None:
                r[k] = v
        rows.append(r)
    return items, rows


def fetch(d: date, jo: str, rn: int, session: requests.Session | None = None) -> list[dict]:
    url = BASE.format(jo=jo, ymd=f"{d:%Y%m%d}", rr=f"{rn:02d}")
    s = session or requests
    r = s.get(url, headers=H, timeout=20)
    if r.status_code != 200:
        return []
    r.encoding = "utf-8"
    p = parse(r.text)
    if not p:
        return []
    items, rows = p
    out = []
    for x in rows:
        row = {c: None for c in COLS}
        row.update(x)
        row.update(race_date=str(d), stadium_code=jo, race_number=rn, items="|".join(i.replace("　", "") for i in items))
        out.append(row)
    return out


def head_rank(d: date, jo: str, rn: int, head: int, col: str = "chokusen") -> int | None:
    """そのレースのオリジナル展示で、頭にした艇の col(既定は直線)の順位(1が一番速い・同タイムは同順位)。
    6艇そろわない・取れない時は None。2026-12-24 紙上の直線コロガシ(korogashi.py の KORO_CH)用。"""
    try:
        url = BASE.format(jo=jo, ymd=f"{d:%Y%m%d}", rr=f"{int(rn):02d}")
        r = requests.get(url, headers=H, timeout=6)
        if r.status_code != 200:
            return None
        r.encoding = "utf-8"
        p = parse(r.text)
        if not p:
            return None
        v = {x["lane"]: x.get(col) for x in p[1]}
        if len(v) < 6 or any(v.get(l) is None or v.get(l) <= 0 for l in range(1, 7)):
            return None
        return 1 + sum(1 for l in range(1, 7) if v[l] < v[int(head)])
    except Exception:
        return None


def races_of(d: date) -> list[tuple[str, int]]:
    """その日に開催されたレース(場, R)。openapi_data の月ファイルから。無ければ全場12R。"""
    p = os.path.join("openapi_data", f"{d:%Y-%m}.csv.gz")
    keys = set()
    if os.path.exists(p):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("race_date") == str(d):
                    keys.add((str(r["stadium_code"]).zfill(2), int(float(r["race_number"]))))
    if not keys:
        keys = {(f"{j:02d}", rn) for j in range(1, 25) for rn in range(1, 13)}
    return sorted(keys)


def save(rows: list[dict]) -> None:
    import pandas as pd
    os.makedirs(OUT, exist_ok=True)
    df = pd.DataFrame(rows, columns=COLS)
    for m, g in df.groupby(df["race_date"].str[:7]):
        p = os.path.join(OUT, f"{m}.csv.gz")
        if os.path.exists(p):
            old = pd.read_csv(p, dtype={"stadium_code": str})
            old = old[~old["race_date"].isin(set(g["race_date"]))]
            g = pd.concat([old, g], ignore_index=True)
        g = g.sort_values(["race_date", "stadium_code", "race_number", "lane"])
        g.to_csv(p, index=False, compression="gzip")
        print("保存", m, "→", len(g), "行")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--sleep", type=float, default=0.3)
    a = ap.parse_args()
    d, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    sess = requests.Session()
    rows, buf_days = [], 0
    while d <= end:
        n0, ok = len(rows), 0
        keys = races_of(d)
        for jo, rn in keys:
            try:
                got = fetch(d, jo, rn, sess)
            except Exception as e:
                print(f"{d} {jo} {rn}R 失敗 {e}")
                got = []
            ok += bool(got)
            rows.extend(got)
            time.sleep(a.sleep)
        print(d, f"{ok}/{len(keys)}R", len(rows) - n0, "行")
        d += timedelta(days=1)
        buf_days += 1
        if buf_days >= 7 and rows:  # 1週間ごとに保存(途中で止まっても残る)
            save(rows)
            rows, buf_days = [], 0
    if rows:
        save(rows)


if __name__ == "__main__":
    main()
