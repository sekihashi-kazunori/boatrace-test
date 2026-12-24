import itertools,build as b
O=b.O;K=b.K
D={2025:(3,12,2,16580,131710),2024:(5,10,2,20850,196520),2023:(2,7,6,8050,42110),2022:(1,6,3,2520,9740),2021:(1,5,2,1440,7180),2020:(1,11,2,7370,50150),2019:(2,3,4,10750,57860),2018:(3,1,9,4910,25340),2017:(1,8,3,5420,25040),2016:(1,2,3,1050,3940),2015:(8,5,4,20360,125870),2014:(4,9,1,None,None),2013:(1,4,2,1420,5240),2012:(1,10,2,4020,24250),2011:(1,7,9,24290,78260),2010:(2,1,14,11610,60770),2009:(2,1,11,5460,18890),2008:(1,14,10,192500,985580),2007:(9,5,6,73320,800880),2006:(1,6,3,2890,9680)}
adj=dict(ダ=1.15,ク=1.25,マ=1.1,レ=1.2,タ=1.1,ロ=.8,バ=.8,ゴ=.7,ピ=.9)
def pr(w):
    p={k:w.get(k,1)/O[k]**1.1 for k in K};z=sum(p.values());p={k:v/z for k,v in p.items()}
    q={k:v**.9 for k,v in p.items()};r={k:v**.8 for k,v in p.items()};Q=sum(q.values());S=sum(r.values())
    return {''.join(c):p[c[0]]*q[c[1]]/(Q-q[c[0]])*r[c[2]]/(S-r[c[0]]-r[c[1]]) for c in itertools.permutations(K,3)}
M=pr({});V=pr(adj)
order=sorted(K,key=lambda k:O[k])
def ev(name,t,f):
    cost=sum(t.values())+sum(f.values())
    pay=lambda c:t.get(c,0)*b.o3t(c)+f.get(b.key(c),0)*b.o3f(c)
    hit=[c for c in M if pay(c)>0];pp=lambda P,c:P[c]
    r=lambda P:(round(100*sum(P[c] for c in hit),1),round(100*sum(P[c] for c in hit if c in t),1),round(100*sum(P[c] for c in hit if pay(c)>=cost),1),round(100*sum(P[c]*pay(c) for c in hit)/cost))
    back=[]
    for y,(i,j,k,ff,tt) in D.items():
        c=order[i-1]+order[j-1]+order[k-1];w=f.get(b.key(c),0)/100*(ff or 0)+t.get(c,0)/100*(tt or 100000)
        if w:back.append((y,c,round(w)))
    print(name,cost,len(t)+len(f),'的中/単/元取り/回収 市場',r(M),'執事補正',r(V));print('  過去20年',len(back),back,round(100*sum(x[2] for x in back)/cost/20))
    return cost
F=b.F;U=b.U
def merge(*l):
    d={}
    for cs,a in l:
        for c in cs:d[c]=d.get(c,0)+a
    return d
yume=F('タダクレ','タダクレ','タダクレ');yume=[c for c in yume if 'タ' in c]
lot=(['タクコ','ダピコ'],100)
kj=lambda l:[b.key(x) for x in l]
old_t=merge((F('ダ','バマレゴ','クロ'),1000),(yume,100),lot);old_f=merge((U('ダ','クロ','バマレゴ'),600),(kj(lot[0]),100))
ev('旧',old_t,old_f)
if 1:
    t0=(yume,100)
    n1t=merge((F('ダク','ダクマレ','ダクマレロ'),300),t0,lot)
    fam={'ダクマ':900,'ダクレ':1200,'ダロク':800,'ダマレ':800,'ダロマ':600,'ダロレ':600,'クマレ':800,'クロマ':600,'クロレ':600,'ダクバ':500}
    n1f=merge(*[([b.key(k)],v) for k,v in fam.items()],(kj(lot[0]),100));ev('新1',n1t,n1f)
    n2t=merge((F('ダク','ダクマレ','ダクマレ'),500),t0,lot)
    fam2={'ダクマ':1100,'ダクレ':1300,'ダロク':900,'ダマレ':900,'クマレ':900,'ダロレ':600,'クロレ':600,'ダクバ':500}
    n2f=merge(*[([b.key(k)],v) for k,v in fam2.items()],(kj(lot[0]),100));ev('新2',n2t,n2f)
    n3t=merge((F('ダクレ','ダクマレ','ダクマレ'),400),t0,lot)
    n3f=merge(*[([b.key(k)],v) for k,v in {'ダクマ':1100,'ダクレ':1300,'ダロク':800,'ダマレ':900,'クマレ':900,'ダクバ':600}.items()],(kj(lot[0]),100));ev('新3',n3t,n3f)
for x in ['ダクマ','ダクレ','ダロク','ダマレ','ダロマ','ダロレ','クマレ','クロマ','クロレ','ダクバ','ダクタ','ダクゴ']:print(x,b.o3f(x),end=' ')
print()
base=F('ダク','ダクマレ','ダクマレ');rob=F('ダク','ダクマレ','ロ')
t=merge((base,700),(rob,300),(yume,100),lot)
fam={'ダクレ':200,'ダクマ':400,'ダマレ':200,'クマレ':200,'ダロク':400,'ダロマ':400,'ダロレ':300,'クロマ':300,'クロレ':200}
f=merge(*[([b.key(k)],v) for k,v in fam.items()],(kj(lot[0]),100))
assert ev('最終',t,f)==15000
import csv,json
W={'ク':1,'ダ':2,'エ':3,'テ':4,'フ':5,'ヴ':6,'コ':7,'タ':8,'ス':9,'マ':10,'レ':11,'ヘ':12,'ロ':13,'ピ':14,'バ':15,'ゴ':16}
rows=[]
for c,a in t.items():
    g='宝くじ' if c in lot[0] else '夢' if 'タ' in c else '鉄板';rows.append([g,'3連単',c,a,b.o3t(c)])
for c,a in f.items():rows.append(['宝くじ' if 'コ' in c else '鉄板','3連複',c,a,b.o3f(c)])
rows.sort(key=lambda r:(['鉄板','夢','宝くじ'].index(r[0]),r[1]!='3連単',r[4]))
lo=[]
for r in rows:
    pay=r[3]*r[4]+(f.get(b.key(r[2]),0)*b.o3f(r[2]) if r[1]=='3連単' else 0);r.append(round(pay))
    print(r[0],r[1],''.join(('→' if r[1]=='3連単' else '-')+str(W[x]) for x in r[2])[1:],b.N and r[2],r[3],r[4],r[5]);lo.append(pay)
print(len(rows),sum(r[3] for r in rows),min(lo))
sh=lambda c:sum(r[3] for r in rows if c in r[2]);print({c:sh(c) for c in 'ダクマレロタ'})
print('予想家が最も重なる',b.c3.most_common(3))
with open('/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_wakugo_1224b.csv','w',newline='') as g:
    w=csv.writer(g);w.writerow('plan,type,umaban,combination,amount,mikomi_odds,mikomi_harai'.split(','))
    for r in rows:
        z=sorted(r[2],key=W.get) if r[1]=='3連複' else r[2];s='→' if r[1]=='3連単' else '='
        w.writerow([r[0],r[1],s.join(str(W[x]) for x in z),s.join(b.N[x] for x in z),*r[3:]])
json.dump([[r[0],r[1],[W[x] for x in (sorted(r[2],key=W.get) if r[1]=='3連複' else r[2])],r[3],r[4]] for r in rows],open('mine.json','w'),ensure_ascii=False)

q=[p for p in b.P if p['day']=='12/24夜'];print(len(q))
for c in base+rob:print('3単',c,sum(any(c in x[2] for x in p['bets'] if x[0]=='t') for p in q),b.o3t(c),t[c]*b.o3t(c)+f[b.key(c)]*b.o3f(c))
for k in fam:
    k=b.key(k);print('3複',k,sum(any(k in x[2] for x in p['bets'] if x[0]=='f') for p in q),b.o3f(k),f[k]*b.o3f(k))
for x in 'クダマレロタバゴピコ':print(x,'1着',sum(any(c[0]==x for y in p['bets'] if y[0]=='t' for c in y[2]) for p in q),'入',sum(any(x in c for y in p['bets'] for c in y[2]) for p in q))
