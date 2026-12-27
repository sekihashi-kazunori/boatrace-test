"""12/27 15:12 ご主人様「そこまで絞らなくても良い！当初の予想の70%で良し！」→ 76点の7割=53点。オッズは最終案と同じ"""
import csv,re,sys
sys.path.insert(0,'keiba_paper')
from arima2026_yoru_1227c import rep
t={};f={};N={}
for r in csv.DictReader(open('keiba_paper/2026-12-27_arima_final.csv')):
    c=tuple(map(int,re.findall(r'\d+',r['umaban']))); N.update(zip(c,re.split('[→=]',r['combination'])))
    (t if r['type']=='3連単' else f)[c if r['type']=='3連単' else tuple(sorted(c))]=[int(r['amount']),float(r['odds'])]
P=lambda s:[tuple(map(int,x.split('-'))) for x in s.split()]
for c in P('2-10-8 2-8-10 2-16-10 2-10-16 2-15-10 2-10-9 2-13-9 2-10-12 2-13-12 1-13-10 8-2-10 8-10-2 1-16-2'): del t[c]
keep=set(P('1-2-15 1-2-16 1-2-14 1-2-7 1-2-12 1-2-9 2-10-11 2-10-13 1-10-13 2-10-15 2-13-15 2-13-14 2-8-10')); assert keep<=set(f)
f={k:v for k,v in f.items() if k in keep}
for c,a in zip(P('11-1-2 2-1-10 2-10-1 2-1-13 2-13-1 2-10-13 2-13-10 1-2-10 1-10-2'),(100,500,400,300,200,200,200,200,200)): t[c][0]+=a
rep('70%',t,f); assert len(t)+len(f)==53
s=lambda c:tuple(sorted(c)); pay=lambda c:t[c][0]*t[c][1]+(100*f[s(c)][1] if s(c) in f else 0)
for h in(2,1,10,11,8,13):
    G=sorted([c for c in t if c[0]==h],key=lambda c:(-t[c][0],t[c][1])); print('##',h,len(G),sum(t[c][0] for c in G))
    for c in G: print('|%s|%s円|%s円|'%('→'.join(str(x)+N[x] for x in c),format(t[c][0],','),format(int(pay(c)//10*10),',')))
for k in sorted(f,key=lambda k:f[k][1]): print(k,f[k][1])
with open('keiba_paper/2026-12-27_arima_70.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for dd,ty,j in((t,'3連単','→'),(f,'3連複','=')):
        for c,(a,o) in dd.items(): w.writerow(['執事',ty,j.join(map(str,c)),j.join(N[x] for x in c),a,o])
