"""過去のWIN5(対象5レース・勝ち馬・払戻・的中票数)を集める(紙上の検証・研究用)。

2026-11-29 ご主人様「2年くらい遡って検証出来る？」→「良いよ！ WIN5アリかもね!」

netkeiba の WIN5 ページ(race.netkeiba.com/top/win5.html?date=YYYYMMDD)を 1.2秒に1回のゆっくりした間隔で読む。
読む日付: keiba/*.csv に入っている開催日(土日・祝日) + その後の土日月。
保存(同じ日付は飛ばす。途中で止まっても続きから再開できる):
  keiba/win5/history.csv  1行=1回(日付・5レースの race_id・勝ち馬番・払戻金・的中票数・発売票数・キャリーオーバー)
  keiba/win5/raw/         最初の3回分だけ、ページのHTMLを残す(読み取りの確認用)

    python -m src.tools.win5_collect --start 2024-11-01 --end 2026-11-29
"""
from __future__ import annotations

import argparse
import csv
import glob
import html
import os
import re
import time
from datetime import date, timedelta

import requests

OUT = os.path.join("keiba", "win5")
HIST = os.path.join(OUT, "history.csv")
RAW = os.path.join(OUT, "raw")
H = {"User-Agent": "Mozilla/5.0 (boatrace-test research)"}
FIELDS = ["date", "race_ids", "winners", "winner_pops", "payout", "hit_votes", "sold_votes", "carryover", "note"]


def _get(url: str) -> str | None:
    for i in range(3):
        try:
            r = requests.get(url, headers=H, timeout=30)
            if r.status_code == 200:
                raw = r.content
                for enc in ("euc-jp", "utf-8"):
                    try:
                        return raw.decode(enc)
                    except UnicodeDecodeError:
                        pass
                return raw.decode("euc-jp", "replace")
            if r.status_code in (403, 429):
                print("止められた", r.status_code, url)
                time.sleep(60 * (i + 1))
        except Exception as e:
            print("NG", url, e)
            time.sleep(10)
    return None


def _text(t: str) -> str:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def yen(s: str) -> int | None:
    """'6061万5270円' / '6億615万2700円' / '1,533,790円' → 円(int)"""
    s = s.replace(",", "").replace(" ", "")
    m = re.fullmatch(r"(?:(\d+)億)?(?:(\d+)万)?(\d*)円?", s)
    if not m or not any(m.groups()):
        return None
    return int(m.group(1) or 0) * 10**8 + int(m.group(2) or 0) * 10**4 + int(m.group(3) or 0)


MONEY = r"((?:\d+億)?\s*(?:[\d,]+万)?\s*[\d,]*\s*円)"


def parse(t: str) -> dict | None:
    ids = []
    for rid in re.findall(r"(?:result|shutuba)\.html\?race_id=(\d{12})", t):
        if rid not in ids:
            ids.append(rid)
    ids = ids[:5]
    if len(ids) < 5:
        return None
    x = _text(t)
    out = {"race_ids": " ".join(ids), "note": ""}
    m = re.search(r"払戻金?\s*[:：]?\s*" + MONEY, x)
    out["payout"] = yen(m.group(1)) if m else None
    m = re.search(r"的中票数\s*[:：]?\s*([\d,]+)\s*票", x)
    out["hit_votes"] = int(m.group(1).replace(",", "")) if m else None
    m = re.search(r"発売票数\s*[:：]?\s*([\d,]+)\s*票", x)
    out["sold_votes"] = int(m.group(1).replace(",", "")) if m else None
    m = re.search(r"キャリーオーバー\s*[:：]?\s*" + MONEY, x)
    out["carryover"] = yen(m.group(1)) if m else None
    # 的中馬番: 「的中馬番」の後ろの数字5つ
    m = re.search(r"的中馬番\s*[:：]?\s*((?:\d{1,2}\D{1,6}){5})", x)
    out["winners"] = " ".join(re.findall(r"\d{1,2}", m.group(1))[:5]) if m else ""
    m = re.search(r"人気\s*[:：]?\s*((?:\d{1,2}\s*(?:番人気|人気)?\D{0,6}){5})", x[x.find("的中馬番"):] if "的中馬番" in x else "")
    out["winner_pops"] = " ".join(re.findall(r"\d{1,2}", m.group(1))[:5]) if m else ""
    return out


def race_days(start: date, end: date) -> list[date]:
    days = set()
    for p in glob.glob(os.path.join("keiba", "20*.csv")):
        with open(p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                days.add(r["race_date"])
    ds = {date.fromisoformat(d) for d in days if d}
    last = max(ds) if ds else start - timedelta(days=1)
    d = last + timedelta(days=1)
    while d <= end:
        if d.weekday() in (5, 6, 0):  # 土日月(祝日の月曜もある)
            ds.add(d)
        d += timedelta(days=1)
    return sorted(x for x in ds if start <= x <= end)


def _done() -> tuple[set[str], set[str]]:
    if not os.path.exists(HIST):
        return set(), set()
    with open(HIST, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {r["date"] for r in rows}, {r["race_ids"] for r in rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2024-11-01")
    ap.add_argument("--end", default=str(date.today()))
    ap.add_argument("--max-minutes", type=float, default=100)
    a = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    t0 = time.time()
    done_d, done_ids = _done()
    n_raw = len(os.listdir(RAW))
    new = not os.path.exists(HIST)
    f = open(HIST, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=FIELDS)
    if new:
        w.writeheader()
    n = 0
    for d in race_days(date.fromisoformat(a.start), min(date.fromisoformat(a.end), date.today())):
        if time.time() - t0 > a.max_minutes * 60:
            print("時間切れ。続きは次回")
            break
        ds = d.strftime("%Y%m%d")
        if str(d) in done_d:
            continue
        t = _get(f"https://race.netkeiba.com/top/win5.html?date={ds}")
        time.sleep(1.2)
        if t is None:
            print("読めないので止める", ds)
            break
        r = parse(t)
        if not r or r["race_ids"] in done_ids:
            continue  # この日はWIN5なし(別の日のページが出た)
        if n_raw < 3:
            with open(os.path.join(RAW, f"{ds}.html"), "w", encoding="utf-8") as g:
                g.write(t)
            n_raw += 1
        r["date"] = str(d)
        w.writerow(r)
        f.flush()
        done_ids.add(r["race_ids"])
        n += 1
        print(d, r["race_ids"], "勝ち馬", r["winners"], "人気", r["winner_pops"], "払戻", r["payout"], "的中", r["hit_votes"],
              "CO", r["carryover"])
    f.close()
    print("新しく保存したWIN5:", n, "回")


if __name__ == "__main__":
    main()
