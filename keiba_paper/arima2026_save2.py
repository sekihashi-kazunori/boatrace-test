from fin2 import *
def rows(tt,ff):
    r=[['宝くじ' if 'コ' in c and 'タ' in c or c=='ダピコ' else '夢' if 'タ' in c else '鉄板','3連単',c,a,b.o3t(c)] for c,a in tt.items()]
    r+=[['鉄板','3連複',''.join(sorted(k,key=W.get)),a,b.o3f(k)] for k,a in ff.items()]
    r.sort(key=lambda x:(['鉄板','夢','宝くじ'].index(x[0]),x[1]!='3連単',x[4]));return r
def save(fn,r):
    assert sum(x[3] for x in r)==15000
    with open('/home/claude/boatrace-test/keiba_paper/'+fn,'w',newline='') as g:
        w=csv.writer(g);w.writerow('plan,type,umaban,combination,amount,mikomi_odds'.split(','))
        for x in r:
            z='→' if x[1]=='3連単' else '=';w.writerow([x[0],x[1],z.join(str(W[y]) for y in x[2]),z.join(b.N[y] for y in x[2]),x[3],x[4]])
q=rainplan()
for c in F('ダ','クマタ','クマタ'):q[0][c]+=100
q[1][b.key('ダクタ')]=q[1].get(b.key('ダクタ'),0)+200
r=rows(*G);save('2026-12-27_arima_are_1225.csv',r);info('雨',*q);save('2026-12-27_arima_are_ame_1225.csv',rows(*q))
json.dump([[x[0],x[1],[W[y] for y in x[2]],x[3],x[4]] for x in r],open('mine.json','w'),ensure_ascii=False)
open('index.html','w').write(open('tpl.html').read().replace('/*D*/',open('d.json').read()).replace('/*M*/',open('mine.json').read()))
