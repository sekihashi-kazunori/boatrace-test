import io,contextlib,math,csv,json,itertools
s=open('final25.py').read();s=s[:s.index("def show")]
with contextlib.redirect_stdout(io.StringIO()):exec(s)
rank={k:i+1 for i,k in enumerate(sorted(K,key=lambda k:O[k]))}
Yr=[tuple(map(int,r.split())) for r in "2025 3 12 2|2024 5 10 2|2023 2 7 6|2022 1 6 3|2021 1 5 2|2020 1 11 2|2019 2 3 4|2018 3 1 9|2017 1 8 3|2016 1 2 3|2015 8 5 4|2014 4 9 1|2013 1 4 2|2012 1 10 2|2011 1 7 9|2010 2 1 14|2009 2 1 11|2008 1 14 10|2007 9 5 6|2006 1 6 3|2005 4 1 6|2004 1 3 9|2003 1 4 3|2002 2 13 8|2001 3 13 6|2000 1 2 13|1999 1 2 5|1998 4 3 11|1997 4 1 2|1996 1 3 14".split('|')]
inv={v:k for k,v in rank.items()}
def info(nm,tt,ff):
    cost=sum(tt.values())+sum(ff.values());pay=lambda c:tt.get(c,0)*b.o3t(c)+ff.get(b.key(c),0)*b.o3f(c)
    hit=[c for c in M if pay(c)>0];are=lambda c:max(rank[x] for x in c)>=6
    p=sum(M[c] for c in hit);pa=sum(M[c] for c in hit if are(c));pt=sum(M[c] for c in hit if c in tt)
    ta=sum(a for c,a in tt.items() if are(c))+sum(a for c,a in ff.items() if are(c))
    yh=[y[0] for y in Yr if pay(inv[y[1]]+inv[y[2]]+inv[y[3]])>0]
    print(f'{nm} 計{cost} 3単{sum(tt.values())} 3複{sum(ff.values())} 点{len(tt)+len(ff)} 的中{100*p:.1f} 3単{100*pt:.1f} 荒れ的中{100*pa:.1f} 回収{100*sum(M[c]*pay(c) for c in hit)/cost:.0f} 荒れへの配分{100*ta/cost:.0f}% 最低{min(map(pay,hit)):.0f} 30年{len(yh)} {yh}')
def new(H3,H2,main,cr,rg,h,keep):
    tt=merge((F('ダ','クマレ','クマレ'),main),(F('ク','ダマレ','ダマレ'),cr),(F('レ','ダクマ','ダクマ'),rg),(yume,100),lot)
    for c in F('ダ','クマレ',H3)+F('ダ',H2,'クマレ'):tt[c]=tt.get(c,0)+h
    ff={}
    for k in keep:ff[b.key(k)]=math.ceil(15000/b.o3f(k)/100)*100
    for k in lot[0]:ff[b.key(k)]=max(100,ff.get(b.key(k),0))
    return tt,ff
if __name__=='__main__':
    print(rank);info('前',*R)
    base=['ダロク','ダクマ','ダマレ','マクレ','ロクレ','ダロレ']
    an=[x+h for x in('ダク','ダマ','ダレ') for h in 'バゴヘコスピ']
    info('甲',*new('バヘコ','バヘコ',500,200,100,100,base+[x+h for x in('ダク','ダマ','ダレ') for h in 'バゴヘ']+['ダクコ','ダマコ','ダクピ']))
    info('乙',*new('バヘコピス','バヘコ',500,200,100,100,base+[x+h for x in('ダク','ダマ','ダレ') for h in 'バゴヘコ']))
    info('丙',*new('バヘコ','バヘコ',400,200,100,100,base+an))
    for k in an+['ダロバ','ダロヘ','ダロコ','ダロゴ']:print(k,b.o3f(k),math.ceil(150/b.o3f(k))*100,end=' | ')
