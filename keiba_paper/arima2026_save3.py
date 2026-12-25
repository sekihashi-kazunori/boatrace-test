import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):from save2 import *
assert len(b.P)==186
print({k:sum(any(k in c for y in p['bets'] for c in y[2]) for p in b.P if p['day'][:5]=='12/25' or p['day']=='12/24夜') for k in 'ダクレマロバタゴ'})
def var(add,main=-100):
    tt,ff=dict(G[0]),dict(G[1])
    for c in F('ダ','クマレ','クマレ'):tt[c]+=main
    for c,a in add:tt[c]=tt.get(c,0)+a
    return tt,ff
info('今',*G)
v1=var([(c,100) for c in F('ダ','バ','クマレ')+F('ダ','クマレ','バ')]);info('バス倍',*v1)
v2=var([(x+c,100) for x in 'クマレ' for c in('ダバ','バダ')]);info('頭違いバス',*v2)
no=lambda v:round(100*sum(M[c] for c in M if c[0]!='ダ' and c in v[0]),2);print('ダ1着以外の3単',no(G),no(v1),no(v2))
tt,ff=dict(G[0]),dict(G[1])
for c in F('ダ','クマレ','クマレ'):tt[c]-=100
for c in F('ク','ダマレ','ダマレ'):tt[c]-=100
for c in F('マ','ダクレ','ダクレ')+[x+c for x in 'クマレ' for c in('ダバ','バダ')]:tt[c]=tt.get(c,0)+100
v3=(tt,ff);info('頭を散らす',*v3);print('ダ1着以外の3単',no(v3))
v2=v3
g=F('クマレ','ダクマレ','ダクマレ');print(len(g),[(('→'.join(str(W[y]) for y in c)),tt[c],b.o3t(c)) for c in g+[x+c for x in 'クマレ' for c in('ダバ','バダ')]])
p2=lambda c:tt.get(c,0)*b.o3t(c)+ff.get(b.key(c),0)*b.o3f(c)
print('本線戻り',[round(p2(c)) for c in F('ダ','クマレ','クマレ')],'頭ちがい',round(min(map(p2,g))),round(max(map(p2,g))))
K='/home/claude/boatrace-test/keiba_paper/';0
r=rows(*v2);save('2026-12-27_arima_are_1225.csv',r)
json.dump([[x[0],x[1],[W[y] for y in x[2]],x[3],x[4]] for x in r],open('mine.json','w'),ensure_ascii=False)
open('index.html','w').write(open('tpl.html').read().replace('/*D*/',open('d.json').read()).replace('/*M*/',open('mine.json').read()))
