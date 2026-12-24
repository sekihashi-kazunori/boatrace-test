import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'keiba_arima_2026_waku.py')).read().split("a=fixT(8200")[0]
exec(src)
oddsP=mk({k:1/v for k,v in O.items()},.85,.75)
import math
def plan(TT,G,p3):
    f=[['f',c,max(100,math.ceil(G/o3f(c)/100)*100)] for c in p3]
    rem=TT-sum(x[2] for x in f)
    t=[['t',c,100] for c in t3]; rem-=100*len(t)
    # 残りを確率の高い順に100円ずつ(確率に比例)
    tot=sum(pt(x[1]) for x in t)
    shares=sorted(t,key=lambda x:-pt(x[1]))
    alloc={tuple(x[1]):pt(x[1])/tot*rem for x in t}
    for x in t: x[2]+=int(alloc[tuple(x[1])]//100)*100
    left=TT-sum(x[2] for x in t+f); i=0
    while left>0: shares[i%len(shares)][2]+=100; left-=100; i+=1
    return t+f
for name,p3 in [('narrow',Uq(H,[2,11,1,10],[2,11,1,10,13,15])),('wide',Uq(H,[2,11,1,10],[2,11,1,10,13,15,16,12,7,14]))]:
  for G in (8200,10000):
    b=plan(8200,G,p3); print(name,G,'3連単',sum(x[2] for x in b if x[0]=='t'),'3連複',sum(x[2] for x in b if x[0]=='f'),len([x for x in b if x[0]=='f']))
    ev(' W',b); me0=me
print('=====')
p3=Uq(H,[2,11,1,10],[2,11,1,10,13,15]); b=plan(8200,10000,p3)
S={1:'クロワ',2:'ダノン',10:'マスカ',11:'レガ',13:'ロブ',15:'バス',8:'タバル'}
for x in sorted(b,key=lambda x:(x[0],-(pt(x[1]) if x[0]=='t' else pf(x[1])))):
    c=x[1]; o=o3t(c) if x[0]=='t' else o3f(c); p=pt(c) if x[0]=='t' else pf(c); po=oddsP(*c) if x[0]=='t' else sum(oddsP(*y) for y in itertools.permutations(c))
    print(x[0],('→' if x[0]=='t' else '・').join(S[i] for i in (c if x[0]=='t' else sorted(c))),x[2],round(o,1),round(o*x[2]),f"{p*100:.2f}/{po*100:.2f}")
Y=[['t',c,100] for c in itertools.permutations([8,2,1,11],3) if 8 in c]
ev('鉄板',b); ev('3連単',[x for x in b if x[0]=='t']); ev('全部',b+Y)
me=oddsP; ev('鉄板(人気)',b); ev('3連単(人気)',[x for x in b if x[0]=='t']); ev('全部(人気)',b+Y)
import csv
with open('/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_teppan.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['plan','bet_type','combination','amount','horses','odds_suitei'])
    for x in b: w.writerow(['鉄板','3連単' if x[0]=='t' else '3連複',('→' if x[0]=='t' else '-').join(str(i) for i in (x[1] if x[0]=='t' else sorted(x[1]))),x[2],('→' if x[0]=='t' else '=').join(U[i] for i in (x[1] if x[0]=='t' else sorted(x[1]))),round(o3t(x[1]) if x[0]=='t' else o3f(x[1]),1)])
