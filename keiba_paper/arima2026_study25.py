s=open('cmp.py').read();s=s[:s.index("W={'ク'")]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(s)
import math,csv,itertools
W={'ク':1,'ダ':2,'エ':3,'テ':4,'フ':5,'ヴ':6,'コ':7,'タ':8,'ス':9,'マ':10,'レ':11,'ヘ':12,'ロ':13,'ピ':14,'バ':15,'ゴ':16}
def build(a,r,c,l,extra):
    tt=merge((F('ダ','クマレ','クマレ'),a),(F('ダ','クマレ','ロ'),r),(F('ク','ダマレ','ダマレ'),c),(F('レ','ダクマ','ダクマ'),l),(yume,100),lot)
    fams=['ダクマ','ダロク','ダロマ','ダロレ','ダマレ','マクレ','ロマク','ロクレ']+extra
    ff={b.key(k):math.ceil(15000/b.o3f(k)/100)*100 for k in fams}
    for k in lot[0]:ff[b.key(k)]=100
    return tt,ff
cand=[b.key(x+y+z) for x,y,z in itertools.combinations('ダクマレロバゴヘタ',3)]
cand=[k for k in cand if sum(c in 'バゴヘ' for c in k)==1 and 'ダ' in k and 'タ' not in k]
P={c:sum(M[''.join(x)] for x in itertools.permutations(c)) for c in cand}
for k in sorted(cand,key=lambda k:-P[k]):print('-'.join(map(str,sorted(W[x] for x in k))),k,round(100*P[k],2),b.o3f(k),math.ceil(15000/b.o3f(k)/100)*100)
ev('今',t,f)
for nm,p in {'案1':(700,300,400,300,['ダクバ','ダクゴ','ダクヘ','ダマバ']),'案2':(600,300,400,300,['ダクバ','ダクゴ','ダクヘ','ダマバ','ダマゴ','ダレバ','ダレヘ']),'案3':(600,300,300,200,['ダクバ','ダクゴ','ダクヘ','ダマバ','ダマゴ','ダマヘ','ダレバ','ダレゴ','ダレヘ'])}.items():
    tt,ff=build(*p);print(nm,sum(tt.values()),sum(ff.values()),sum(tt.values())+sum(ff.values()));ev(nm,tt,ff)
