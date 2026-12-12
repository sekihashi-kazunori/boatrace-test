"""2026-12-13 阪神JF 本番 10,000円(12/12 ご主人様「買うよ！10,000円」)
確率は keiba_hanshinjf_2026_v2.py の執事の見立て。オッズは netkeiba 12/12 12:23 の本物(3連複・3連単)。回収の数字は推定。"""
import itertools, collections, importlib.util, io, contextlib
spec=importlib.util.spec_from_file_location('v2','src/tools/keiba_hanshinjf_2026_v2.py'); v2=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(v2)
T,ix=v2.T,v2.ix
F={(1,2,9):171.6,(1,3,9):19.1,(1,4,9):158.8,(1,5,9):18.4,(1,6,9):76.0,(1,7,9):11.3,(1,8,9):87.3,(1,9,10):433.7,(1,9,11):313.1,(1,9,12):19.9,(1,9,13):20.8,(1,9,14):134.5,(1,9,15):55.9,(1,9,16):65.0,(1,9,17):18.0,(1,9,18):111.1,
(2,9,17):692.3,(3,9,17):68.0,(4,9,17):872.2,(5,9,17):68.3,(6,9,17):277.5,(7,9,17):54.5,(8,9,17):464.6,(9,10,17):1732.6,(9,11,17):1395.1,(9,12,17):70.1,(9,13,17):82.7,(9,14,17):454.3,(9,15,17):243.1,(9,16,17):188.3,(9,17,18):366.6}
S={(9,1,17):53.0,(9,1,13):65.3,(9,17,1):105.0,(9,13,1):117.3,(9,1,3):56.5,(9,1,12):63.9,(9,1,5):55.5,(9,1,7):40.7,
(9,13,3):257.3,(9,13,5):294.7,(9,13,7):284.3,(9,13,12):386.5,(9,13,17):288.2,(9,17,3):236.4,(9,17,5):248.1,(9,17,7):221.0,(9,17,12):281.0,(9,17,13):286.0}
fuku={}
for u in (3,5,12,13,17): fuku[tuple(sorted((1,9,u)))]=1000
for u in (6,15,16,18,2): fuku[tuple(sorted((1,9,u)))]=200
for u in (3,5,7,12,13): fuku[tuple(sorted((9,17,u)))]=fuku.get(tuple(sorted((9,17,u))),0)+300
for u in (6,15,16): fuku[tuple(sorted((9,17,u)))]=100
tan={o:100 for o in S}
for o in [(9,1,17),(9,17,1),(9,1,13),(9,13,1)]: tan[o]+=100
cost=sum(fuku.values())+sum(tan.values())
pay=collections.defaultdict(float)
for o,p in T.items():
    h=tuple(v2.H[i][0] for i in o)
    r=fuku.get(tuple(sorted(h)),0)*F.get(tuple(sorted(h)),0)+tan.get(h,0)*S.get(h,0)
    pay[h]=r
P=lambda f:sum(p for o,p in T.items() if f(pay[tuple(v2.H[i][0] for i in o)]))
ev=sum(p*pay[tuple(v2.H[i][0] for i in o)] for o,p in T.items())
print('投資',cost,'当たる確率',round(P(lambda r:r>0)*100,1),'%  黒字の確率',round(P(lambda r:r>cost)*100,1),'%  推定回収率',round(ev/cost*100,1),'%')
rets=sorted(r for r in pay.values() if r>0)
print('当たった時の払戻 最小',int(min(rets)),'中央',int(rets[len(rets)//2]),'最大',int(max(rets)))
for k in [(1,9,17),(1,3,9),(1,9,12),(1,9,13),(1,5,9),(7,9,17),(3,9,17),(9,12,17),(1,6,9),(1,9,15)]:
    print(k,'例の払戻(3連単外れ時)',int(fuku.get(k,0)*F[k]))
print('9→1→17',int(pay[(9,1,17)]),' 9→17→1',int(pay[(9,17,1)]),' 9→1→13',int(pay[(9,1,13)]),' 1→9→7(7抜きで外れ)',int(pay[(1,9,7)]))
import csv
with open('keiba_paper/2026-12-13_hanshinjf_real.csv','w') as f:
    f.write('plan,type,combination,amount\n')
    for k,a in fuku.items(): f.write(f"real,3連複,{k[0]}={k[1]}={k[2]},{a}\n")
    for k,a in tan.items(): f.write(f"real,3連単,{k[0]}-{k[1]}-{k[2]},{a}\n")
