import io,contextlib,itertools
exec(open('k.py').read())
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):from are import rank
import csv
W=dict(ク=1,ダ=2,エ=3,テ=4,フ=5,ヴ=6,コ=7,タ=8,ス=9,マ=10,レ=11,ヘ=12,ロ=13,ピ=14,バ=15,ゴ=16);U={v:rank[k] for k,v in W.items()}
P=list(csv.DictReader(open('/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_are_1225.csv')))
T={tuple(U[int(x)] for x in r['umaban'].split('→')) for r in P if r['type']=='3連単'}
S={frozenset(U[int(x)] for x in r['umaban'].split('=')) for r in P if r['type']=='3連複'}
for c in['rank','popularity','win_odds','distance','n_horses']:d[c]=pd.to_numeric(d[c],errors='coerce')
d=d[(d.surface=='芝')&d.win_odds.gt(0)]
def model(o):
    p=o**-1.1;p/=p.sum();q=p**.9;r=p**.8;Q=q.sum();R=r.sum();n=len(o);t=np.zeros(n);H=0
    for i in range(n):
        for j in range(n):
            if j==i:continue
            a=p[i]*q[j]/(Q-q[i])
            k=np.arange(n);m=(k!=i)&(k!=j);v=a*r/(R-r[i]-r[j])*m
            t[i]+=v.sum();t[j]+=v.sum();t+=v
            H+=v[[x for x in range(n) if x not in(i,j) and((i+1,j+1,x+1) in T or frozenset((i+1,j+1,x+1)) in S)]].sum()
    return t,H
rows=[]
for rid,g in d[d.n_horses>=14].groupby('race_id'):
    g=g.sort_values('win_odds')
    if len(g)<14 or (g['rank']==1).sum()!=1 or not {2,3}<=set(g['rank']):continue
    f=g.win_odds.iloc[0]
    if f<3.3:continue
    o=g.win_odds.to_numpy();t,H=model(o);rk=g['rank'].to_numpy()
    w=[int(np.where(rk==x)[0][0])+1 for x in(1,2,3)]
    hit=tuple(w) in T or frozenset(w) in S
    rows.append((rid,g.place.iloc[0],g.distance.iloc[0],f,t[0],rk[0]<=3,rk[0]==1,H,hit,tuple(w) in T,1 not in w and hit,max(w)>=6,w[0]<=5,g.going.iloc[0],*[t[i] for i in(1,2,3,5,6)],*[rk[i]<=3 for i in(1,2,3,5,6)]))
r=pd.DataFrame(rows);r.columns=['id','pl','dist','f','m1','a1','win','mH','H','HT','HN','are','w5','go']+[f'm{i}' for i in(2,3,4,6,7)]+[f'a{i}' for i in(2,3,4,6,7)]
def s(x,n):print(n,len(x),'1人気3着内 計算%.1f 実際%.1f 勝%.1f |買い目の形 計算%.1f 実際%.1f 3単%.1f 1人気抜き%.1f |6人気以下%.1f 勝ち5人気内%.1f'%tuple(100*v for v in(x.m1.mean(),x.a1.mean(),x.win.mean(),x.mH.mean(),x.H.mean(),x.HT.mean(),x.HN.mean(),x.are.mean(),x.w5.mean())))
s(r,'全部3.3倍以上');s(r[r.f>=4],'4倍以上');s(r[r.dist>=1800],'1800以上');s(r[(r.pl=='06')],'中山');s(r[(r.pl=='06')&(r.dist>=1800)],'中山1800以上');s(r[(r.pl=='06')&(r.go!='良')],'中山道悪')
r['h']=r.id.str[:4];[s(x,k) for k,x in r.groupby('h')]
for i in(2,3,4,6,7):print(i,'人気 計算%.1f 実際%.1f'%(100*r[f'm{i}'].mean(),100*r[f'a{i}'].mean()))
