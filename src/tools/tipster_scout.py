"""予想家さがし(2026-12-27 ご主人様「的中率の高い予想屋を探して」「とりあえず300人くらい探して的中率回収率高い予想屋10人に絞って集計しろ！」)。

note.com の競艇・ボートレース予想の記事から予想家を集め、無料で読める部分に買い目が載っている予想家だけを、
公開時刻が締切より前の買い目で、実際の結果(odds_hist2 の払戻)と突き合わせて採点する。
予想家が自分で書いている「的中率」「回収率」「的中報告」は使わない(検証できないため)。
有料部分は読まない・買わない。

    python -m src.tools.tipster_scout tags      # ハッシュタグの新着から予想家の一覧を作る -> scout/authors.json
    python -m src.tools.tipster_scout sample    # 予想家ごとに最近の記事18本の本文(無料部分)を取る -> scout/notes/<id>.json
    python -m src.tools.tipster_scout deep a,b  # 指定した予想家の過去記事を最大 DEEP_PAGES ページ分取る
(ネットに繋がる GitHub Actions の tipster_scout.yml で動かす)
"""
from __future__ import annotations

import json
import os
import sys
import time

import requests

H = {"User-Agent": "Mozilla/5.0 (boatrace-test research)"}
TAGS = ["競艇予想", "ボートレース予想", "競艇", "ボートレース", "舟券", "競艇無料予想", "ボートレース無料予想",
        "競艇予想無料", "無料予想", "競艇コロガシ", "3連単", "舟券予想"]
OUT = "scout"
SLEEP = 0.35
DEEP_PAGES = int(os.environ.get("DEEP_PAGES", "40"))
BOATWORDS = ("競艇", "ボート", "舟", "桐生", "戸田", "江戸川", "平和島", "多摩川", "浜名湖", "蒲郡", "常滑", "三国",
             "びわこ", "住之江", "尼崎", "鳴門", "丸亀", "児島", "宮島", "徳山", "下関", "若松", "芦屋", "福岡", "唐津", "大村")


def get(url):
    for i in range(3):
        try:
            r = requests.get(url, headers=H, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (403, 404):
                return None
        except Exception as e:  # noqa: BLE001
            print("NG", url, e)
        time.sleep(2 * (i + 1))
    return None


def load(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def save(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w"), ensure_ascii=False, indent=0)


def tags(max_pages=40):
    au = load(f"{OUT}/authors.json", {})
    for tag in TAGS:
        for page in range(1, max_pages + 1):
            d = get(f"https://note.com/api/v3/hashtags/{requests.utils.quote(tag)}/notes?order=new&page={page}")
            time.sleep(SLEEP)
            if not d:
                break
            d = d.get("data", {})
            for n in d.get("notes", []):
                u = n.get("user") or {}
                name = n.get("name") or ""
                if not any(w in name + (n.get("body") or "") for w in BOATWORDS):
                    continue
                a = au.setdefault(u.get("urlname"), {"nickname": u.get("nickname"), "seen": {}, "tags": []})
                a["seen"][n["key"]] = {"name": name, "price": n.get("price"), "at": n.get("publish_at")}
                if tag not in a["tags"]:
                    a["tags"].append(tag)
            if d.get("is_last_page"):
                break
        print(tag, "authors", len(au))
    save(f"{OUT}/authors.json", au)


def contents(u, pages):
    out = []
    for page in range(1, pages + 1):
        d = get(f"https://note.com/api/v2/creators/{u}/contents?kind=note&page={page}")
        time.sleep(SLEEP)
        if not d:
            break
        d = d.get("data", {})
        for c in d.get("contents", []):
            out.append({"key": c["key"], "name": c.get("name"), "price": c.get("price"), "at": c.get("publishAt")})
        if d.get("isLastPage"):
            break
    return out


def bodies(u, items, limit):
    p = f"{OUT}/notes/{u}.json"
    have = load(p, {})
    n = 0
    for c in items:
        if c["key"] in have or n >= limit:
            continue
        d = get(f"https://note.com/api/v3/notes/{c['key']}")
        time.sleep(SLEEP)
        b = ((d or {}).get("data") or {})
        have[c["key"]] = {**c, "body": b.get("body"), "can_read": b.get("can_read")}
        n += 1
    save(p, have)
    return n


def sample():
    au = load(f"{OUT}/authors.json", {})
    t0 = time.time()
    for i, u in enumerate(sorted(au, key=lambda x: -len(au[x]["seen"]))):
        if os.path.exists(f"{OUT}/notes/{u}.json") or not u:
            continue
        items = contents(u, 3)
        n = bodies(u, items, 18)
        print(i, u, len(items), n, int(time.time() - t0))
        if time.time() - t0 > float(os.environ.get("BUDGET_SEC", "5000")):
            break


def deep(users):
    t0 = time.time()
    for u in users:
        items = contents(u, DEEP_PAGES)
        n = bodies(u, items, 10 ** 6)
        print(u, len(items), n, int(time.time() - t0))
        if time.time() - t0 > float(os.environ.get("BUDGET_SEC", "6000")):
            break


def watch(pages=4):
    """2026-12-27: 記事は公開後に書き換えられる(公開時刻しか分からない)ため、締切前に執事が自分で本文を写し取った
    買い目だけを採点に使う。新着の記事を見つけたら、その時点の無料部分を captured_at 付きで保存する(最初に見た内容で固定)。"""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from src.tools.tipster_grade import parse_note
    now = datetime.now(ZoneInfo("Asia/Tokyo"))
    day = now.strftime("%Y-%m-%d")
    seen_p = f"{OUT}/snap/seen.json"
    seen = load(seen_p, {})
    au = load(f"{OUT}/authors.json", {})
    snap_p = f"{OUT}/snap/{day}.jsonl"
    os.makedirs(f"{OUT}/snap", exist_ok=True)
    new = got = 0
    t0 = time.time()
    for tag in TAGS[:4] + ["競艇無料予想", "ボートレース無料予想"]:
        for page in range(1, pages + 1):
            d = get(f"https://note.com/api/v3/hashtags/{requests.utils.quote(tag)}/notes?order=new&page={page}")
            time.sleep(SLEEP)
            if not d:
                break
            fresh = 0
            for n in (d.get("data") or {}).get("notes", []):
                k = n.get("key")
                name = n.get("name") or ""
                if not k or k in seen or not any(w in name + (n.get("body") or "") for w in BOATWORDS):
                    continue
                fresh += 1
                u = (n.get("user") or {}).get("urlname")
                a = au.setdefault(u, {"nickname": (n.get("user") or {}).get("nickname"), "seen": {}, "tags": []})
                a["seen"][k] = {"name": name, "price": n.get("price"), "at": n.get("publish_at")}
                cap = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
                b = get(f"https://note.com/api/v3/notes/{k}")
                time.sleep(SLEEP)
                body = (((b or {}).get("data") or {}).get("body")) or ""
                rec = {"key": k, "user": u, "name": name, "price": n.get("price"), "at": n.get("publish_at"),
                       "captured_at": cap}
                _, rs = parse_note({"name": name, "at": n.get("publish_at"), "body": body})
                if rs:
                    rec["body"] = body
                    rec["picks"] = [list(x) for x in rs]
                    got += 1
                with open(snap_p, "a") as fo:
                    fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                seen[k] = day
                new += 1
            if fresh == 0 or time.time() - t0 > 600:
                break
    cut = sorted(set(seen.values()))[-3:] if seen else []
    seen = {k: v for k, v in seen.items() if v in cut}
    save(seen_p, seen)
    save(f"{OUT}/authors.json", au)
    print("new", new, "with picks", got, "authors", len(au))


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "tags":
        tags()
    elif m == "sample":
        sample()
    elif m == "watch":
        watch()
    elif m == "deep":
        deep([x for x in sys.argv[2].split(",") if x])
