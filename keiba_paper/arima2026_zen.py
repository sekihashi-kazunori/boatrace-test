import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):from save2 import *
no=lambda t,f:round(100*sum(M[c] for c in M if 'ダ' not in c and (c in t or b.key(c) in f)),1)
def tan(main,ana,heads):
    t=merge((F('ダ',heads,heads),main),*[(F(h,'ダ'+heads.replace(h,''),'ダ'+heads.replace(h,'')),100) for h in heads],([x+c for x in heads for c in('ダバ','バダ')],100),lot)
    if 'タ' not in heads:t=merge(*[([c],a) for c,a in t.items()],(yume,100))
    for c in F('ダ',heads,ana)+F('ダ',ana,heads):t[c]=t.get(c,0)+100
    return t
def fuku(keys):
    f={}
    for k in keys:f[b.key(k)]=math.ceil(15000/b.o3f(k)/100)*100
    for k in lot[0]:f[b.key(k)]=max(100,f.get(b.key(k),0))
    return f
nd=['ロマク','ロクレ','マクレ','ロマレ','ロマバ','ロマゴ','ロクバ','ロクゴ','マクバ','マクゴ','ロバレ','ロゴレ','ロクタ','ロマタ','クレバ','クレゴ','マレバ','マレゴ']
for k in nd:print(k,b.o3f(k),math.ceil(150/b.o3f(k))*100,end=' | ')
print()
d0=['ダロク','ダクマ','ダマレ','ダロレ','ダロゴ','ダロバ','ダロヘ','ダマゴ','ダマバ','ダクゴ','ダクバ','ダクヘ','ダマヘ','ダレバ','ダレゴ']
d1=['ダクコ','ダマコ','ダロコ','ダクピ']
cand={
'A':(tan(400,'バヘ','クマレ'),d0+d1+['ロマク','ロクレ','マクレ','ロマレ','ロマバ','マクバ','ロクバ']),
'B':(tan(300,'バヘ','クマレ'),d0+d1+['ロマク','ロクレ','マクレ','ロマレ','ロマバ','マクバ','ロクバ','ロクゴ','マクゴ','ロマゴ']),
'C':(tan(400,'バヘ','クマレ'),d0+['ロマク','ロクレ','マクレ','ロマレ','ロマバ','マクバ','ロクバ','ロクゴ','マクゴ','ロマゴ'])}
if __name__=='__main__':
    for n,(t,k) in cand.items():
        f=fuku(k);f[b.key('ダクレ')]=100;info(n,t,f);print('  ダノン4着以下で的中',no(t,f))
