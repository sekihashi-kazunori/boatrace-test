"""12/27 15:13 ご主人様「買いやすく1-2-11-500の様な形で！出来ればフォーメーションが理想！」→ 53点の案をフォーメーション化(点は同じ、金額を少し調整)"""
import csv,re,sys,itertools
sys.path.insert(0,'keiba_paper')
from arima2026_yoru_1227c import rep
O={};G={};N={}
for r in csv.DictReader(open('keiba_paper/2026-12-27_arima_70.csv')):
    c=tuple(map(int,re.findall(r'\d+',r['umaban']))); N.update(zip(c,re.split('[→=]',r['combination'])))
    (O if r['type']=='3連単' else G)[c if r['type']=='3連単' else tuple(sorted(c))]=float(r['odds'])
F="""2/1,10,13/1,10,13/600
2/1/10,13/500
2/1/8,11/300
2/8,11,16/1/200
2/1/15,16/200
2/1/9,12/100
2/13,14/13,14/100
2/10/15/200
2/15/1/100
2/10/1/500
2/1/10/300
1/2,10/2,10/700
1/2/8,11,13/300
1/8,11,13/2/300
1/2/15,16/200
1/10/13/200
10/1,2/1,2/300
11/1,2/1,2/300
11/2,10/2,10/100
8/1,2/1,2/300
13/1,2/1,2/100""".split()
t={};L=lambda s:list(map(int,s.split(',')))
for x in F:
    a,b,c,m=x.split('/'); P=[p for p in itertools.product(L(a),L(b),L(c)) if len(set(p))==3]
    print(x,len(P),'点',len(P)*int(m))
    for p in P: t.setdefault(p,[0,O[p]])[0]+=int(m)
assert set(t)==set(O)
f={tuple(sorted(k)):None for k in [(1,2,x) for x in(7,9,12,14,15,16)]+[(2,10,x) for x in(8,11,13,15)]+[(2,13,14),(2,13,15),(1,10,13)]}; assert set(f)==set(G)
f={k:[100,G[k]] for k in f}
rep('フォーメ',t,f)
s=lambda c:tuple(sorted(c)); pay=lambda c:t[c][0]*t[c][1]+(100*f[s(c)][1] if s(c) in f else 0)
for c in t: print(c,t[c][0],int(pay(c)//10*10))
with open('keiba_paper/2026-12-27_arima_form.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for dd,ty,j in((t,'3連単','→'),(f,'3連複','=')):
        for c,(a,o) in dd.items(): w.writerow(['執事',ty,j.join(map(str,c)),j.join(N[x] for x in c),a,o])
