"""
ボートレース公式サイトからデータを取得するモジュール
"""
import re
from datetime import date
from typing import Optional

import time as _time

import requests
from bs4 import BeautifulSoup

_LAST = [0.0]


def _get(url, **kw):
    """2026-11-18: 公式サイトに短時間に大量に取りに行って403(アクセス拒否)になり、予想が昼から止まった。
    1回ごとに最低1.2秒あけて、やさしく取りに行く"""
    wait = 1.2 - (_time.time() - _LAST[0])
    if wait > 0:
        _time.sleep(wait)
    _LAST[0] = _time.time()
    try:
        res = requests.get(url, **kw)
    except requests.RequestException as e:
        print(f"[_get] requestsで取得失敗 {e} → curlで再挑戦")
        res = None
    if res is not None and res.status_code != 403:
        return res
    # 2026-11-18: Pythonの通信のしかた(TLS)によって公式サイトが403で弾き、15:30〜18:10の22レースを落とした。
    # 403が出たら、別の通信の仕組み(curl)で取り直す予備の手。curlでも駄目なら元の結果(403)を返す。
    alt = _get_by_curl(url, kw.get("headers") or {}, kw.get("timeout", 15))
    if alt is not None:
        print(f"[_get] 403のためcurlで取り直し成功 {url}")
        return alt
    if res is None:
        raise requests.ConnectionError(f"取得失敗(requests・curlとも) {url}")
    return res


def _get_by_curl(url, headers, timeout):
    import subprocess
    cmd = ["curl", "-sS", "-L", "--compressed", "--max-time", str(int(timeout) + 5), "-w", "\n%{http_code}"]
    for k, v in headers.items():
        cmd += ["-H", f"{k}: {v}"]
    cmd.append(url)
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=int(timeout) + 10).stdout
    except Exception as e:
        print(f"[_get] curlも失敗 {e}")
        return None
    body, _, code = out.rpartition(b"\n")
    if not code.strip().isdigit() or int(code) != 200:
        print(f"[_get] curlも失敗 status={code.strip().decode(errors='replace')}")
        return None
    r = requests.models.Response()
    r.status_code = 200
    r._content = body
    r.url = url
    r.encoding = "utf-8"
    return r

BASE_URL = "https://www.boatrace.jp"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (boatrace-test research)"  # 2026-11-18: ブラウザを装ったUAが公式サイトで403になったため、正直なUAに
}


def _classify_session_from_first_deadline(deadline_times: dict[int, str]) -> str:
    """
    1Rの締切予定時刻からセッション(morning/day/nighter)を判定する。

    以前はページ上の「モーニング」「ナイター」バッジ画像のalt属性で
    判定しようとしていたが、実際のHTML構造ではalt属性が常に空で
    取得できず、全場が「day」判定になってしまうバグがあった
    (2026-10-09発覚: 12場すべてバッジ=[]でモーニング0件になった)。

    バッジ画像に頼らず、確実に取得できている実データ(締切予定時刻)
    から判定する方式に変更。1Rの締切時刻帯の目安:
      - 10時より前 → モーニング
      - 15時以降   → ナイター(サマータイム/ミッドナイトも含む)
      - それ以外   → デイ
    """
    first_deadline = deadline_times.get(1)
    if not first_deadline:
        return "day"

    m = re.match(r"(\d{1,2}):(\d{2})", first_deadline)
    if not m:
        return "day"

    hour = int(m.group(1))
    if hour < 10:
        return "morning"
    if hour >= 15:
        return "nighter"
    return "day"


def fetch_today_stadiums(target_date: Optional[date] = None, session: Optional[str] = None) -> list[dict]:
    """
    指定日(省略時は今日)に開催中のボートレース場一覧を取得する。

    session("morning"/"day"/"nighter")を指定すると、その開催時間帯の
    場だけに絞り込む。開催時間帯の判定は、場ごとの1Rの締切予定時刻を
    見て行う(詳細は _classify_session_from_first_deadline を参照)。

    Returns:
        [{"stadium_code": "01", "stadium_name": "桐生", "session": "morning"}, ...]
    """
    if target_date is None:
        target_date = date.today()
    hd = target_date.strftime("%Y%m%d")

    url = f"{BASE_URL}/owpc/pc/race/index?hd={hd}"
    res = _get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding

    soup = BeautifulSoup(res.text, "html.parser")

    stadiums = []
    seen = set()

    for link in soup.select("a[href*='raceindex'][href*='jcd=']"):
        href = link.get("href", "")
        m = re.search(r"jcd=(\d+)", href)
        if not m:
            continue
        stadium_code = m.group(1)
        if stadium_code in seen:
            continue

        # 場の名前自体は、raceindexリンクのテキスト(実はレースタイトル)
        # ではなく、同じ行にある場名画像(例: alt="桐生")から取る。
        row = link.find_parent("tr")
        stadium_name = None
        if row is not None:
            for img in row.find_all("img"):
                alt = img.get("alt", "")
                src = img.get("src", "")
                if alt and "text_place" in src:
                    stadium_name = alt
                    break

        if not stadium_name:
            continue

        seen.add(stadium_code)

        try:
            deadline_times = fetch_race_deadline_times(stadium_code, target_date)
        except Exception as e:
            print(f"締切予定時刻取得失敗(開催時間帯判定用) 場コード={stadium_code}: {e}")
            deadline_times = {}

        stadium_session = _classify_session_from_first_deadline(deadline_times)

        print(
            f"場コード={stadium_code} 場名={stadium_name} "
            f"1R締切={deadline_times.get(1)} 判定={stadium_session}"
        )

        stadiums.append({
            "stadium_code": stadium_code,
            "stadium_name": stadium_name,
            "session": stadium_session,
            "deadline_times": deadline_times,
        })

    if session is not None:
        filtered = [s for s in stadiums if s["session"] == session]
        print(f"session={session} 絞り込み後: {len(filtered)}場（全{len(stadiums)}場中）")
        return filtered

    return stadiums


def fetch_race_card(stadium_code: str, race_number: int, target_date: Optional[date] = None) -> dict:
    """
    指定場・指定レースの出走表を取得する。

    Args:
        stadium_code: 場コード(例 "01" = 桐生)
        race_number: レース番号(1〜12)
        target_date: 対象日(省略時は今日)

    Returns:
        {
            "stadium_code": "01",
            "race_number": 1,
            "date": "20260919",
            "racers": [
                {"lane": 1, "name": "選手名", "number": "1234", ...},
                ...
            ]
        }
    """
    if target_date is None:
        target_date = date.today()
    hd = target_date.strftime("%Y%m%d")

    url = (
        f"{BASE_URL}/owpc/pc/race/racelist"
        f"?rno={race_number}&jcd={stadium_code}&hd={hd}"
    )
    res = _get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding

    soup = BeautifulSoup(res.text, "html.parser")

    racers = []

    # 出走表テーブルの各艇(1〜6号艇)をパース
    for row in soup.select("tbody.is-fs12 tr"):
        cells = row.find_all("td")
        if len(cells) < 2:
            continue

        boat_color_cell = next(
            (c for c in cells if any(
                cls.startswith("is-boatColor") for cls in c.get("class", [])
            )),
            None
        )
        if boat_color_cell is None:
            continue

        try:
            lane = int(boat_color_cell.get_text(strip=True))
        except ValueError:
            continue

        name_tag = cells[1].find("a")
        name = name_tag.get_text(strip=True) if name_tag else None

        number_tag = cells[1].find("div", class_="is-fs11")
        racer_number = None
        if number_tag:
            m = re.search(r"\d{4}", number_tag.get_text())
            if m:
                racer_number = m.group()

        lineh2 = row.find_all("td", class_="is-lineH2")
        national_win_rate = None
        local_win_rate = None
        motor_2rate = None
        boat_2rate = None
        avg_st = None
        top2 = flying = age = weight = None
        # 2026-10-26: 見落とし補正AI(実験枠②)用に 年齢・体重・F数・全国2連率 も読む
        m_aw = re.search(r"(\d+)歳/([\d.]+)kg", row.get_text(" ", strip=True))
        if m_aw:
            age, weight = int(m_aw.group(1)), float(m_aw.group(2))
        if len(lineh2) >= 5:
            try:
                m_f = re.search(r"F(\d+)", lineh2[0].get_text())
                flying = int(m_f.group(1)) if m_f else None
                top2 = float(lineh2[1].get_text(separator="|").split("|")[1])
            except (ValueError, IndexError):
                pass
            # 2026-10-24: 平均ST(F数|L数|平均ST)。外枠の頭検証枠(津 6-1-全)で使う
            try:
                m_st = re.findall(r"\d?\.\d{2}", lineh2[0].get_text(separator="|"))
                avg_st = float(m_st[-1]) if m_st else None
            except (ValueError, IndexError):
                pass
            try:
                national_win_rate = float(lineh2[1].get_text(separator="|").split("|")[0])
            except (ValueError, IndexError):
                pass
            try:
                local_win_rate = float(lineh2[2].get_text(separator="|").split("|")[0])
            except (ValueError, IndexError):
                pass
            try:
                motor_2rate = float(lineh2[3].get_text(separator="|").split("|")[1])
            except (ValueError, IndexError):
                pass
            try:
                boat_2rate = float(lineh2[4].get_text(separator="|").split("|")[1])
            except (ValueError, IndexError):
                pass

        m_cls = re.search(r"\b(A1|A2|B1|B2)\b", row.get_text(" ", strip=True))
        racer_class = m_cls.group(1) if m_cls else None

        racers.append({
            "lane": lane,
            "name": name,
            "number": racer_number,
            "racer_class": racer_class,
            "national_win_rate": national_win_rate,
            "local_win_rate": local_win_rate,
            "motor_2rate": motor_2rate,
            "boat_2rate": boat_2rate,
            "avg_st": avg_st,
            "top2": top2,
            "flying": flying,
            "age": age,
            "weight": weight,
        })

    return {
        "stadium_code": stadium_code,
        "race_number": race_number,
        "date": hd,
        "racers": racers,
    }


_EXH_RE = re.compile(r"^[5-8]\.\d{2}$")
_TILT_RE = re.compile(r"^-?[0-3]\.\d$")


def _parse_before_info_table(html: str) -> tuple[dict[int, float], dict[int, float]]:
    """直前情報ページの表から、艇番ごとの展示タイム・チルトを読む。

    以前は「展示タイム」の文字の後ろ4000文字を正規表現でなめていたが、
    6艇分の表はそれより長く、全艇分を取れていなかった(2026-10-10発覚、
    通知に「展示タイム未発表のまま予想」が出続けた)。
    表は艇ごとに <tbody> が分かれ、1行目に 枠/写真/名前/体重/展示タイム/
    チルト/プロペラ… のセルが並ぶので、艇ごとに1行目のセルを見る。
    展示タイムは「6.78」、チルトは「-0.5」の形のセルとして判別する
    (体重は「52.0kg」なので混ざらない)。
    """
    soup = BeautifulSoup(html, "html.parser")
    exhibition: dict[int, float] = {}
    tilt: dict[int, float] = {}

    for table in soup.find_all("table"):
        header = table.get_text(" ", strip=True)
        if "展示" not in header or "チルト" not in header:
            continue
        for tbody in table.find_all("tbody"):
            tr = tbody.find("tr")
            if tr is None:
                continue
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            if not cells or not cells[0].isdigit():
                continue
            lane = int(cells[0])
            if not 1 <= lane <= 6:
                continue
            exh_idx = next((i for i, c in enumerate(cells) if _EXH_RE.match(c)), None)
            if exh_idx is not None:
                exhibition[lane] = float(cells[exh_idx])
                tilt_cell = next((c for c in cells[exh_idx + 1:] if _TILT_RE.match(c)), None)
            else:
                tilt_cell = next((c for c in cells[1:] if _TILT_RE.match(c)), None)
            if tilt_cell is not None:
                tilt[lane] = float(tilt_cell)
        if exhibition or tilt:
            break
    return exhibition, tilt


def _parse_parts(html: str) -> dict[int, dict]:
    """2026-12-17 ご主人様「勉強しろよ!」: 直前情報の表から、艇ごとの プロペラ(新)・部品交換・調整重量 を読む(記録用)。
    13万Rの検証で、勝率・モーター・展示だけでは どの買い方も回収75%前後で頭打ちだった(みんなが見ている数字だから)。
    今まで読み捨てていた現場の情報(部品交換・新プロペラ・調整重量)を毎日 plans/parts/日付.csv に残し、
    着順との関係を測る。予想の中身はまだ変えない(測ってから比較表をご主人様に見せる)。
    表は艇ごとに <tbody>。1行目 = 枠/写真/名前/体重/展示/チルト/プロペラ/部品交換…、3行目の先頭 = 調整重量。"""
    out: dict[int, dict] = {}
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        if "部品交換" not in table.get_text(" ", strip=True):
            continue
        for tbody in table.find_all("tbody"):
            trs = tbody.find_all("tr")
            if not trs:
                continue
            cells = [td.get_text(strip=True) for td in trs[0].find_all("td")]
            if len(cells) < 8 or not cells[0].isdigit() or not 1 <= int(cells[0]) <= 6:
                continue
            adj = None
            if len(trs) >= 3:
                c2 = [td.get_text(strip=True) for td in trs[2].find_all("td")]
                try:
                    adj = float(c2[0]) if c2 else None
                except ValueError:
                    adj = None
            out[int(cells[0])] = {"propeller": cells[6], "parts": cells[7], "adjust_weight": adj}
        if out:
            break
    return out


def _save_parts(stadium_code: str, race_number: int, target_date, parts: dict[int, dict]) -> None:
    import csv as _csv
    import os as _os
    from datetime import datetime as _dt
    if not parts:
        return
    path = f"plans/parts/{target_date}.csv"
    _os.makedirs("plans/parts", exist_ok=True)
    new = not _os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = _csv.writer(f)
        if new:
            w.writerow(["stadium_code", "race_number", "lane", "propeller", "parts", "adjust_weight", "captured_at"])
        now = _dt.now().strftime("%H:%M:%S")
        for lane in sorted(parts):
            p = parts[lane]
            w.writerow([stadium_code, race_number, lane, p["propeller"], p["parts"], p["adjust_weight"], now])


LAST_WEATHER: dict = {}
CANCELLED: dict = {}


def parse_weather(html: str) -> dict:
    """直前情報ページの「風速 3m」「波高 5cm」を読む(2026-10-12〜 江戸川の波高条件用)。"""
    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
    out = {}
    m = re.search(r"風速\s*(\d+)\s*m", text)
    if m:
        out["wind"] = int(m.group(1))
    m = re.search(r"波高\s*(\d+)\s*cm", text)
    if m:
        out["wave"] = int(m.group(1))
    m = re.search(r"(晴|曇り|雨|雪|霧)", text[text.find("風速") - 300: text.find("風速")] if "風速" in text else text)
    if m:
        out["weather"] = m.group(1)
    return out


def fetch_before_info(stadium_code: str, race_number: int, target_date: Optional[date] = None) -> list[dict]:
    """
    直前情報ページから、各艇の展示タイム・チルトを取得する。

    NOTE: このページのHTML構造も未検証。締切直前(だいたい15〜20分前)に
    ならないと展示タイム自体がまだ発表されていないので、それより早い
    時間に呼ぶと0件になるのは異常ではない。取得件数が0件かどうかは
    ログの「展示タイム取得件数」を見て、時間帯のせいか構造のせいか
    切り分けること。

    Returns:
        [{"lane": 1, "exhibition_time": 6.76, "tilt": -0.5}, ...]
    """
    if target_date is None:
        target_date = date.today()
    hd = target_date.strftime("%Y%m%d")

    url = f"{BASE_URL}/owpc/pc/race/beforeinfo?rno={race_number}&jcd={stadium_code}&hd={hd}"
    res = _get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding

    print(f"直前情報ページ status_code={res.status_code} 本文長={len(res.text)}文字")
    print(f"'展示タイム'という文字列が本文に含まれるか: {'展示タイム' in res.text}")
    print(f"'チルト'という文字列が本文に含まれるか: {'チルト' in res.text}")

    # 2026-11-18 執事: 若松がこの日「中止」(日付タブに「11月18日 中止」)なのに、展示待ち→失敗を繰り返していた。
    # 中止の日は印を付け、最終予想側で「開催中止」として静かに外す
    _day_txt = f"{target_date.month}月{target_date.day}日"
    _plain = BeautifulSoup(res.text, "html.parser").get_text(" ", strip=True)
    CANCELLED[(stadium_code, str(target_date))] = bool(re.search(_day_txt + r"\s*(中止|順延)", _plain))
    if CANCELLED[(stadium_code, str(target_date))]:
        print(f"開催中止の表示あり: {stadium_code} {_day_txt}")

    exhibition_by_lane, tilt_by_lane = _parse_before_info_table(res.text)
    LAST_WEATHER[(stadium_code, race_number, str(target_date))] = parse_weather(res.text)
    print(f"水面気象: {LAST_WEATHER[(stadium_code, race_number, str(target_date))]}")
    print(f"展示タイム取得件数: {len(exhibition_by_lane)}件（本来6件） 中身={exhibition_by_lane}")
    print(f"チルト取得件数: {len(tilt_by_lane)}件（本来6件） 中身={tilt_by_lane}")

    if not exhibition_by_lane:
        # 2026-11-18 執事: 若松だけ締切9分前でも展示0/6艇が続いた。ページの中身を残して原因を切り分ける
        try:
            import os as _os
            _os.makedirs("logs", exist_ok=True)
            with open(f"logs/beforeinfo_{stadium_code}_{race_number}.html", "w", encoding="utf-8") as _f:
                _f.write(res.text)
        except Exception:
            pass

    try:  # 2026-12-17: 部品交換・新プロペラ・調整重量を記録(展示タイムが出てからの分だけ。失敗しても予想は止めない)
        if exhibition_by_lane:
            _save_parts(stadium_code, race_number, target_date, _parse_parts(res.text))
    except Exception as e:
        print(f"部品交換の記録失敗: {e}")
    st_by_lane, course_by_lane = _parse_start_exhibition(res.text)
    entries = []
    for lane in range(1, 7):
        entries.append({
            "lane": lane,
            "exhibition_time": exhibition_by_lane.get(lane),
            "tilt": tilt_by_lane.get(lane),
            "start_timing": st_by_lane.get(lane),
            "course": course_by_lane.get(lane),
        })
    return entries


def _parse_start_exhibition(html: str) -> tuple[dict[int, float], dict[int, int]]:
    """2026-10-26: スタート展示の表から 艇番ごとの展示ST(フライングはマイナス) と 進入コース(上から順) を読む。"""
    soup = BeautifulSoup(html, "html.parser")
    st: dict[int, float] = {}
    course: dict[int, int] = {}
    for table in soup.find_all("table"):
        if "スタート展示" not in table.get_text(" ", strip=True)[:200]:
            continue
        for i, div in enumerate(table.find_all("div", class_="table1_boatImage1")):
            num = div.find("span", class_="table1_boatImage1Number")
            tm = div.find("span", class_="table1_boatImage1Time")
            try:
                lane = int(num.get_text(strip=True))
            except (AttributeError, ValueError):
                continue
            course[lane] = i + 1
            txt = tm.get_text(strip=True) if tm else ""
            m = re.search(r"(F)?\s*(\d*\.\d+)", txt)
            if m:
                v = float(m.group(2))
                st[lane] = -v if m.group(1) else v
        if course:
            break
    return st, course


def fetch_race_deadline_times(stadium_code: str, target_date: Optional[date] = None) -> dict[int, str]:
    """
    指定場のその日の締切予定時刻(1R〜12R)を取得する。
    出走表ページ上部の「締切予定時刻」の行から、レース番号ごとの
    時刻(HH:MM)をまとめて取ってくる。1回のリクエストで場全体の
    12レース分が載っているので、レースごとに呼ぶ必要はない。

    Returns:
        {1: "10:10", 2: "10:41", ...}
    """
    if target_date is None:
        target_date = date.today()
    hd = target_date.strftime("%Y%m%d")

    url = f"{BASE_URL}/owpc/pc/race/racelist?rno=1&jcd={stadium_code}&hd={hd}"
    res = _get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding

    idx = res.text.find("締切予定時刻")
    if idx == -1:
        print("締切予定時刻の行が見つかりませんでした")
        return {}

    chunk = res.text[idx: idx + 4000]
    times = re.findall(r"\d{1,2}:\d{2}", chunk)
    print(f"締切予定時刻取得件数: {len(times)}件（本来12件）")

    return {race_number: t for race_number, t in enumerate(times[:12], start=1)}


def fetch_odds_3rentan(stadium_code: str, race_number: int, target_date: Optional[date] = None) -> dict[tuple[int, int, int], float]:
    """
    指定場・指定レースの3連単オッズを取得する。

    以前は独自に "table.is-w495" というCSSクラスでオッズテーブルを
    探していたが、実際のページでは存在しないクラス名で、常に0件
    だった(2026-10-09発覚)。公式のmetaboatrace.scrapersライブラリ
    (odds/trifecta_page)が正しいセレクタ(".table1"の2番目のテーブル、
    "td.oddsPoint")で実装済みなので、それを使う形に修正。

    Returns:
        {(1, 6, 5): 7.4, (1, 5, 6): 8.7, ...}
    """
    from io import StringIO

    from metaboatrace.models.stadium import StadiumTelCode
    from metaboatrace.scrapers.official.website.v1707.pages.race.odds.trifecta_page import (
        location as odds_location,
    )
    from metaboatrace.scrapers.official.website.v1707.pages.race.odds.trifecta_page import (
        scraping as odds_scraping,
    )

    if target_date is None:
        target_date = date.today()

    stadium_tel_code = StadiumTelCode(int(stadium_code))
    url = odds_location.create_odds_page_url(target_date, stadium_tel_code, race_number)

    res = _get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding

    odds_list = odds_scraping.extract_odds(StringIO(res.text))

    odds_map = {
        tuple(odd.betting_numbers): odd.ratio
        for odd in odds_list
        if odd.ratio is not None
    }

    print(f"3連単オッズ取得件数: {len(odds_map)}件（本来120件）")
    return odds_map
