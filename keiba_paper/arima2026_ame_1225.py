s=open('cmp.py').read();s=s[:s.index("W={'ク'")];exec(s)
import math,csv
W={'ク':1,'ダ':2,'コ':7,'タ':8,'マ':10,'レ':11,'ロ':13,'ピ':14}
wet={'タ':1.5,'ク':1.3,'ダ':1.1,'マ':1.0,'レ':.7,'ロ':.9,'バ':.7,'ピ':.6,'ゴ':.9}
A1=F('ダク','ダクマタ','ダクマタ');A2=F('ダク','ダクマタ','ロ');A3=F('タ','ダク','ダクマ')
def mk(a,r,h,rega):
    tt=merge((A1,a),(A2,r),(A3,h),lot);l=F('ダク','ダクマタ','レ') if rega else []
    if rega:tt=merge((A1,a),(A2,r),(A3,h),(l,rega),lot)
    keys={b.key(c) for c in A1+A2+A3+l}
    ff={k:math.ceil(15000/b.o3f(k)/100)*100 for k in keys}
    ff[b.key(lot[0][0])]=100;ff[b.key(lot[0][1])]=100
    return tt,ff
for p in [(600,300,400,0),(700,300,300,0),(500,200,400,100),(600,200,400,0),(600,300,300,0)]:
    tt,ff=mk(*p);print(p,'3単',sum(tt.values()),'3複',sum(ff.values()),sum(tt.values())+sum(ff.values()))
print('=====')
tt,ff=mk(700,300,500,0);ff[b.key('ダタク')]+=100
assert sum(tt.values())+sum(ff.values())==15000
V=pr(wet);ev('今@渋った時',t,f);ev('雨@渋った時',tt,ff)
V=pr(adj);ev('雨@良',tt,ff)
print('配分',sum(tt.values()),sum(ff.values()))
for c in A1+A2+A3:print('→'.join(str(W[x]) for x in c),tt[c],b.o3t(c),round(tt[c]*b.o3t(c)+ff[b.key(c)]*b.o3f(c)))
for k,a in ff.items():print('-'.join(str(x) for x in sorted(W[x] for x in k)),a,b.o3f(k),round(a*b.o3f(k)))
with open('/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_kouho_ame_1225.csv','w',newline='') as g:
    w=csv.writer(g);w.writerow('plan,type,umaban,combination,amount,mikomi_odds'.split(','))
    for ty,d in (('3連単',tt),('3連複',ff)):
        for c,a in d.items():
            z='→' if ty=='3連単' else '=';x=c if ty=='3連単' else sorted(c,key=W.get)
            w.writerow(['宝くじ' if 'コ' in c else '鉄板',ty,z.join(str(W[y]) for y in x),z.join(b.N[y] for y in x),a,(b.o3t if ty=='3連単' else b.o3f)(c)])
