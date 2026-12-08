"""グランプリ(旧 賞金王決定戦)の過去の全レースを公式サイトから集める(2026-12-08 ご主人様「5年は少ないな！もっと遡れるか？」「良いよ!」)。

GitHub Actions(.github/workflows/gp_history.yml)で動かす。この環境からは公式サイトに繋がらないため。
1. 各年12月の月間スケジュール(monthlyschedule)から、題名に「グランプリ」「賞金王」があるSGの節(開催場・初日・日数)を探す
   (読めない年は、12/15〜31 の各場の12Rの題名で探す)
2. その節の全日・1〜12R の結果ページを読み、1行1艇で plans/gp_history/races.csv に残す
   列: year, date, jcd, meet, rno, race_title, pit, racer, course, st, arrival, mark(失格など), trick(決まり手・1着艇の行),
       trifecta, trifecta_pay, trio_pay, exacta_pay
   race_title は「優勝戦」「トライアル…」「準優勝戦」「予選」など(シリーズ戦も同じ節で入る)。

    python -m src.tools.gp_history 2002 2025
"""
from __future__ import annotations

import csv
import os
import re
import sys
import time
import unicodedata
from datetime import date, timedelta
from io import StringIO

from bs4 import BeautifulSoup

BASE = "https://www.boatrace.jp"
H = {"User-Agent": "Mozilla/5.0 (boatrace-test research)"}
OUT = os.path.join("plans", "gp_history")
COLS = ["year", "date", "jcd", "meet", "rno", "race_title", "pit", "racer", "course", "st", "arrival", "mark", "trick",
        "trifecta", "trifecta_pay", "trio_pay", "exacta_pay"]


def get(url: str) -> str | None:
    from src.collectors.official_site import _get
    for i in range(3):
        try:
            r = _get(url, headers=H, timeout=30)
            time.sleep(1.0)
            if r.status_code == 200:
                r.encoding = r.apparent_encoding
                return r.text
            print("HTTP", r.status_code, url)
            if r.status_code == 404:
                return None
        except Exception as e:
            print("NG", url, e)
        time.sleep(3 * (i + 1))
    return None


def find_meet(year: int) -> list[tuple[str, date, int, str]]:
    """[(jcd, 初日, 日数, 題名)]"""
    html = get(f"{BASE}/owpc/pc/race/monthlyschedule?ym={year}12")
    out = []
    if html:
        try:
            from metaboatrace.scrapers.official.website.v1707.pages.monthly_schedule_page.scraping import extract_events
            for ev in extract_events(StringIO(html)):
                t = unicodedata.normalize("NFKC", ev.title)
                if ("グランプリ" in t or "賞金王" in t) and (ev.grade.name == "SG" or "SG" in t or "賞金王決定" in t):
                    out.append((f"{int(ev.stadium_tel_code.value):02d}", ev.starts_on, int(ev.days), t))
        except Exception as e:
            print(year, "月間スケジュールの読み取り失敗", e)
    if out:
        return out
    # 予備: 12/15〜31 の各場の12Rの題名で探す
    for d in range(18, 26):
        dd = date(year, 12, d)
        for j in range(1, 25):
            h = get(f"{BASE}/owpc/pc/race/raceresult?rno=12&jcd={j:02d}&hd={dd:%Y%m%d}")
            if not h:
                continue
            s = BeautifulSoup(h, "html.parser")
            n = s.select_one(".heading2_titleName")
            t = unicodedata.normalize("NFKC", n.get_text(" ", strip=True)) if n else ""
            if "グランプリ" in t or "賞金王" in t:
                print(year, "予備の探し方で発見", j, dd, t)
                return [(f"{j:02d}", dd - timedelta(days=6), 13, t)]  # 前後を広めに読む(結果の無い日は飛ばす)
    return []


def parse(html: str) -> list[dict] | None:
    s = BeautifulSoup(html, "html.parser")
    tabs = s.select(".table1")
    if len(tabs) < 3:
        return None
    meet = s.select_one(".heading2_titleName")
    rt = s.select_one(".title16_titleDetail__add2020") or s.select_one("h3")
    meet = unicodedata.normalize("NFKC", meet.get_text(" ", strip=True)) if meet else ""
    rt = unicodedata.normalize("NFKC", rt.get_text(" ", strip=True)) if rt else ""
    rt = re.sub(r"\s+", " ", rt).strip()
    boats = {}
    for row in tabs[1].select("tbody"):
        td = [x.get_text(" ", strip=True) for x in row.select("td")]
        if len(td) < 3:
            continue
        mark = unicodedata.normalize("NFKC", td[0])
        try:
            pit = int(unicodedata.normalize("NFKC", td[1]))
        except ValueError:
            continue
        name = re.sub(r"\s+", "", re.sub(r"^\d{4}", "", td[2]))
        boats[pit] = {"pit": pit, "racer": name, "arrival": mark if mark.isdigit() else "", "mark": "" if mark.isdigit() else mark}
    for course, row in enumerate(tabs[2].select("tbody tr"), 1):
        n = row.select_one(".table1_boatImage1Number")
        t = row.select_one(".table1_boatImage1TimeInner")
        if not n:
            continue
        pit = int(unicodedata.normalize("NFKC", n.get_text(strip=True)))
        tt = t.get_text(" ", strip=True) if t else ""
        m = re.search(r"(F?)\.(\d{1,2})", tt)
        st = (("-" if m.group(1) else "") + f"0.{m.group(2)}") if m else tt
        trick = (re.search(r"([一-鿐ぁ-ん]+)", tt) or [None, ""])[1] if tt else ""
        boats.setdefault(pit, {"pit": pit})
        boats[pit].update(course=course, st=st, trick=trick)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html).replace("&yen;", "¥"))
    tri = re.search(r"3連単\s*([1-6])\s*-\s*([1-6])\s*-\s*([1-6])\s*[¥\\]\s*([\d,]+)", text)
    trio = re.search(r"3連複\s*([1-6])\s*=\s*([1-6])\s*=\s*([1-6])\s*[¥\\]\s*([\d,]+)", text)
    exa = re.search(r"2連単\s*([1-6])\s*-\s*([1-6])\s*[¥\\]\s*([\d,]+)", text)
    common = {"meet": meet, "race_title": rt,
              "trifecta": "-".join(tri.groups()[:3]) if tri else "",
              "trifecta_pay": tri[4].replace(",", "") if tri else "",
              "trio_pay": trio[4].replace(",", "") if trio else "",
              "exacta_pay": exa[3].replace(",", "") if exa else ""}
    return [{**common, **b} for _p, b in sorted(boats.items())]


def main(a: int, b: int) -> None:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "races.csv")
    done = set()
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            done.add(int(r["year"]))
    new = not os.path.exists(path)
    f = open(path, "a", encoding="utf-8", newline="")
    w = csv.DictWriter(f, fieldnames=COLS)
    if new:
        w.writeheader()
    meets = open(os.path.join(OUT, "meets.csv"), "a", encoding="utf-8", newline="")
    for y in range(a, b + 1):
        if y in done:
            print(y, "取得済み")
            continue
        ms = find_meet(y)
        print(y, "節", ms)
        if not ms:
            meets.write(f"{y},,,,見つからず\n")
            meets.flush()
            continue
        for jcd, start, days, title in ms:
            meets.write(f"{y},{jcd},{start},{days},{title}\n")
            meets.flush()
            n = 0
            for k in range(days):
                d = start + timedelta(days=k)
                if d.year != y:
                    continue
                for rno in range(1, 13):
                    h = get(f"{BASE}/owpc/pc/race/raceresult?rno={rno}&jcd={jcd}&hd={d:%Y%m%d}")
                    rows = parse(h) if h else None
                    if not rows:
                        if rno == 1:
                            break  # その日は開催なし・結果なし
                        continue
                    for r in rows:
                        w.writerow({"year": y, "date": str(d), "jcd": jcd, "rno": rno, **{c: r.get(c, "") for c in COLS[5:]}, "meet": r.get("meet", "")})
                    n += 1
                f.flush()
            print(y, jcd, title, f"{n}R 取得")
    f.close()
    meets.close()


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
