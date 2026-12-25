from zen import *
K='/home/claude/boatrace-test/keiba_paper/'
def fin(nm,t,keys,fn,fill,low=None):
    f=fuku(keys)
    if low:f[b.key(low)]=100
    for k in fill:
        r=15000-sum(t.values())-sum(f.values())
        a=math.ceil(15000/b.o3f(k)/100)*100
        if b.key(k) not in f and a<=r:f[b.key(k)]=a
    r=15000-sum(t.values())-sum(f.values());print(nm,'残',r);assert r==0
    info(nm,t,f);print('  ダなし',no(t,f),'ダあり',round(100*sum(M[c] for c in M if 'ダ' in c and(c in t or b.key(c) in f)),1))
    x=rows(t,f);save(fn,x);return t,f,x
t,f,x=fin('全滅対策',cand['C'][0],cand['C'][1],'2026-12-27_arima_zenmetsu_1225.csv',['ロバレ','ダクコ','ダマコ'],'ダクレ')
T=tan(600,'バヘ','クマタ')
for c in ('タダク','タクダ','クダタ','クタダ','タダマ'):T[c]+=100
kt=['ダロク','ダクマ','ダロタ','ダクタ','ダマタ','ダロゴ','ダロバ','ダロヘ','ダマゴ','ダクゴ','ダクバ','ダマバ','ダロレ','ロマク','ロクタ','ロマタ','ロクゴ','ロマゴ','クマタ','マクゴ']
fin('雨',T,kt,'2026-12-27_arima_zenmetsu_ame_1225.csv',['ダクヘ','ダマヘ','ロクレ','ロクバ','ダクレ','クゴタ','ダマレ','ダクコ','ダマコ','ダロコ','ダコタ'])
print([('-'.join(map(str,sorted(W[y] for y in k))),a,b.o3f(k),round(a*b.o3f(k))) for k,a in sorted(f.items(),key=lambda z:b.o3f(z[0]))])
json.dump([[r[0],r[1],[W[y] for y in r[2]],r[3],r[4]] for r in x],open('mine.json','w'),ensure_ascii=False)
open('index.html','w').write(open('tpl.html').read().replace('/*D*/',open('d.json').read()).replace('/*M*/',open('mine.json').read()))
