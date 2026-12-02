"""執事 → 似たレース検索アプリ(claude.ai の Artifact)へ渡す1日分のデータを作る。

2026-12-02夜 ご主人様「このアプリに執事君がデータ入れられる様に出来ないの？」:
odds_snapshots(執事が買い目を決めた時点の締切前3連単オッズ)の人気上位10点と、自信・本予想・結果・みなもさんの予想を
1日1ドキュメント(JSON)にする。毎晩の答え合わせで、この JSON を Artifact の db(collection "days"、doc_id=日付)に書く。

    python -m src.tools.app_export 2026-12-02 [出力フォルダ]   # 既定は app_export/日付.json
"""
import sqlite3, json, csv, os, sys, datetime as dt
D = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'app_export'
os.makedirs(OUT, exist_ok=True)
NM = {"01": "桐生", "02": "戸田", "03": "江戸川", "04": "平和島", "05": "多摩川", "06": "浜名湖", "07": "蒲郡",
      "08": "常滑", "09": "津", "10": "三国", "11": "びわこ", "12": "住之江", "13": "尼崎", "14": "鳴門",
      "15": "丸亀", "16": "児島", "17": "宮島", "18": "徳山", "19": "下関", "20": "若松", "21": "芦屋",
      "22": "福岡", "23": "唐津", "24": "大村"}
c = sqlite3.connect('state.db')
def rd(p):
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []
res = {(r['stadium_code'], int(r['race_number'])): (r['trifecta'], int(r['payout'] or 0)) for r in rd(f'plans/day_results/{D}.csv')}
tier = {(r['stadium_code'], int(r['race_number'])): r for r in rd(f'plans/tiers/{D}.csv')}
mi = {(r['stadium_code'], int(r['race_number'])): r for r in rd(f'tipster/minamo_all_{D}.csv')}
can = {(s, int(n)) for s, n in c.execute("select stadium_code,race_number from race_decisions where race_date=? and status='cancelled'", (D,))}
tk = {}
for s, n, bt, cb, rs in c.execute("select stadium_code,race_number,bet_type,combination,result from bet_tickets where race_date=? and bet_type in ('gen','gen_trio') order by id", (D,)):
    tk.setdefault((s, int(n)), {}).setdefault(bt, []).append((cb, rs))
races = []
for s, n, oj, ca in c.execute("select stadium_code,race_number,odds_json,created_at from odds_snapshots where race_date=? order by created_at", (D,)):
    k = (s, int(n))
    try: od = {a: float(b) for a, b in json.loads(oj or '{}').items() if b and float(b) >= 1}
    except Exception: continue
    if len(od) < 100: continue
    top = sorted(od.items(), key=lambda t: t[1])[:10]
    t = (dt.datetime.fromisoformat(ca) + dt.timedelta(hours=9)).strftime('%H:%M')
    x = {'c': s, 'n': NM.get(s, s), 'r': int(n), 't': t, 'top': '\n'.join(f'{a} {b:g}' for a, b in top)}
    tr = tier.get(k)
    if tr and tr['tier']: x['tier'] = tr['tier']
    if tr and tr['main'] == '1': x['main'] = 1
    g = tk.get(k, {})
    if g.get('gen'): x['main'] = 1; x['picks'] = '/'.join(cb for cb, _ in g['gen']); x['hit3'] = int(any(rs == 'hit' for _, rs in g['gen']))
    if g.get('gen_trio'): x['trio'] = g['gen_trio'][0][0]; x['hit2'] = int(g['gen_trio'][0][1] == 'hit')
    if k in mi: x['mi'] = mi[k]['combos'].replace(' ', '/')
    if k in can: x['res'] = '中止'
    elif k in res: x['res'], x['pay'] = res[k]
    races.append(x)
doc = {'date': D, 'updated': dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime('%Y-%m-%d %H:%M'), 'races': races}
json.dump(doc, open(f'{OUT}/{D}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(D, len(races), 'races', sum('main' in r for r in races), 'main', os.path.getsize(f'{OUT}/{D}.json'), 'bytes')
