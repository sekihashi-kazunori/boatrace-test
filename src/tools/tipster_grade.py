"""予想家さがしの採点(2026-12-27 ご主人様「300人くらい探して的中率回収率高い予想屋10人に絞って集計しろ！」)。

scout/notes/<予想家>.json (tipster_scout.py が保存した無料部分の本文) から 場・R・3連単の買い目 を読み取り、
実際の結果(odds_hist2 の払戻・plans/day_results)で採点する。
- 公開時刻が締切より前の記事だけを数える。締切は本文・題名の「締切16:45」「16:45〆」など、
  無ければ plans/<日>_all.json・tipster/minamo_all_<日>.csv の締切。どちらも無い記事は数えない。
- 「的中」「払戻」「倍」「回収」などを含む行(過去の的中報告)の買い目は使わない。
- 金額は予想家ごとに違うので、そろえて 1点100円 で採点する(フォーメーション 1-4-25 は 1-4-2・1-4-5 に広げる)。
- 有料部分は読んでいないので、無料部分に買い目が無い記事は数えない。

    python -m src.tools.tipster_grade            # -> scout/grade.csv(予想家ごと)・scout/grade_races.csv(レースごと)
"""
from __future__ import annotations

import csv
import glob
import html
import itertools
import json
import os
import re
import statistics
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

VEN = {"桐生": "01", "戸田": "02", "江戸川": "03", "平和島": "04", "多摩川": "05", "浜名湖": "06", "蒲郡": "07",
       "常滑": "08", "津": "09", "三国": "10", "びわこ": "11", "琵琶湖": "11", "住之江": "12", "尼崎": "13",
       "鳴門": "14", "丸亀": "15", "児島": "16", "宮島": "17", "徳山": "18", "下関": "19", "若松": "20",
       "芦屋": "21", "福岡": "22", "唐津": "23", "大村": "24"}
VRE = "|".join(sorted(VEN, key=len, reverse=True))
RACE_RE = re.compile(rf"({VRE})\s*(?:競艇場|ボートレース)?\s*[(（]?\s*(\d{{1,2}})\s*[RＲr](?![a-zA-Z])")
DL_RE = re.compile(r"(?:締切|締め切り|〆切|締)\s*[:：]?\s*(\d{1,2})[:：時](\d{2})|(\d{1,2})[:：](\d{2})\s*(?:締切|締め切り|〆|締)")
COMBO_RE = re.compile(r"(?<![\d.,/:])([1-6]{1,6})\s*[-ー－‐→]\s*([1-6]{1,6})\s*[-ー－‐→]\s*([1-6]{1,6})(?![\d.,倍円%])")
RONLY_RE = re.compile(r"^\s*[■◆●・]?\s*(\d{1,2})\s*[RＲ](?![a-zA-Z])")
VONLY_RE = re.compile(rf"({VRE})")
PDL_RE = re.compile(r"[（(]\s*(\d{1,2})[:：](\d{2})\s*[)）]")
BAD = re.compile(r"的中|払戻|払い戻|倍|回収|配当|✖|×\s*\d|万舟|実績|結果|収支|プラス|おめでと|ゲット|獲得|過去|昨日|前回")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def text(body):
    b = re.sub(r"<br\s*/?>|</p>|</h\d>|</li>", "\n", body or "")
    b = re.sub(r"<[^>]+>", "", b)
    return html.unescape(b)


def expand(a, b, c):
    out = []
    for x, y, z in itertools.product(a, b, c):
        if len({x, y, z}) == 3:
            out.append(f"{x}-{y}-{z}")
    return out


def results():
    res = {}
    for f in glob.glob(f"{R}/odds_hist2/*.csv"):
        d = os.path.basename(f)[:-4]
        for r in csv.DictReader(open(f)):
            try:
                p = json.loads(r["payouts"])
            except Exception:  # noqa: BLE001
                continue
            if p.get("trifecta"):
                res[(d, r["stadium_code"].zfill(2), int(r["race_number"]))] = (p["trifecta"][0]["combination"], int(p["trifecta"][0]["payout"]))
    for f in glob.glob(f"{R}/plans/day_results/*.csv"):
        d = os.path.basename(f)[:-4]
        for r in csv.DictReader(open(f)):
            res.setdefault((d, r["stadium_code"], int(r["race_number"])), (r["trifecta"], int(r["payout"])))
    return res


def deadlines():
    dl = {}
    for f in glob.glob(f"{R}/plans/20*_all.json"):
        d = os.path.basename(f)[:10]
        try:
            for r in json.load(open(f)):
                if r.get("deadline"):
                    dl[(d, r["stadium_code"], int(r["race_number"]))] = r["deadline"]
        except Exception:  # noqa: BLE001
            pass
    for f in glob.glob(f"{R}/tipster/minamo_all_*.csv"):
        for r in csv.DictReader(open(f)):
            if r.get("deadline"):
                dl.setdefault((r["race_date"], r["stadium_code"], int(r["race_number"])), r["deadline"])
    return dl


def parse_note(n):
    """returns list of (race_date, st, rn, deadline_text_or_None, [combos])"""
    at = n.get("at") or ""
    try:
        pub = datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ZoneInfo("Asia/Tokyo")).replace(tzinfo=None)
    except Exception:  # noqa: BLE001
        return None, []
    title = n.get("name") or ""
    lines = [title] + text(n.get("body")).split("\n")
    races = {}
    cur = None
    cur_ven = None
    md = re.search(r"(\d{1,2})[/月](\d{1,2})", title)
    rdate = pub.date()
    if md:
        try:
            cand = pub.date().replace(month=int(md.group(1)), day=int(md.group(2)))
            if abs((cand - pub.date()).days) <= 1:
                rdate = cand
        except ValueError:
            pass
    for ln in lines:
        bad = BAD.search(ln)
        m = RACE_RE.search(ln)
        m2 = RONLY_RE.match(ln)
        mv = VONLY_RE.search(ln)
        if m and not bad:
            cur_ven = VEN[m.group(1)]
            cur = (cur_ven, int(m.group(2)))
            races.setdefault(cur, {"dl": None, "c": []})
        elif m2 and cur_ven and not bad:
            cur = (cur_ven, int(m2.group(1)))
            races.setdefault(cur, {"dl": None, "c": []})
            pm = PDL_RE.search(ln)
            if pm:
                races[cur]["dl"] = f"{int(pm.group(1)):02d}:{pm.group(2)}"
        elif mv and not bad:
            cur_ven = VEN[mv.group(1)]
        if cur is None:
            continue
        dm = DL_RE.search(ln)
        if dm and races[cur]["dl"] is None:
            h, mi = (dm.group(1), dm.group(2)) if dm.group(1) else (dm.group(3), dm.group(4))
            races[cur]["dl"] = f"{int(h):02d}:{mi}"
        if BAD.search(ln):
            continue
        for a, b, c in COMBO_RE.findall(ln):
            for t in expand(a, b, c):
                if t not in races[cur]["c"]:
                    races[cur]["c"].append(t)
    return pub, [(rdate.isoformat(), st, rn, v["dl"], v["c"]) for (st, rn), v in races.items() if v["c"] and rn <= 12]


def main():
    res = results()
    dls = deadlines()
    au = json.load(open(f"{R}/scout/authors.json")) if os.path.exists(f"{R}/scout/authors.json") else {}
    rows, per = [], {}
    for f in sorted(glob.glob(f"{R}/scout/notes/*.json")):
        u = os.path.basename(f)[:-5]
        notes = json.load(open(f))
        st = per.setdefault(u, {"notes": len(notes), "free_notes": 0, "races": {}})
        for k, n in notes.items():
            if (n.get("price") or 0) == 0:
                st["free_notes"] += 1
            pub, rs = parse_note(n)
            if len(rs) > 300:  # 取り違えを避ける
                continue
            for d, s, r, dl, combos in rs:
                key = (d, s, r)
                dl = dl or dls.get(key)
                if not dl or key not in res or len(combos) > 60:
                    continue
                h, m = map(int, dl.split(":"))
                close = datetime.fromisoformat(d) + timedelta(hours=h, minutes=m)
                if pub >= close:
                    continue
                if key in st["races"]:  # 同じレースは最初の記事だけ
                    continue
                tri, pay = res[key]
                hit = tri in combos
                st["races"][key] = (len(combos) * 100, pay if hit else 0, hit, pay, (n.get("price") or 0))
                rows.append([u, d, s, r, dl, pub.strftime("%H:%M"), n.get("price") or 0, " ".join(combos), tri, pay, int(hit), k])
    os.makedirs(f"{R}/scout", exist_ok=True)
    with open(f"{R}/scout/grade_races.csv", "w", newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["tipster", "race_date", "stadium_code", "race_number", "deadline", "published", "price", "combos", "trifecta", "payout100", "hit", "note_key"])
        w.writerows(rows)
    out = []
    for u, st in per.items():
        rs = list(st["races"].items())
        n = len(rs)
        stake = sum(v[0] for _, v in rs)
        ret = sum(v[1] for _, v in rs)
        hits = [v for _, v in rs if v[2]]
        mult = statistics.median([v[1] / v[0] for v in hits]) if hits else 0
        days = sorted({k[0] for k, _ in rs})
        half = days[len(days) // 2] if days else ""
        a = [v for k, v in rs if k[0] < half]
        b = [v for k, v in rs if k[0] >= half]
        rr = lambda vs: (sum(v[1] for v in vs) / sum(v[0] for v in vs) * 100) if vs and sum(v[0] for v in vs) else 0
        out.append({"tipster": u, "nickname": (au.get(u) or {}).get("nickname", ""), "notes_read": st["notes"],
                    "free_notes": st["free_notes"], "races": n, "points_avg": round(stake / 100 / n, 1) if n else 0,
                    "hit_rate": round(len(hits) / n * 100, 1) if n else 0, "mult_median": round(mult, 2),
                    "recovery": round(ret / stake * 100, 1) if stake else 0, "stake": stake, "return": ret,
                    "first_day": days[0] if days else "", "last_day": days[-1] if days else "",
                    "rec_first_half": round(rr(a), 1), "rec_second_half": round(rr(b), 1)})
    out.sort(key=lambda x: (-x["races"]))
    with open(f"{R}/scout/grade.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(out[0].keys()) if out else ["tipster"])
        w.writeheader()
        w.writerows(out)
    print(len(per), "tipsters,", sum(1 for x in out if x["races"] > 0), "with gradable races")


if __name__ == "__main__":
    main()
