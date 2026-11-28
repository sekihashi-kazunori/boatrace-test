"""WIN5 の過去検証(紙上)。keiba/win5/history.csv と keiba/*.csv(確定単勝オッズ)を使う。
2026-11-29 ご主人様「2年くらい遡って検証出来る？」。注意: 確定オッズで買い目を決めているので、実際より少し有利な結果になる。
    python3 src/tools/win5_backtest.py
"""
import csv,glob,itertools,math,sys
from collections import defaultdict
R=defaultdict(list)
for p in glob.glob("keiba/20*.csv"):
    for r in csv.DictReader(open(p)): R[r["race_id"]].append(r)
rows=[]
for h in csv.DictReader(open("keiba/win5/history.csv")):
    ids=h["race_ids"].split()
    if not all(i in R for i in ids): continue
    legs=[];ok=True
    for i in ids:
        hs=[x for x in R[i] if x["popularity"].isdigit()]
        hs.sort(key=lambda x:int(x["popularity"]))
        w=[int(x["popularity"]) for x in hs if x["rank"]=="1"]
        if not w: ok=False;break
        od=[]
        for x in hs:
            try: od.append(float(x["win_odds"]))
            except: od.append(999)
        legs.append({"wp":min(w),"odds":od})
    if ok: rows.append((h["date"],legs,int(h["payout"] or 0)))
def greedy(legs,maxpts):
    k=[1]*5
    p=[0.8/l["odds"][0] for l in legs]
    while True:
        best=None
        for i,l in enumerate(legs):
            if k[i]>=len(l["odds"]): continue
            nk=k[:];nk[i]+=1
            if math.prod(nk)>maxpts: continue
            gain=(p[i]+0.8/l["odds"][k[i]])/p[i]  # ratio of hit prob
            cost=nk[i]/k[i]
            sc=math.log(gain)/math.log(cost)
            if best is None or sc>best[0]: best=(sc,i)
        if not best: return k
        i=best[1]; p[i]+=0.8/legs[i]["odds"][k[i]]; k[i]+=1
def run(maxpts):
    cost=ret=hits=0; hl=[]
    for d,legs,pay in rows:
        k=greedy(legs,maxpts); cost+=math.prod(k)*100
        if all(l["wp"]<=kk for l,kk in zip(legs,k)): hits+=1; ret+=pay; hl.append((d,pay))
    return hits,len(rows),cost,ret,round(ret/cost*100,1),hl
for m in (32,64,100,200,500):
    h,n,c,r,roi,hl=run(m); print(m,"点以内:",h,"/",n,"回的中 投資",c,"払戻",r,"回収率",roi,"%", sorted(p for _,p in hl)[-3:])
