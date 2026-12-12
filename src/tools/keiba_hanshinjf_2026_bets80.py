"""2026-12-13 阪神JF 予想家の「実際の買い目」を数える(12/13 ご主人様「3連単3連複も何パターンもあるでしょ！何件有るか出してみて!3以下は纏めでオケ」)
スクショで買い目が読めた人だけ(馬連・ワイド・単勝・曖昧なものは除く)。1人が同じ組を何点で買っても1件と数える。"""
import itertools, collections
F=lambda a,b,c:{tuple(sorted(o)) for o in itertools.product(a,b,c) if len(set(o))==3}
T=lambda a,b,c:{o for o in itertools.product(a,b,c) if len(set(o))==3}
BOX=lambda s:{tuple(sorted(o)) for o in itertools.combinations(s,3)}
TBOX=lambda s:set(itertools.permutations(s,3))
def W2(a,b,others): return {tuple(sorted((a,b,x))) for x in others}
def W1(a,others): return BOX_(a,others)
def BOX_(a,others): return {tuple(sorted((a,x,y))) for x,y in itertools.combinations(others,2)}
def TM2(a,b,others): return {p for x in others for p in itertools.permutations((a,b,x))}
fuku={  # 3連複
 '阿見':{(1,9,12)},
 'ka102zu':{(1,3,7),(1,3,9),(3,7,9)},
 '予算6000円':BOX_(9,[1,3,7,8,12,15,17])|{tuple(sorted(x)) for x in [(15,7,8),(15,7,12),(15,8,12)]},
 'hiroshi.kik':BOX_(1,[3,5,9,12,14]),
 'masahirozoe3':BOX_(9,[1,13,3,6,17,12]),
 'okinawa':BOX([1,3,5,9,13,17,18]),
 'm.oshikawa':BOX([1,5,7,9])|BOX([1,3,5,9])|BOX([1,3,9,12])|BOX_(9,[1,3,5,7,13,17]),
 'jyuusyou':F([1],[3,8,13,14,17],[3,7,8,12,13,14,17]),
 'yunayunapengin':F([7],[1,9,15],[1,9,15,3,5,12]),
 'straight_go_':F([9],[7,13],[1,3,4,7,8,13,14,17]),
 '1-9軸の馬券':W2(1,9,[3,5,7,13,17]),
 'harapeko':{tuple(sorted(x)) for x in [(1,3,5),(1,5,7),(1,7,9),(1,7,12),(1,9,12),(1,3,9),(5,6,7),(7,9,12),(7,12,17),(1,6,7),(6,7,9),(5,7,12)]},
 'sheng_shiyou':{(1,5,9),(1,5,12),(1,9,12),(5,9,12)},
 'keisukeijyuin':F([7],[1,13,17],[1,13,17,9,6]),
 'masato_kino':F([9],[3,1,12],[3,13,16,1,2,4,12,7,6]),
 'noaimpact':BOX([1,3,7,9,13]),
 '1・7・9の方':W2(1,9,[3,5,7,13,17]),
 'kenichi':W2(1,9,[3,5,7,13,14,15]),
 '新聞の全頭診断の方':W2(1,9,[3,5,7,12,13,17]),
 'keiba_memo_note':F([9,1],[1,5,3,17],[5,3,7,17,13,12]),
 '競馬セレクト':W2(1,9,[7,17,5,15]),
 'umafree':set(),
}
tan={  # 3連単
 'ttora1101':T([1,9],[1,9,12,13],[1,5,6,9,12,13,17]),
 'zio.honjo':T([9],[1],[3,5,6,7,13,17]),
 '村松':T([1],[2,3,5,9,13,14,17],[2,3,5,9,13,14,17]),
 '予算6000円':T([9],[3,8,12,17],[1,3,7,8,12,15,17]),
 '馬券写真':T([1,9],[1,5,9,13],[1,3,5,7,9,13]),
 'koyamafit':TBOX([17,1,9,7]),
 'h.kazumi':T([17],[1,3,6,12,15],[7])|T([17],[7],[1,3,6,12,15]),
 'uto_chihiro':T([1,9],[1,9,12],[1,3,5,7,9,12,13,17]),
 'masato_kino':TM2(9,3,[1,2,12]),
 '1・7・9の方':T([1,7,9],[1,3,5,7,9,13,17],[1,7,9]),
 'kenichi':T([1],[9],[3,5,7,13,14,15]),
 'mao3dayo':{(9,1,17)},
 '1→12→3の方':{(1,12,3)},
 'go_for_it888':{(1,9,3)},
 'ken333ta':{(9,17,1)},
}
cf=collections.Counter(); ct=collections.Counter()
for v in fuku.values(): cf.update(v)
for v in tan.values(): ct.update(v)
if __name__=='__main__':
    print('3連複の買い目を出した人',sum(1 for v in fuku.values() if v),'人 / 組の種類',len(cf))
    for k,n in cf.most_common():
        if n>=4: print(' 3連複','-'.join(map(str,k)),n,'人')
    for lo,hi in [(3,3),(2,2),(1,1)]: print(f' 3連複 {lo}人の組',sum(1 for n in cf.values() if n==lo),'種類')
    print('3連単の買い目を出した人',len(tan),'人 / 組の種類',len(ct))
    for k,n in ct.most_common():
        if n>=4: print(' 3連単','→'.join(map(str,k)),n,'人')
    for lo in (3,2,1): print(f' 3連単 {lo}人の組',sum(1 for n in ct.values() if n==lo),'種類')

# ---- 80人版の買い目(15,000円) と 今の買い目 の比較 ----
import importlib.util,io,contextlib,math,csv
def _load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(m)
    return m
fz=_load('fz','src/tools/keiba_hanshinjf_2026_final15000.py'); tp=fz.tp; rl=fz.rl; H=fz.v2.H
fo=lambda k: rl.F[k] if k in rl.F else tp.fodds(k)[0]
to=lambda h: rl.S[h] if h in rl.S else tp.todds(h)[0]
NF={}
for k,n in cf.items():
    if n>=4: NF[k]=max(100,math.ceil(15000/fo(k)/100)*100)
NT={}
for k,n in ct.items():
    if n>=4: NT[k]=300
    elif n==3: NT[k]=100
for r in csv.DictReader(open('keiba_paper/2026-12-13_hanshinjf_yume.csv')):
    k=tuple(int(x) for x in r['combination'].replace('=','-').split('-'))
    if r['type']=='3連複': NF[tuple(sorted(k))]=NF.get(tuple(sorted(k)),0)+100
    else: NT[k]=NT.get(k,0)+100
left=15000-sum(NF.values())-sum(NT.values())
NF[(1,7,9)]+=left//2//100*100; NF[(1,3,9)]+=left-left//2//100*100
def evm(T,f,t):
    cost=sum(f.values())+sum(t.values()); hit=prof=e=0; mn=10**9
    for o,p in T.items():
        h=tuple(H[i][0] for i in o); k=tuple(sorted(h))
        r=f.get(k,0)*fo(k)+t.get(h,0)*to(h); e+=p*r
        if r>0: hit+=p; mn=min(mn,r)
        if r>cost: prof+=p
    return cost,hit*100,prof*100,(hit-prof)*100,e/cost*100,mn
if __name__=='__main__':
    print('\n80人版: 3連複',len(NF),'点',sum(NF.values()),'円 / 3連単',len(NT),'点',sum(NT.values()),'円')
    for name,T in [('執事',fz.v2.T),('80人の合議',tp.T_tip),('半々',tp.T_mix)]:
        for pn,f,t in [('今の15,000円',fz.fuku,fz.tan),('80人版',NF,NT)]:
            c,h,pr,g,r,mn=evm(T,f,t); print(f"{name} {pn}: 当たる{h:.1f}% 黒字{pr:.1f}% ガミ{g:.1f}% 推定回収{r:.0f}% 最小払戻{int(mn):,}")
    # 80人の「誰かが買った組」に実際の着順が入る確率(合議で測る)
    with open('keiba_paper/2026-12-13_hanshinjf_bets80.csv','w') as w:
        w.write('plan,type,combination,amount\n')
        for k,a in sorted(NF.items(),key=lambda x:-x[1]): w.write(f"bets80,3連複,{k[0]}={k[1]}={k[2]},{a}\n")
        for k,a in sorted(NT.items(),key=lambda x:-x[1]): w.write(f"bets80,3連単,{k[0]}-{k[1]}-{k[2]},{a}\n")
