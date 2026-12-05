"""G1の紙上予想システム(執事式)。2026-12-02 ご主人様「当たる予想システム作って下さい！」
1. 市場(単勝オッズ)の勝つ確率を土台にする(0.8÷オッズを合計1に直す)
2. 過去10年のレース傾向(SNSの集計、keiba_paper/*_research.md)を「3着内率÷平均」の倍率にして掛ける。
   オッズにもう一部入っているので、倍率は ALPHA 乗(0.5=半分だけ効かせる)に弱める
3. 調教の評価(複数の診断の平均)を小さく掛ける(検証できていないので弱め)
4. その強さで1着から順に選ぶ形(ハービル式)で、3連単3,360通りをすべて計算して1着・3着内・3連複・3連単の確率を出す。
   ただしオッズの勝率そのままだと人気馬を強く見すぎるので、強さを BETA 乗して平らにする。BETA は
   「似たレース検索」で似ていた過去30件の1番人気の3着内率(FAV_TOP3)に合うように自動で決める
5. 市場の見込み配当(ハービル式×控除後の払戻率)と比べ、期待値(確率×配当)を出す
    python -m src.tools.keiba_g1_predict keiba_paper/2026-12-06_champions_factors.csv [--odds col] [--draw 馬名=枠,...]
"""
import csv, sys, random, itertools, collections, argparse

ALPHA = 0.4
FAV_TOP3 = 0.73   # 似たレース検索(ダートのオープン・重賞、似た30件)で1番人気が3着内に来た割合
BASE = 30/156                       # 過去10年の3着内率の平均(30頭/156頭)
F_PREV = {'地方': 18/62, 'JRA': 11/64, '武蔵野': 1/25}        # hime.keiba 集計(JRAは武蔵野Sを除く)
F_POS = {'F': .321, 'M': .122, 'B': .118}                     # 近走の4角位置(5番手以内/6-10/11以下)
F_AGE = {3: .278, 7: .107}                                    # 3歳 27.8%(roman_keiba)、7歳以上 3/28(lu_keiba)
F_REP = .44                                                   # このレースで3着内の経験あり(18頭中8頭)
F_WAKU = {1: .246, 2: .246, 3: .246, 6: .136, 7: .136, 8: .136}  # 1-3枠 / 6-8枠(枠順確定後)
BLOOD = {10: 1.06, 9: 1.03, 8: 1.0, 7: .97, 6: .94}   # 血統の点数(水上学さん、10点満点)。検証前なので小さく
TRAIN = {'S': 1.15, 'A+': 1.10, 'A': 1.06, 'B': 1.0, 'C': .93, 'D': .87}

def factors(h, waku=None):
    out = {}
    out['前走'] = F_PREV[h['prev']]/BASE
    out['位置取り'] = F_POS[h['pos']]/BASE
    age = int(h['age'])
    if age <= 3: out['年齢'] = F_AGE[3]/BASE
    elif age >= 7: out['年齢'] = F_AGE[7]/BASE
    if h['repeater'] == '1': out['リピーター'] = F_REP/BASE
    if waku in F_WAKU: out['枠'] = F_WAKU[waku]/BASE
    tr = [TRAIN[h[k]] for k in ('train_shougai', 'train_kenshiro', 'train_akira', 'train_final', 'train_keibadays') if h.get(k)]
    m = 1.0
    for k, v in out.items(): m *= v ** ALPHA
    tm = (sum(tr)/len(tr)) if tr else 1.0
    if h.get('blood'): tm *= BLOOD.get(int(h['blood']), 1.0)
    # 道悪の補正(2026-12-05 ご主人様「天候見ながら的確に分析して」)。列 wet: 稍重〜不良のダート成績と脚質から 0.95〜1.05。
    # オッズにも一部入っているので小さく、調教・血統と同じ欄にまとめる
    if h.get('wet'): tm *= float(h['wet'])
    return m * tm, out, tm


def exact(w):
    n = len(w); tre = {}
    for o in itertools.permutations(range(n), 3):
        tre[o] = harville(w, o)
    win = collections.Counter(); top3 = collections.Counter(); tri = collections.Counter()
    for o, p in tre.items():
        win[o[0]] += p
        for i in o: top3[i] += p
        tri[frozenset(o)] += p
    return win, top3, tri, tre

def flatten(p, beta):
    w = [x**beta for x in p]; s = sum(w); return [x/s for x in w]

def find_beta(mkt):
    fav = max(range(len(mkt)), key=lambda i: mkt[i]); lo, hi = 0.3, 1.5
    for _ in range(30):
        b = (lo+hi)/2; w = flatten(mkt, b)
        t = sum(harville(w, o) for o in itertools.permutations(range(len(w)), 3) if fav in o)
        if t > FAV_TOP3: hi = b
        else: lo = b
    return b

def harville(p, o):
    a, b, c = o
    return p[a] * p[b]/(1-p[a]) * p[c]/(1-p[a]-p[b])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--odds', default='odds_1201')
    ap.add_argument('--draw', default=''); ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    H = [h for h in csv.DictReader(open(a.csv, encoding='utf-8')) if a.all or h['likely_out'] != '1']
    draw = dict(x.split('=') for x in a.draw.split(',') if x)
    names = [(h['umaban'] + h['horse']) if h.get('umaban') else h['horse'] for h in H]
    q = [0.8/float(h[a.odds]) for h in H]; s = sum(q); mkt = [x/s for x in q]
    mult = []; detail = []
    for h in H:
        m, f, tm = factors(h, int(draw[h['horse']]) if h['horse'] in draw else None); mult.append(m); detail.append((f, tm))
    beta = find_beta(mkt); base = flatten(mkt, beta)
    w = [p*m for p, m in zip(base, mult)]; s = sum(w); w = [x/s for x in w]
    win, top3, tri, tre = exact(w)
    bw, bt, _, _ = exact(base)
    print(f'# 執事式の予想  市場=単勝{a.odds}  平らにする BETA={beta:.2f}(1番人気の3着内を{FAV_TOP3:.0%}に合わせる) 倍率の効かせ方 ALPHA={ALPHA}\n')
    print('| 馬 | 単勝 | オッズだけの3着内 | 執事の勝率 | 執事の3着内 | 倍率 | 効いた材料 |'); print('|---|---|---|---|---|---|---|')
    for i in sorted(range(len(H)), key=lambda i: -top3.get(i, 0)):
        f, tm = detail[i]
        mat = ' '.join(f'{k}{v**ALPHA:.2f}' for k, v in f.items()) + (f' 調教・血統・道悪{tm:.2f}' if tm != 1 else '')
        print(f'| {names[i]} | {H[i][a.odds]} | {bt[i]*100:.1f}% | {win.get(i,0)*100:.1f}% | {top3.get(i,0)*100:.1f}% | ×{mult[i]:.2f} | {mat} |')
    print('\n## 3連複 上位(見込み配当は市場のハービル式×0.75)')
    rows = []
    for c in itertools.combinations(range(len(H)), 3):
        pm = sum(harville(mkt, o) for o in itertools.permutations(c)); po = .75/pm
        rows.append((tri.get(frozenset(c), 0), po, c))
    rows.sort(key=lambda r: -r[0])
    print('| 組 | 執事の確率 | 見込み配当 | 期待値 |'); print('|---|---|---|---|')
    for p, po, c in rows[:12]: print(f"| {'・'.join(names[i] for i in c)} | {p*100:.1f}% | {po*100:,.0f}円 | {p*po:.2f} |")
    print('\n## 3連単 上位')
    rows = [(tre.get(o, 0), .725/harville(mkt, o), o) for o in itertools.permutations(range(len(H)), 3)]
    rows.sort(key=lambda r: -r[0])
    print('| 組 | 執事の確率 | 見込み配当 | 期待値 |'); print('|---|---|---|---|')
    for p, po, o in rows[:12]: print(f"| {'→'.join(names[i] for i in o)} | {p*100:.2f}% | {po*100:,.0f}円 | {p*po:.2f} |")
    print('\n## 夢(1着は執事の勝率上位2頭、見込み配当100倍以上、確率の高い順)')
    top2 = sorted(range(len(H)), key=lambda i: -win[i])[:2]
    dream = sorted([r for r in rows if r[1] >= 100 and r[2][0] in top2], key=lambda r: -r[0])[:10]
    print('| 組 | 執事の確率 | 見込み配当 | 期待値 |'); print('|---|---|---|---|')
    for p, po, o in dream: print(f"| {'→'.join(names[i] for i in o)} | {p*100:.2f}% | {po*100:,.0f}円 | {p*po:.2f} |")
    print(f"\n夢10点の合計の確率 {sum(r[0] for r in dream)*100:.1f}%")

if __name__ == '__main__':
    main()
