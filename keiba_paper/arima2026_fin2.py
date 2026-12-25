from are import *
base=['ダロク','ダクマ','ダマレ','マクレ','ロクレ','ダロレ']
an=[x+h for x in('ダク','ダマ','ダレ') for h in 'バゴヘコスピ']+['ダロバ','ダロヘ','ダロコ','ダロゴ','ダロタ','ダマタ']
G=new('バヘコ','バヘコ',500,200,100,100,base+an);print(sum(G[0].values())+sum(G[1].values()));info('丁',*G)
G[1].pop(b.key('ロクレ'))
T=sum(G[0].values())+sum(G[1].values());print('残',15000-T)
if 0<15000-T<=300:G[1][b.key('ダクレ')]=15000-T
info('戊',*G)
def rainplan():
    tt=merge((F('ダ','クマタ','クマタ'),500),(F('ク','ダマタ','ダマタ'),300),(F('タ','ダクマ','ダクマ'),200),lot)
    for c in F('ダ','クマタ','バヘコ')+F('ダ','バヘコ','クマタ'):tt[c]=tt.get(c,0)+100
    ff={}
    for k in ['ダロク','ダクマ','ロクタ','ダロタ','マクレ']+[x+h for x in('ダク','ダマ','ダタ') for h in 'バゴヘコスレ']+['ダロバ','ダロヘ','ダロコ','ダロゴ','ダロレ','ダクピ']:ff[b.key(k)]=math.ceil(15000/b.o3f(k)/100)*100
    for k in lot[0]:ff[b.key(k)]=max(100,ff.get(b.key(k),0))
    return tt,ff
if __name__=='__main__':
    q=rainplan();info('雨',*q)
    tt,ff=G
    assert sum(tt.values())+sum(ff.values())==15000
    pay=lambda c:tt.get(c,0)*b.o3t(c)+ff.get(b.key(c),0)*b.o3f(c)
    for nm,l in (('ダ本線',F('ダ','クマレ','クマレ')),('ダ→人→穴',F('ダ','クマレ','バヘコ')),('ダ→穴→人',F('ダ','バヘコ','クマレ')),('ク',F('ク','ダマレ','ダマレ')),('レ',F('レ','ダクマ','ダクマ'))):
        print(nm,[('→'.join(str(W[x]) for x in c),tt[c],b.o3t(c)) for c in l],'戻り',round(min(map(pay,l))),round(max(map(pay,l))))
    print([('-'.join(map(str,sorted(W[x] for x in k))),a,b.o3f(k),round(a*b.o3f(k))) for k,a in sorted(ff.items(),key=lambda z:b.o3f(z[0]))])
    print('ダノンなし',100*sum(M[c] for c in M if 'ダ' not in c and pay(c)>0))
