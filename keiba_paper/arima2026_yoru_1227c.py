"""12/27 02:48 ご主人様「3連複はガミ防止だから100円で良くない！」→ 3連複は全点100円。浮いた分で、人気の組の3連単の着順の抜けを埋め、残りは本線を厚く。
前の案(_1227b)のCSVを土台に差分を足す。オッズは3連単 12/26 21:18・3連複 12/27 02:45"""
import csv,re,itertools,statistics as st
X="100211:151.5 101102:146.2 100111:173.2 101101:195.5 130102:137.1 130201:160.1 021113:151.3 021311:178.8 130211:214.0 131102:213.3 010215:162.9"
E={tuple(int(a[i:i+2]) for i in(0,2,4)):float(a[7:]) for a in X.split()}
N={1:'クロワデュノール',2:'ダノンデサイル',10:'マスカレードボール',11:'レガレイラ',13:'ロブチェン',15:'バステール'}
C="13-1-2 100 13-2-1 100 10-2-11 100 10-11-2 100 2-10-11 100 2-11-10 100 2-1-10 400 2-10-1 300 2-1-13 300 2-13-1 200 1-2-10 200 1-10-2 200 1-2-13 100 10-1-2 100 10-2-1 100 1-2-15 100 "
D={'ryo':C+"10-1-11 100 10-11-1 100 2-11-13 100 2-13-11 100 13-2-11 100 13-11-2 100 1-13-2 100 2-10-13 200 2-13-10 200 2-1-11 100 1-2-11 100 2-11-1 100 11-1-2 100 1-11-2 100",
'yayaomo':C+"2-10-11 100 2-11-10 100 2-1-11 300 2-11-1 200 1-2-11 300 1-11-2 300 2-10-13 100 2-13-10 100 2-1-8 100 1-2-8 100 2-8-1 100 1-8-2 100 8-1-2 100"}
E.update({(2,1,11):55.2,(2,11,1):77.3,(1,2,11):56.7,(1,11,2):65.9,(2,10,11):114.4,(2,11,10):111.4})
def rd(n,v):
    t={};f={}
    for r in csv.DictReader(open(f'keiba_paper/2026-12-27_arima_yoru_{n}_{v}.csv')):
        c=tuple(map(int,re.findall(r'\d+',r['umaban']))); d,k=(t,c) if r['type']=='3連単' else (f,tuple(sorted(c)))
        d[k]=[d.get(k,[0])[0]+int(r['amount']),float(r['odds'])]
    return t,f
def rep(nm,t,f):
    A=sum(a for a,_ in t.values());B=sum(a for a,_ in f.values()); assert A+B==15000,(A,B)
    pay=lambda c:t.get(c,(0,0))[0]*t.get(c,(0,0))[1]+f.get(tuple(sorted(c)),(0,0))[0]*f.get(tuple(sorted(c)),(0,0))[1]
    pt={c:.725/o for c,(a,o) in t.items()}
    ok=sum(p for c,p in pt.items() if pay(c)>=15000); only_ok=only_g=0
    for k,(a,o) in f.items():
        r=max(0,.75/o-sum(p for c,p in pt.items() if tuple(sorted(c))==k))
        if a*o>=15000: only_ok+=r
        else: only_g+=r
    print(nm,len(t)+len(f),'点 3連単',len(t),A,'3連複',len(f),B,'| 3連単的中%.1f 元が取れる%.1f 3連複だけで割れる%.1f'%(100*sum(pt.values()),100*(ok+only_ok),100*only_g),'3連単で割れる',[c for c in t if pay(c)<15000],'3連単の戻り中央値',round(st.median(pay(c) for c in t for _ in range(round(pt[c]*10000)))))
    print('   本線',{c:(t[c][0],round(pay(c))) for c in [(2,1,10),(2,10,1),(2,1,13),(2,13,1),(1,2,10),(1,10,2)]},'3連複で元が取れる',[k for k,(a,o) in f.items() if a*o>=15000])
if __name__=='__main__':
    for n in D:
        t,f=rd(n,'1227b'); rep(n+' 前',t,f)
        q=D[n].split()
        for c,a in zip(q[::2],q[1::2]):
            c=tuple(map(int,c.split('-'))); t.setdefault(c,[0,E.get(c)])[0]+=int(a)
        for k in f: f[k][0]=100
        d=15000-sum(a for a,_ in t.values())-100*len(f); print('残り',d); t[(2,1,10)][0]+=d
        rep(n+' 後',t,f)
        nm={}
        for r in csv.DictReader(open(f'keiba_paper/2026-12-27_arima_yoru_{n}_1227b.csv')): nm.update(zip(map(int,re.findall(r'\d+',r['umaban'])),re.split('[→=]',r['combination'])))
        with open(f'keiba_paper/2026-12-27_arima_yoru_{n}_1227c.csv','w',newline='') as h:
            w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
            for d_,ty,s in((t,'3連単','→'),(f,'3連複','=')):
                for c,(a,o) in d_.items(): w.writerow(['執事',ty,s.join(map(str,c)),s.join(nm[x] for x in c),a,o])
