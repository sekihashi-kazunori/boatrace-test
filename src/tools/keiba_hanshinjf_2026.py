import itertools, collections
# 馬番, 馬名, 予想オッズ(12/11 トップクラス), 前走クラス
H=[(1,'ジーティーマイカ',2.3,'G3'),(2,'ラプチュラス',68.5,'1勝'),(3,'ローズサルーテ',38.8,'G3'),(4,'タンタフェリチア',47.6,'1勝'),
(5,'シルバーウィル',17.0,'1勝'),(6,'レイクイーン',32.3,'1勝'),(7,'ルークウォーム',16.7,'OP'),(8,'イモージェン',30.3,'G3'),
(9,'プルヴィナル',4.2,'G3'),(10,'タプティ',133.8,'1勝'),(11,'サルーミアモール',66.6,'1勝'),(12,'リサナウト',23.7,'1勝'),
(13,'フェリチタ',25.2,'G3'),(14,'コスモハナミズキ',59.2,'G3'),(15,'ラムラベイ',32.9,'1勝'),(16,'ビップヴィーナス',22.8,'1勝'),
(17,'シティオブドリーム',11.2,'G3'),(18,'ワンダフルワールド',23.9,'1勝')]
waku=lambda u:(u+1)//2 if u<=12 else (7 if u<=15 else 8)
B=30/180; K=10; A=0.25
def sh(w,n): return ((w+B*K)/(n+K)/B)**A
PREV={'G3':sh(16,74),'OP':sh(3,15),'1勝':sh(6,53)}
WK={1:sh(1,18),5:sh(7,18),8:sh(2,26)}
def harv(p,o):
    a,b,c=o; return p[a]*p[b]/(1-p[a])*p[c]/(1-p[a]-p[b])
def run(mult,beta):
    q=[0.8/h[2] for h in H]; s=sum(q); m=[x/s*mu for x,mu in zip(q,mult)]; m=[x**beta for x in m]; s=sum(m); return [x/s for x in m]
def fav3(p): return sum(harv(p,o) for o in itertools.permutations(range(18),3) if 0 in o)
mult=[PREV[h[3]]*WK.get(waku(h[0]),1) for h in H]
def beta_for(target,mult):
    lo,hi=.3,1.5
    for _ in range(25):
        b=(lo+hi)/2; p=run(mult,b)
        if fav3(p)>target: hi=b
        else: lo=b
    return b
mkt=run([1]*18,1.0)
print('オッズそのままの1番人気3着内', round(fav3(mkt),3))
b=beta_for(0.60,mult); p=run(mult,b); print('BETA',round(b,2))
tre={o:harv(p,o) for o in itertools.permutations(range(18),3)}
tm={o:harv(mkt,o) for o in tre}
win=collections.Counter(); t3=collections.Counter()
for o,x in tre.items():
    win[o[0]]+=x
    for i in o: t3[i]+=x
print('馬|予想odds|倍率|執事勝率|執事3着内')
for i in sorted(range(18),key=lambda i:-win[i]):
    print(f"{H[i][0]}{H[i][1]}|{H[i][2]}|{mult[i]:.2f}|{win[i]*100:.1f}%|{t3[i]*100:.1f}%")
idx={h[0]:i for i,h in enumerate(H)}
def form(a,bb,c):
    out=[o for o in itertools.product(a,bb,c) if len(set(o))==3]; return out
def ev(lst):
    P=sum(tre[tuple(idx[u] for u in o)] for o in lst); return len(lst),P
F1=form([9,1],[9,1,17],[9,1,17,7,13,5,15,3,12,6,8,16])
F2=form([9,1,17],[9,1,17],[7,13,5,15,3,12,6,8,16,18])
print('3連単A 1着9,1 2着9,1,17 3着広く',ev(F1))
print('3連単B 1-3,9,17 BOX 3着広く(3頭目以外)',ev(F2))
# 3連複 2頭軸 1-9 流し
tri=collections.Counter()
for o,x in tre.items(): tri[frozenset(o)]+=x
trim=collections.Counter()
for o,x in tm.items(): trim[frozenset(o)]+=x
print('3連複 上位')
for s,x in tri.most_common(15):
    pay=0.75/trim[s]*100
    print('-'.join(str(H[i][0]) for i in sorted(s,key=lambda i:H[i][0])),f"{x*100:.1f}% 見込み{pay:,.0f}円 期待値{x*pay/100:.2f}")
import json; json.dump({'F1':F1},open('/tmp/claude-0/-home-claude-boatrace-test/1efbdcee-78f0-5891-a45f-7f5db3f052a2/scratchpad/f.json','w'))
R=[17,7,5,13,12,8,3,6,15,16,18]
P=sum(tri[frozenset({idx[1],idx[9],idx[u]})] for u in R)
both=sum(x for s,x in tri.items() if idx[1] in s and idx[9] in s)
print('3連複1-9流し11点',round(P,3),'1と9が両方3着内',round(both,3))
F3=form([1,9],[1,9,17],[1,9,17,7,5,13,12,8,3,6,15,16])
print(len(F3), ev(F3))
w=sum(tre[o] for o in tre if {o[0],o[1]}=={idx[1],idx[9]}); print('馬連1-9',round(w,3), '見込み', round(0.775/sum(tm[o] for o in tm if {o[0],o[1]}=={idx[1],idx[9]})*100))
with open('keiba_paper/2026-12-13_hanshinjf.csv','w') as f:
    f.write('plan,type,combination,amount\n')
    for o in F3: f.write(f"shitsuji_form,3連単,{o[0]}-{o[1]}-{o[2]},100\n")
    for u in R:
        a=sorted([1,9,u]); f.write(f"shitsuji_fuku,3連複,{a[0]}={a[1]}={a[2]},100\n")
