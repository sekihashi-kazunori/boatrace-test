"""WIN5 の法則さがし(紙上)。2026-12-03 ご主人様「WIN5は頑張って法則見つけて!」
keiba/win5/history.csv(過去のWIN5)と keiba/*.csv(JRA全レース・確定単勝オッズ)を使う。
注意: 確定オッズで判断しているので、実際(締切前のオッズ)より少し有利。
    python -m src.tools.win5_laws
"""
import csv, glob, math, collections, statistics, bisect
from src.tools.keiba_similar_build import feats

def load_races():
    R = collections.defaultdict(list)
    for p in sorted(glob.glob('keiba/20*.csv')):
        for r in csv.DictReader(open(p, encoding='utf-8')): R[r['race_id']].append(r)
    out = {}
    for rid, hs in R.items():
        run = [h for h in hs if h['rank'] not in ('除', '取') and h['popularity'].isdigit()]
        try: od = sorted(float(h['win_odds']) for h in run)
        except ValueError: continue
        w = [int(h['popularity']) for h in run if h['rank'] == '1']
        if len(run) < 5 or not w: continue
        h0 = run[0]
        out[rid] = dict(date=h0['race_date'], odds=od, wp=min(w), n=len(run), surf=h0['surface'][:1], cls=h0['race_class'], f=feats(od))
    return out

def main():
    R = load_races()
    W = []
    for h in csv.DictReader(open('keiba/win5/history.csv')):
        ids = h['race_ids'].split()
        if all(i in R for i in ids) and h['payout']:
            W.append(dict(date=h['date'], legs=[R[i] for i in ids], pay=int(h['payout']), carry=h['carryover']))
    print(f'WIN5 {len(W)}回({W[0]["date"]}〜{W[-1]["date"]})、全レース {len(R):,}R\n')

    # 1. 勝ち馬の人気
    legs = [l for w in W for l in w['legs']]
    c = collections.Counter(min(l['wp'], 10) for l in legs)
    print('## 1. WIN5の各レースの勝ち馬の人気(5レース×回数)')
    acc = 0
    for k in range(1, 11):
        acc += c[k]; print(f'  {k if k<10 else "10以上"}番人気: {c[k]/len(legs)*100:4.1f}%  (累計 {acc/len(legs)*100:4.1f}%)')
    for pos in range(5):
        ws = [w['legs'][pos]['wp'] for w in W]
        print(f'  {pos+1}レース目: 1番人気の勝率 {sum(x==1 for x in ws)/len(ws)*100:.0f}% / 3番人気以内 {sum(x<=3 for x in ws)/len(ws)*100:.0f}% / 6番人気以下 {sum(x>=6 for x in ws)/len(ws)*100:.0f}%')
    allfav = sum(all(l['wp'] <= 3 for l in w['legs']) for w in W)
    print(f'  5レース全部が3番人気以内で決まった回: {allfav}/{len(W)} ({allfav/len(W)*100:.0f}%)')
    k6 = collections.Counter(sum(l['wp'] >= 6 for l in w['legs']) for w in W)
    print('  6番人気以下が勝ったレースの数(1回のWIN5で): ' + ' / '.join(f'{k}つ {v}回' for k, v in sorted(k6.items())))

    # 2. 1番人気の単勝オッズと実際の勝率(全レース)
    print('\n## 2. 1番人気の単勝オッズ別の勝率(全レース)と 0.8÷オッズ の見込み')
    for lo, hi in [(1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3), (3, 4), (4, 6), (6, 99)]:
        rs = [r for r in R.values() if lo <= r['odds'][0] < hi]
        if rs:
            act = sum(r['wp'] == 1 for r in rs)/len(rs); imp = statistics.mean(0.8/r['odds'][0] for r in rs)
            print(f'  {lo}〜{hi}倍: {len(rs):5d}R 実際 {act*100:4.1f}% / 見込み {imp*100:4.1f}%  ({"人気より強い" if act>imp+.02 else "人気より弱い" if act<imp-.02 else "ほぼ見込みどおり"})')

    # 3. 人気順ごとの勝率(全レース) 見込みと実際
    print('\n## 3. 人気順ごとの勝率(全レース): 実際 / 見込み(0.8÷オッズ)')
    for k in range(1, 9):
        rs = [r for r in R.values() if len(r['odds']) >= k]
        act = sum(r['wp'] == k for r in rs)/len(rs); imp = statistics.mean(0.8/r['odds'][k-1] for r in rs)
        print(f'  {k}番人気: 実際 {act*100:4.1f}% / 見込み {imp*100:4.1f}%  比 {act/imp:.2f}')

    # 4. 条件別の1番人気の勝率
    print('\n## 4. 条件別の1番人気の勝率(全レース)')
    def grp(name, key):
        g = collections.defaultdict(list)
        for r in R.values(): g[key(r)].append(r['wp'] == 1)
        print(f'  {name}: ' + ' / '.join(f'{k} {sum(v)/len(v)*100:.0f}%({len(v)})' for k, v in sorted(g.items()) if len(v) >= 50))
    grp('芝・ダ', lambda r: r['surf'])
    grp('頭数', lambda r: '〜10頭' if r['n'] <= 10 else '11〜14頭' if r['n'] <= 14 else '15頭〜')
    grp('クラス', lambda r: 'オープン' if 'オープン' in r['cls'] else '3勝' if '3勝' in r['cls'] else '2勝' if '2勝' in r['cls'] else '1勝' if '1勝' in r['cls'] else '新馬未勝利')
    grp('2番人気÷1番人気', lambda r: '1.5倍未満(拮抗)' if r['odds'][1]/r['odds'][0] < 1.5 else '1.5〜2.5倍' if r['odds'][1]/r['odds'][0] < 2.5 else '2.5倍以上(抜けた1番人気)')

    # 5. 買い方の検証(50点・100点)
    rows = sorted(R.items(), key=lambda kv: kv[1]['date'])
    mu = [statistics.mean(r['f'][i] for _, r in rows) for i in range(10)]
    sd = [statistics.pstdev([r['f'][i] for _, r in rows]) or 1 for i in range(10)]
    for _, r in rows: r['z'] = [(v-m)/s for v, m, s in zip(r['f'], mu, sd)]
    dates = [r['date'] for _, r in rows]

    def pop_probs_market(l):
        p = [0.8/o for o in l['odds']]; s = sum(p); return [x/s for x in p]
    ratio = {}
    for k in range(1, 19):
        rs = [r for r in R.values() if len(r['odds']) >= k]
        ratio[k] = (sum(r['wp'] == k for r in rs)/len(rs)) / statistics.mean(0.8/r['odds'][k-1] for r in rs)
    def pop_probs_bias(l):
        p = [0.8/o*ratio.get(i+1, 1) for i, o in enumerate(l['odds'])]; s = sum(p); return [x/s for x in p]
    def pop_probs_knn(l, k=100):
        cut = bisect.bisect_left(dates, l['date'])
        z = [(v-m)/s for v, m, s in zip(l['f'], mu, sd)]
        ds = sorted((sum((a-b)**2 for a, b in zip(z, r['z'])), r['wp']) for _, r in rows[:cut])[:k]
        cnt = collections.Counter(w for _, w in ds)
        mk = pop_probs_market(l)
        return [(cnt[i+1] + 5*mk[i])/(k+5) for i in range(len(l['odds']))]

    def greedy(P, maxpts):
        k = [1]*5; cum = [P[i][0] for i in range(5)]
        while True:
            best = None
            for i in range(5):
                if k[i] >= len(P[i]): continue
                nk = k[:]; nk[i] += 1
                if math.prod(nk) > maxpts: continue
                sc = math.log((cum[i]+P[i][k[i]])/cum[i]) / math.log(nk[i]/k[i])
                if best is None or sc > best[0]: best = (sc, i)
            if not best: return k
            i = best[1]; cum[i] += P[i][k[i]]; k[i] += 1

    print('\n## 5. 買い方の検証(人気順に頭数を配る。同じ点数で「全部当たる確率」が最大になるように)')
    print('  A 見込みどおり(0.8÷オッズ) / B 人気順の偏りを直す(全レースの実際÷見込み) / C 似たレース(その日より前の100件)の勝ち馬の人気')
    from functools import lru_cache
    knn_cache = {}
    for maxpts in (50, 100, 200):
        for name, fn in (('A', pop_probs_market), ('B', pop_probs_bias), ('C', None)):
            cost = ret = hits = 0; pred = 0.0
            for w in W:
                if fn is None:
                    P = []
                    for l in w['legs']:
                        key = id(l)
                        if key not in knn_cache: knn_cache[key] = pop_probs_knn(l)
                        P.append(knn_cache[key])
                else:
                    P = [fn(l) for l in w['legs']]
                k = greedy(P, maxpts); cost += math.prod(k)*100
                pred += math.prod(sum(P[i][:k[i]]) for i in range(5))
                if all(l['wp'] <= kk for l, kk in zip(w['legs'], k)): hits += 1; ret += w['pay']
            print(f'  {maxpts}点 {name}: 的中 {hits}/{len(W)}回 ({hits/len(W)*100:.1f}%、見込み {pred/len(W)*100:.1f}%)  投資 {cost:,} 払戻 {ret:,}  回収率 {ret/cost*100:.0f}%')
    print('  ※ B の偏りの直し方は全期間の数字で作っているので少し甘い。C はその日より前のレースだけで作っている')

if __name__ == '__main__':
    main()
