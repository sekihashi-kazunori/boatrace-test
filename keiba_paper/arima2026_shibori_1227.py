"""12/27 15:09 ご主人様「買い目もう少し絞らないか？」→ 最終案(76点)から薄い穴を切って本線を厚く。オッズは最終案と同じ(3連単12:36・3連複14:26)"""
import csv,re,sys
sys.path.insert(0,'keiba_paper')
from arima2026_yoru_1227c import rep
t0={};f0={};N={}
for r in csv.DictReader(open('keiba_paper/2026-12-27_arima_final.csv')):
    c=tuple(map(int,re.findall(r'\d+',r['umaban']))); N.update(zip(c,re.split('[→=]',r['combination'])))
    (t0 if r['type']=='3連単' else f0)[c if r['type']=='3連単' else tuple(sorted(c))]=[int(r['amount']),float(r['odds'])]
T="2-1-10 1800 2-10-1 1600 2-1-13 1300 2-13-1 800 2-10-13 600 2-13-10 600 2-1-11 600 2-11-1 400 2-1-15 300 2-1-16 300 2-16-1 300 1-2-10 900 1-10-2 900 1-2-13 600 1-13-2 400 1-2-11 500 1-11-2 400 10-1-2 500 10-2-1 500 11-1-2 300 11-2-1 200 8-1-2 300 8-2-1 200 2-13-14 100".split()
t={tuple(map(int,c.split('-'))):[int(a),t0[tuple(map(int,c.split('-')))][1]] for c,a in zip(T[::2],T[1::2])}
f={k:[100,f0[k][1]] for k in[(1,2,13),(1,2,15),(1,2,16),(2,10,13),(2,10,11),(2,13,14)]}
d=15000-sum(a for a,_ in t.values())-100*len(f); print('残り',d); t[(2,1,10)][0]+=d
rep('前',t0,f0); rep('絞り',t,f)
s=lambda c:tuple(sorted(c)); pay=lambda c:t[c][0]*t[c][1]+(100*f[s(c)][1] if s(c) in f else 0)
for c in t: print(c,t[c],round(pay(c)))
with open('keiba_paper/2026-12-27_arima_shibori.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for dd,ty,j in((t,'3連単','→'),(f,'3連複','=')):
        for c,(a,o) in dd.items(): w.writerow(['執事',ty,j.join(map(str,c)),j.join(N[x] for x in c),a,o])
