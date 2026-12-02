"""競馬 似たレース検索(アーティファクト)のデータを作る。
2026-12-02 ご主人様「競艇でアプリ作ったから競馬用に作りなおして！」
keiba/YYYY-MM.csv(JRA全レース・1行1頭)から、単勝オッズの形(10個の数)と結果(1〜3着の人気)を1レース1行にまとめる。
    python -m src.tools.keiba_similar_build OUTDIR
"""
import csv, glob, json, math, os, sys, collections, statistics

PLACE = {'01':'札幌','02':'函館','03':'福島','04':'新潟','05':'東京','06':'中山','07':'中京','08':'京都','09':'阪神','10':'小倉'}
SURF = {'芝':0,'ダ':1,'障':2}

def feats(odds):
    o = sorted(odds); n = len(o)
    inv = [1/x for x in o]; s = sum(inv)
    g = [math.log(o[i+1]/o[i]) for i in range(min(6, n-1))]
    mg = max(g)
    return [math.log(o[0]), math.log(o[1]/o[0]), math.log(o[2]/o[0]), math.log(o[min(4,n-1)]/o[0]),
            n, sum(x <= 10 for x in o), sum(x <= 20 for x in o), sum(inv[:3])/s, mg, g.index(mg)+1]

def cls(pops):
    if max(pops) <= 5: return 0      # 堅い
    if max(pops) >= 10: return 2     # 荒れ
    return 1

def load():
    races = collections.defaultdict(list)
    for f in sorted(glob.glob('keiba/2*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            races[r['race_id']].append(r)
    out = []
    for rid, hs in races.items():
        run = [h for h in hs if h['rank'] not in ('除', '取')]
        try: odds = [float(h['win_odds']) for h in run]
        except ValueError: continue
        if len(run) < 5 or min(odds) < 1: continue
        fin = sorted([h for h in run if h['rank'].isdigit()], key=lambda h: int(h['rank']))[:3]
        if len(fin) < 3: continue
        pops = [int(h['popularity']) for h in fin]
        fav = min(run, key=lambda h: (int(h['popularity']), float(h['win_odds'])))
        favrank = int(fav['rank']) if fav['rank'].isdigit() else 99
        h0 = run[0]
        out.append(dict(rid=rid, date=h0['race_date'], place=h0['place'], rno=int(h0['race_number']),
                        surf=SURF.get(h0['surface'][:1], 1), dist=int(h0['distance'] or 0), cls_name=h0['race_class'],
                        f=feats(odds), pops=pops, winpay=int(fin[0]['win_pay'] or 0), favrank=favrank))
    out.sort(key=lambda x: (x['date'], x['place'], x['rno']))
    return out

def knn_rate(train, mu, sd, x, k=30):
    z = [(v-m)/s for v, m, s in zip(x['f'], mu, sd)]
    ds = []
    for t in train:
        d = sum((a-b)**2 for a, b in zip(z, t['z']))
        ds.append((d, t))
    ds.sort(key=lambda q: q[0])
    nn = [t for _, t in ds[:k]]
    return sum(cls(t['pops']) == 0 for t in nn)/k, sum(cls(t['pops']) == 2 for t in nn)/k

def main(outdir):
    R = load()
    cols = list(zip(*[r['f'] for r in R]))
    mu = [statistics.mean(c) for c in cols]; sd = [statistics.pstdev(c) or 1 for c in cols]
    for r in R: r['z'] = [(v-m)/s for v, m, s in zip(r['f'], mu, sd)]
    # 答え合わせ: 2026-05 以降を、それより前だけで検索
    train = [r for r in R if r['date'] < '2026-05-01']; test = [r for r in R if r['date'] >= '2026-05-01']
    bands = [(0, .15), (.15, .3), (.3, .45), (.45, .6), (.6, 1.01)]
    agg = {b: [0, 0, 0] for b in bands}
    for x in test:
        h, _ = knn_rate(train, mu, sd, x)
        b = next(b for b in bands if b[0] <= h < b[1])
        c = cls(x['pops']); agg[b][0] += 1; agg[b][1] += c == 0; agg[b][2] += c == 2
    cal = [[b[0], b[1], n, round(k/n, 3) if n else 0, round(a/n, 3) if n else 0] for b, (n, k, a) in agg.items()]
    base = [sum(cls(r['pops']) == c for r in R)/len(R) for c in range(3)]
    rows = [[int(r['date'][2:].replace('-', '')), int(r['place']), r['rno'], r['surf'], r['dist']]
            + [round(v*100) for v in r['f']] + r['pops'] + [r['winpay'], r['favrank'], int('オープン' in r['cls_name'])] for r in R]
    data = dict(mu=mu, sd=[s for s in sd], rows=rows, names=PLACE, cal=cal, base=base,
                ntest=len(test), testfrom='2026-05', **{'from': R[0]['date'], 'to': R[-1]['date']})
    os.makedirs(outdir, exist_ok=True)
    json.dump(data, open(os.path.join(outdir, 'races.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    ex = [('2026 チャンピオンズC 想定', '2026-12-06 中京11R', [2.0,5.0,9.1,11.8,12.2,13.3,18.9,25.9,27.2,34.2,52.8,59.8,60.2,80.9,96.9,144.7])]
    byid = {}
    for f in sorted(glob.glob('keiba/2*.csv')):
        for h in csv.DictReader(open(f, encoding='utf-8')):
            byid.setdefault(h['race_id'], []).append(h)
    for lab, rid in [('2025 チャンピオンズC', '202507050211'), ('2025 ジャパンC', '202505050812'), ('2025 有馬記念', '202506050811')]:
        hs = [h for h in byid.get(rid, []) if h['rank'] not in ('除', '取')]
        if hs:
            h0 = hs[0]
            ex.append((lab, f"{h0['race_date']} {PLACE[h0['place']]}{int(h0['race_number'])}R", sorted(float(h['win_odds']) for h in hs)))
    json.dump([dict(lab=l, race=r, text='\n'.join(f'{i+1}番人気 {o}' for i, o in enumerate(od))) for l, r, od in ex],
              open(os.path.join(outdir, 'examples.json'), 'w'), ensure_ascii=False)
    print(len(R), 'races', R[0]['date'], R[-1]['date']); print('base', base); print('cal', cal)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'keiba_similar')
