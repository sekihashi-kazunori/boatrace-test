# 2026-12-24 有馬記念 枠順確定後の買い目の案(鉄板・夢)を作る。
# 当たる確率 = 執事の見立て(W: 予想家の支持・過去データ・確定枠。オッズは使わない)
# 払戻 = 予想単勝オッズ(12/24夜 netkeiba、21:11の案と同じ値。読めない馬は12/23の値)からの推定(arima2026_yosouka_build.py と同じ式)。実オッズではない
import itertools,statistics
U={1:'クロワデュノール',2:'ダノンデサイル',3:'エコロディノス',4:'アドマイヤテラ',5:'ファミリータイム',6:'ヴェルテンベルク',7:'コスモキュランダ',8:'メイショウタバル',9:'スティンガーグラス',10:'マスカレードボール',11:'レガレイラ',12:'ヘデントール',13:'ロブチェン',14:'ジュウリョクピエロ',15:'バステール',16:'ゴリアット'}
# 予想単勝オッズ(12/23 各紙・SNSの予想オッズ平均、arima2026_yosouka_build.py と同じ)= 払戻の推定にだけ使う
O={2:4.8,13:5.0,10:6.7,1:7.2,16:8.5,15:8.6,11:10.0,12:11.6,8:13.5,14:18,4:23.3,9:55.7,5:56.2,7:57.1,3:71.6,6:105.5}
# 執事の見立て(勝つ確率%): 予想家の支持+過去データ+確定枠。オッズは使わない
W={2:19,1:15,11:13,10:10,13:8,8:6,15:5,16:4,12:4,14:3,4:3,7:3,3:2,5:2,9:1.5,6:1.5}
def mk(P,g,h):
    z=sum(P.values());p={k:v/z for k,v in P.items()}
    q={k:v**g for k,v in p.items()};r={k:v**h for k,v in p.items()};Q=sum(q.values());S=sum(r.values())
    return lambda i,j,k:p[i]*q[j]/(Q-q[i])*r[k]/(S-r[i]-r[j])
Pod={k:v**-1.1 for k,v in O.items()};t1=mk(Pod,.9,.8)
Pod2={k:v**-1 for k,v in O.items()};t2=mk(Pod2,.85,.75)
me=mk(W,.85,.75)
o3t=lambda c:.725/t1(*c)
o3f=lambda c:.75/sum(t2(*x) for x in itertools.permutations(c))
pt=lambda c:me(*c)
pf=lambda c:sum(me(*x) for x in itertools.permutations(c))
def F(a,b,c):return [x for x in itertools.product(a,b,c) if len(set(x))==3]
def Uq(a,b,c):return list(dict.fromkeys(tuple(sorted(x)) for x in F(a,b,c)))
import math
import math
def build(T3,P3,base_t=100,base_f=100):
    bets=[['t',c,base_t] for c in T3]+[['f',c,base_f] for c in P3]
    for _ in range(50):
        tot=sum(b[2] for b in bets); ch=False
        for b in bets:
            o=o3t(b[1]) if b[0]=='t' else o3f(b[1])
            need=math.ceil(tot/o/100)*100
            if need>b[2]: b[2]=need; ch=True
        if not ch: break
    return bets
import math
def build(T3,P3,base_t=100,base_f=100):
    bets=[['t',c,base_t] for c in T3]+[['f',c,base_f] for c in P3]
    for _ in range(50):
        tot=sum(b[2] for b in bets); ch=False
        for b in bets:
            o=o3t(b[1]) if b[0]=='t' else o3f(b[1])
            need=math.ceil(tot/o/100)*100
            if need>b[2]: b[2]=need; ch=True
        if not ch: break
    return bets
def ev(name,bets):
    tot=sum(x[2] for x in bets); T={tuple(x[1]):x[2] for x in bets if x[0]=='t'}; Fm={tuple(sorted(x[1])):x[2] for x in bets if x[0]=='f'}
    ph=0;E=0;outs=[];gami=0
    for c in itertools.permutations(range(1,17),3):
        pay=T.get(c,0)*o3t(c)+Fm.get(tuple(sorted(c)),0)*o3f(c)/6*6/1  # 3連複 counted once per ordering, prob per ordering
        if pay>0:
            p=me(*c); ph+=p; E+=p*pay; outs.append((pay,p))
            if pay<tot: gami+=p
    outs.sort(); acc=0; med=None
    for pay,p in outs:
        acc+=p
        if acc>=ph/2: med=pay;break
    print(f"{name}: {tot}円 {len(bets)}点 的中{ph*100:.1f}% 払戻中央(推定){med:,.0f} 最小{outs[0][0]:,.0f} 最大{outs[-1][0]:,.0f} ガミ確率{gami*100:.1f}% 推定回収{E/tot*100:.0f}%")
    return ph
import csv
H=[2,11,1]
t3=F(H,H,[2,11,1,10,13,15]); p3=Uq(H,[2,11,1,10],[2,11,1,10,13,15,16,12,7,14])
def fixT(T,prio):
    bets=[['t',c,100] for c in t3]+[['f',c,100] for c in p3]
    for b in bets:
        o=o3t(b[1]) if b[0]=='t' else o3f(b[1]); b[2]=max(b[2],math.ceil(T/o/100)*100)
    rem=T-sum(b[2] for b in bets); print('base',sum(b[2] for b in bets),'rem',rem)
    i=0
    while rem>0:
        k=prio[i%len(prio)]
        for b in bets:
            if b[0]==k[0] and tuple(b[1] if k[0]=='t' else sorted(b[1]))==k[1]: b[2]+=100; rem-=100; break
        i+=1
    return bets
prio=[('f',(1,2,11)),('t',(2,11,1)),('t',(2,1,11)),('t',(11,2,1)),('f',(1,2,11)),('t',(11,1,2)),('t',(1,2,11)),('t',(1,11,2)),('f',(1,2,10)),('f',(2,10,11)),('t',(2,11,10)),('t',(2,1,10)),('t',(11,2,10)),('f',(1,2,13)),('f',(2,11,13))]

def lab(x):
    s='→' if x[0]=='t' else '-'
    return s.join(str(i) for i in (x[1] if x[0]=='t' else sorted(x[1])))
def nm(x):
    s='→' if x[0]=='t' else '='
    return s.join(U[i] for i in (x[1] if x[0]=='t' else sorted(x[1])))
a=fixT(8200,prio); b=fixT(12800,prio)
ev('鉄板1万',a); ev('鉄板1.5万',b)
ev('鉄板1万 3連単だけ',[x for x in a if x[0]=='t']); ev('3連複だけ',[x for x in a if x[0]=='f'])
Y=[x for x in itertools.permutations([8,2,1,11],3) if 8 in x]; yume=[['t',c,100] for c in Y]
kuji=[['t',(8,1,7),100],['f',(1,7,8),100],['t',(2,14,7),100],['f',(2,7,14),100]]
ev('1万 全部',a+yume); ev('1.5万 全部',b+yume+kuji)
th={(x[0],tuple(x[1])):x[2] for x in b}
with open('teppan.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['plan','bet_type','combination','amount','amount_15000ban','horses','odds_suitei'])
    for x in a: w.writerow(['鉄板','3連単' if x[0]=='t' else '3連複',lab(x),x[2],th[(x[0],tuple(x[1]))],nm(x),round(o3t(x[1]) if x[0]=='t' else o3f(x[1]),1)])
with open('yume.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['plan','bet_type','combination','amount','horses','odds_suitei'])
    for x in yume: w.writerow(['夢','3連単',lab(x),x[2],nm(x),round(o3t(x[1]))])
    for x in kuji: w.writerow(['宝くじ(1.5万円版だけ)','3連単' if x[0]=='t' else '3連複',lab(x),x[2],nm(x),round(o3t(x[1]) if x[0]=='t' else o3f(x[1]))])
print('1万 >100:',[(lab(x),x[2]) for x in a if x[2]>100])
print('1.5万 >100:',[(lab(x),x[2]) for x in b if x[2]>100])
for x in yume: print(lab(x),round(o3t(x[1])),end='; ')
