"""12/27 最終(芝は稍重)。_1227d の稍重以上の案に最新オッズ(3連単12:36・3連複14:26)を入れ、3連単のガミだけ金額で直す"""
import csv,re,sys
sys.path.insert(0,'keiba_paper')
from arima2026_yoru_1227c import rd,rep
T="010208:136.2, 010210:66.3, 010211:53.9, 010213:105.7, 010215:114.8, 010216:169.1, 010802:167.6, 011002:69.8, 011013:199.2, 011102:65.8, 011302:125.1, 011310:241.4, 011602:168.2, 020108:143.7, 020109:1106.0, 020110:66.5, 020111:56.9, 020112:972.5, 020113:105.7, 020115:155.1, 020116:189.9, 020801:217.1, 020810:301.2, 021001:84.1, 021008:259.2, 021009:1741.0, 021012:1503.8, 021013:174.6, 021015:251.4, 021016:282.7, 021101:81.2, 021301:148.5, 021309:2512.3, 021310:207.7, 021312:2633.4, 021314:757.7, 021413:1074.7, 021501:187.9, 021510:304.1, 021601:254.3, 021610:375.8, 080102:204.3, 080201:261.8, 080210:408.3, 081002:430.9, 100102:90.8, 100201:104.8, 110102:74.7, 110201:95.1, 110210:148.3, 111002:135.2, 130102:155.9, 130201:180.3"
F="010207:101.9 010209:253.0 010211:13.7 010212:216.8 010213:23.9 010214:99.3 010215:27.1 010216:36.6 010810:58.8 010813:103.1 011013:49.5 020810:52.7 020813:85.0 020910:422.6 020913:597.0 021011:22.8 021012:376.7 021013:40.1 021015:57.0 021213:658.5 021314:191.1 021315:88.7 081013:154.5"
P=lambda s:{tuple(int(a[i:i+2]) for i in(0,2,4)):float(a[7:]) for a in re.split(r',?\s+',s)}
OT,OF=P(T),P(F); t,f=rd('yayaomo','1227d'); assert set(OT)==set(t),set(OT)^set(t); assert set(OF)==set(f),set(OF)^set(f)
for c in t:t[c][1]=OT[c]
for c in f:f[c][1]=OF[c]
pay=lambda c:t[c][0]*t[c][1]+(f[tuple(sorted(c))][0]*f[tuple(sorted(c))][1] if tuple(sorted(c)) in f else 0)
rep('直す前',t,f)
for c in list(t):
    while pay(c)<15500:
        t[c][0]+=100; t[(2,1,10)][0]-=100; print('増額',c,t[c],round(pay(c)))
rep('最終',t,f)
nm={}
for r in csv.DictReader(open('keiba_paper/2026-12-27_arima_yoru_yayaomo_1227d.csv')): nm.update(zip(map(int,re.findall(r'\d+',r['umaban'])),re.split('[→=]',r['combination'])))
with open('keiba_paper/2026-12-27_arima_final.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for d,ty,s in((t,'3連単','→'),(f,'3連複','=')):
        for c,(a,o) in d.items(): w.writerow(['執事',ty,s.join(map(str,c)),s.join(nm[x] for x in c),a,o])
for h in(2,1,10,11,8,13):
    G=sorted([c for c in t if c[0]==h],key=lambda c:(-t[c][0],t[c][1])); print('##',h,len(G),sum(t[c][0] for c in G))
    for c in G: print(c,t[c],round(pay(c)))
for c in sorted(f,key=lambda c:f[c][1]): print(c,f[c])
