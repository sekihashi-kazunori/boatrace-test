s=open('study.py').read();s=s[:s.index("cand=[b.key")]
exec(s)
import json
def plan(third,heads2,heads3,ext):
    X=third;tt=merge((F('ダ','クマ'+X,'クマ'+X),600),(F('ダ','クマ'+X,'ロ'),300),(F('ク','ダマ'+X,'ダマ'+X),heads2),(F(X,'ダクマ','ダクマ'),heads3),*([(yume,100)] if X=='レ' else []),lot)
    ff={b.key(k):math.ceil(15000/b.o3f(k)/100)*100 for k in ext}
    for k in lot[0]:ff[b.key(k)]=100
    return tt,ff
R=plan('レ',300,200,['ダクマ','ダロク','ダロマ','ダロレ','ダマレ','マクレ','ロマク','ロクレ','ダクバ','ダクゴ','ダクヘ','ダマバ','ダマゴ','ダマヘ','ダレバ','ダレゴ','ダロゴ','ダロバ','ダロヘ'])
R[1][b.key('ダクレ')]=100
A=plan('タ',500,300,['ダクマ','ダロク','ダロマ','ダロタ','ダマタ','クマタ','ロマク','ロクタ','ダクゴ','ダクバ','ダクヘ','ダマゴ','ダロゴ','ダクレ','ダマレ','ダロレ','ダロバ','ダマバ','ダロヘ'])
A[1][b.key('ダクタ')]=200;assert sum(A[0].values())+sum(A[1].values())==15000==sum(R[0].values())+sum(R[1].values())
def show(n,tt,ff,fn,wt):
    global V
    T=sum(tt.values());Q=sum(ff.values());print('##',n,T,Q,T+Q);V=pr(wt);ev(n,tt,ff)
    lo=[(tt.get(c,0)*b.o3t(c)+ff.get(b.key(c),0)*b.o3f(c),c) for c in M if c in tt or b.key(c) in ff];lo.sort();print('最低',lo[:3],'最高',lo[-1])
    t3=[tt[c]*b.o3t(c)+ff.get(b.key(c),0)*b.o3f(c) for c in tt if c not in lot[0]];print('3連単の戻り',min(t3),max(t3))
    f3=[a*b.o3f(k) for k,a in ff.items() if 'コ' not in k and a>100];print('3連複の戻り',min(f3),max(f3))
    print('ダノンなし的中',round(100*sum(M[c] for c in M if 'ダ' not in c and(c in tt or b.key(c) in ff)),1),'ダ3着内',round(100*sum(M[c] for c in M if 'ダ' in c),1))
    rows=[]
    for c,a in tt.items():rows.append(['宝くじ' if 'コ' in c else '夢' if a==100 else '鉄板','3連単',c,a,b.o3t(c)])
    for c,a in ff.items():rows.append(['宝くじ' if 'コ' in c else '鉄板','3連複',''.join(sorted(c,key=W.get)),a,b.o3f(c)])
    rows.sort(key=lambda r:(['鉄板','夢','宝くじ'].index(r[0]),r[1]!='3連単',r[4]))
    with open('/home/claude/boatrace-test/keiba_paper/'+fn,'w',newline='') as g:
        w=csv.writer(g);w.writerow('plan,type,umaban,combination,amount,mikomi_odds'.split(','))
        for r in rows:
            z='→' if r[1]=='3連単' else '=';w.writerow([r[0],r[1],z.join(str(W[x]) for x in r[2]),z.join(b.N[x] for x in r[2]),r[3],r[4]])
    return rows
rows=show('新',*R,'2026-12-27_arima_shin_1225.csv',adj)
for r in rows:
    if r[0]=='鉄板':print(r[1],'-'.join(str(W[x]) for x in r[2]),r[3],r[4],round(r[3]*r[4]))
wet={'タ':1.5,'ク':1.3,'ダ':1.1,'マ':1.0,'レ':.7,'ロ':.9,'バ':.7,'ピ':.6,'ゴ':.9}
show('雨',*A,'2026-12-27_arima_shin_ame_1225.csv',wet)
if sum(R[0].values())+sum(R[1].values())==15000:json.dump([[r[0],r[1],[W[x] for x in r[2]],r[3],r[4]] for r in rows],open('mine.json','w'),ensure_ascii=False)
