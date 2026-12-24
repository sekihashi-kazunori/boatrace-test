s=open('plan2.py').read()
s=s[:s.index("assert ev('最終'")]
exec(s)
W={'ク':1,'ダ':2,'タ':8,'マ':10,'レ':11,'ロ':13}
import collections
q=[p for p in b.P if p['day'] in('12/24夜','12/25朝')];nw=[p for p in q if p['day']=='12/25朝']
for nm,g in (('全',q),('朝',nw)):
    h=collections.Counter(p.get('order','')[0] if p.get('order') else [y for y in p['bets'] if y[0]=='t'][0][2][0][0] for p in g)
    print(nm,len(g),'筆頭',h.most_common())
    print(' 1着',{x:sum(any(c[0]==x for y in p['bets'] if y[0]=='t' for c in y[2]) for p in g) for x in b.K});print(' 入',{x:sum(any(x in c for y in p['bets'] for c in y[2]) for p in g) for x in b.K})
print('----');ev('今',t,f)
lh=F('レ','ダクマ','ダクマ');mh=F('マ','ダクレ','ダクレ')
ev('A レガ1着400',merge((base,500),(lh,400),(rob,300),(yume,100),lot),f)
ev('B レガ1着200',merge((base,600),(lh,200),(rob,300),(yume,100),lot),f)
ev('C レ・マ1着',merge((base,500),(lh,200),(mh,200),(rob,300),(yume,100),lot),f)
tt=merge((base,500),(lh,400),(rob,300),(yume,100),lot)
for c in lh:print(c,b.o3t(c),round(400*b.o3t(c)+f[b.key(c)]*b.o3f(c)))
for w,ad in (('レガ雨で下げ',{**adj,'レ':.8}),('内が苦しい',{**adj,'レ':1.5,'ク':1.0,'ダ':1.0})):
    V=pr(ad);print(w);ev(' 今',t,f);ev(' A',tt,f)
for k in ('ダクレ','ダクマ','ダロク','ダマレ','マクレ','ダロマ','ダロレ'):
    k=b.key(k);print(k,sum(any(k==b.key(c) for y in p['bets'] for c in y[2]) for p in q),end=' ')

import csv
W={'ク':1,'ダ':2,'コ':7,'タ':8,'マ':10,'レ':11,'ロ':13,'ピ':14}
R=[('宝くじ' if c in lot[0] else '夢' if 'タ' in c else '鉄板','3連単',c,a,b.o3t(c)) for c,a in tt.items()]+[('宝くじ' if 'コ' in c else '鉄板','3連複',''.join(sorted(c,key=W.get)),a,b.o3f(c)) for c,a in f.items()]
assert sum(r[3] for r in R)==15000
with open('/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_kouho_rega1_1225.csv','w',newline='') as g:
    w=csv.writer(g);w.writerow('plan,type,umaban,combination,amount,mikomi_odds'.split(','))
    for r in R:
        z='→' if r[1]=='3連単' else '=';w.writerow([r[0],r[1],z.join(str(W[x]) for x in r[2]),z.join(b.N[x] for x in r[2]),r[3],r[4]])
