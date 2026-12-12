"""2026-12-13 阪神JF スクショ全部の合議(12/13 1時 ご主人様「スクショも参考にしろよ！スクショの全てを組み合わせて出してみて！」)
ご主人様のスクショ(予想家・テレビの6人)の印を点数にして合計: ◎5 ○4 ▲3 △☆2 注・穴・※1。順位だけの方は上から5,4,3,2,2,2,2。
重みづけは検証していない(1レースのみ)。執事の見立て(v2)と半々に混ぜた版も出す。"""
import collections
P={'◎':5,'○':4,'▲':3,'△':2,'☆':2,'注':1}
M=[ # (予想家, {馬番:印点})
('lu_keiba',{9:5,1:5,13:4,17:4,7:3,8:3,3:2,5:2,12:2,18:2,15:2}),
('ttora1101',{9:5,12:4,1:3,5:2,6:1,13:1,17:1}),
('iq150_keiba',{1:5,7:3,5:2}),
('yuanjijitian',{1:5,9:4,3:3,18:2,17:2,8:2,13:2}),
('katukon66',{3:5,7:4,1:3,9:2,5:2,12:2}),
('yukipsychedelic',{17:5,6:4,13:3,9:2,3:2,12:1,1:1}),
('go_for_it888',{1:5,9:4,3:3}),
('mihakon0322',{12:5}),
('阿見の馬券',{1:2,9:2,12:2}),
('k.iwai0531',{9:5,3:4,17:4,1:3,7:3,4:2,5:2,12:2,13:2,14:2,15:2}),
('keiba_memo_note',{9:5,17:4,5:3}),
('lucy04240624',{3:5,9:4,1:3}),
('ken333ta',{9:5,1:4,17:3}),
('nm.amdd',{17:5,6:4,3:3,9:2,14:1,12:1,5:1}),
('zio.honjo',{9:5,1:4,3:2,5:2,6:2,7:2,13:2,17:2}),
('ka102zu',{3:5,1:3,7:3,9:3}),
('tsukulab_54',{9:5,1:4,17:3,13:2,5:2,3:2,8:2}),
('hime.keiba',{6:5,17:4,2:4,3:4,9:4,1:4,16:2,8:2,13:2}),
('ai_gijiroku',{9:5,1:4,7:3,3:2,5:2,13:2,17:2}),
('oshihorse_channel',{7:5,9:4,1:3,5:2,17:2,13:2}),
('hiroshi.kik',{1:5,9:4,5:3,3:2,12:2,14:2}),
('koyamafit',{17:5,1:4,9:3,7:2}),
('村松',{1:5,17:4,2:3,5:2,9:2,14:2,3:2,13:2}),
('クリスマス画像',{13:5,7:4,1:3,9:2,3:2,5:2,12:2,15:2,17:2}),
('手書き',{1:5,9:5,7:4,12:3,16:3,3:2,5:2,13:2,4:1,11:1,17:1}),
('予算6000円',{9:5,3:3,8:3,12:3,17:3,1:2,7:2,15:2}),
('TV須田',{3:5,1:4,9:3,7:2,12:2,13:2,17:2,18:2}),
('TV古谷',{4:5,1:4,9:3,8:2,12:2,15:2,17:2,18:2}),
('TV棟広',{17:5,1:4,3:3,9:2,7:1,15:1}),
('TV辻',{13:5,5:4,17:3,9:2,1:2,6:2,12:2}),
('TV津田',{1:5,12:4,3:3,5:2,6:2,9:2,17:2,18:2}),
('TV栗山',{1:5,12:4,9:3,7:2,16:2,17:2}),
('rie_takakura',{9:5,1:4,17:3,7:2,3:2,13:2,12:2,5:1,16:1}),
('馬券写真 3連単1・9→1・5・9・13',{1:4,9:4,5:3,13:3,3:2,7:2}),
('custard_313',{1:5,12:4,17:3,9:2,13:2,14:2}),
('takaya0530',{9:5,1:3,5:3,7:3,13:3,17:3}),
('ayumi_ty_t',{9:5,1:4,3:3,5:2,17:2,18:2}),
('01hide02',{17:5,1:4,16:2,8:2,9:2,15:2}),
('hirorinnopuripuriuma',{5:5,1:4,9:3,13:2,18:2}),
('mokosu4431',{9:5,17:5,1:2,3:2,5:2,7:2,13:2,15:2,16:2,18:2}),
('freon.jp',{12:5,9:4,13:3}),
('masahirozoe3',{9:5,1:2,13:2,3:2,6:2,17:2,12:2}),
('okinawa_psychicer',{1:4,9:4,3:3,17:3,5:3,13:3,18:2}),
('dream.k.j13511',{9:5,1:4,3:3,17:2,13:2,14:2,18:1}),
('miko20484',{17:5,15:4,1:3,9:2,6:2,13:2}),
('m.oshikawa',{9:5,1:4,3:3,5:3,7:2,12:2,13:2,17:2}),
('oshisyoa_keiba',{5:5,8:4,9:3,1:3,7:3,2:1,4:1}),
('kbsumisu4',{9:5,12:5}),
('oribe_k',{1:5,9:4,17:3,13:2,12:2,7:2,5:2}),
('jyuusyou_kousatsu',{1:5,17:4,3:4,13:4,7:2,12:2,8:2,14:2}),
('yunayunapengin',{7:5,1:4,9:2,5:2,15:2,3:1,12:1}),
('hosh1ran',{3:5,17:4,9:3,16:2,12:2,6:2}),
('kazu_jockey',{9:5,3:4,5:3,12:2,13:2}),
('nakadatoshikazu',{1:5,7:4,5:3,3:2,14:2,18:2}),
('straight_go_',{9:5,13:4,7:3,3:2,1:2,17:2,8:2,4:2,14:2}),
('3連複1-9軸の馬券',{1:4,9:4,3:2,5:2,7:2,13:2,17:2}),
('h.kazumi_74',{17:5,7:4,1:3,3:2,6:2,12:2,15:2}),
('harapekominomushi69',{7:5,1:4,5:3,12:3,9:2,6:2,3:1,17:1}),
('no1yunao',{9:5,5:4,1:3}),
('競馬セレクト',{1:5,9:4,7:3,17:2,5:2,15:2}),
('uto_chihiro',{1:5,9:5,12:3,3:2,5:2,7:2,13:2,17:2}),
('sheng_shiyou',{1:4,5:4,9:4,12:4}),
('shougen_date',{9:5,12:4,5:4,7:3,1:3,3:2,13:1,16:1,6:1}),
('uma_time_05',{9:5,7:4,3:3,5:3,1:2,6:2,11:2}),
('keisukeijyuin',{7:5,1:4,13:3,17:2,9:1,6:2,3:2}),
('masato_kino',{3:5,9:4,1:3,12:3,16:3,2:2,4:2,6:2,13:1,7:1}),
('Reinhard',{5:5,1:4,9:3,13:2,7:2,16:2,18:2}),
('noaimpact',{1:5,9:4,7:3,3:2,13:1}),
('umafree.ai',{1:5,16:4,7:3,15:2,6:2}),
('3連単1・7・9フォーメーションの方',{1:4,9:4,7:4,3:2,5:2,13:2,17:2}),
('orzfujita',{1:5,7:4,9:3,13:2}),
('kazu420312',{1:2,5:2,8:2,9:2,12:2,13:2}),
('1→12→3の方',{1:5,12:4,3:3}),
('kenichi.horse.0123',{1:5,9:4,3:2,5:2,7:2,13:2,14:2,15:2}),
('INDEX KEIBA',{1:5,9:4,7:2,15:2}),
('新聞の全頭診断の方',{1:5,9:4,7:3,5:3,3:2,13:2,12:2,17:2}),
('mao3dayo',{9:5,1:4,17:3}),
('keibayosou_zero',{1:5,9:4,12:3}),
('keiba_memo_note(朝の見直し)',{9:5,1:4,5:3,3:2,7:2,17:2,13:2,12:1}),
('nkkn324',{9:5,17:4,1:3,7:3,3:2,8:2,13:2,5:1,15:1,16:1}),


]
S=collections.Counter(); hon=collections.Counter()
for n,d in M:
    for u,v in d.items(): S[u]+=v
    hon[max(d,key=d.get)]+=1
tot=sum(S.values())
if __name__=='__main__':
    print('人数',len(M))
    for u,v in S.most_common(): print(u,v,f'{v/tot*100:.1f}%','本命',hon[u])

# ---- 執事の見立て(v2)と合議を半々(幾何平均)に混ぜ、買い目を比べる ----
import importlib.util,io,contextlib,itertools
def _load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(m)
    return m
rl=_load('rl','src/tools/keiba_hanshinjf_2026_real.py'); v2=rl.v2; H=v2.H; ix=v2.ix
win_v2=[0]*18
for o,p in v2.T.items(): win_v2[o[0]]+=p
share=[(S.get(h[0],0)+0.5)/tot for h in H]
def norm(x): s=sum(x); return [y/s for y in x]
def harv(p):
    return {o:p[o[0]]*p[o[1]]/(1-p[o[0]])*p[o[2]]/(1-p[o[0]]-p[o[1]]) for o in itertools.permutations(range(18),3)}
# 合議だけの勝率: 点数の割合を1.5乗して尖らせる(点数は3着内の評価も含み平らすぎるため)
p_tip=norm([s**1.5 for s in share])
p_mix=norm([(a*b)**0.5 for a,b in zip(win_v2,p_tip)])
T_mix=harv(p_mix); T_tip=harv(p_tip)
def fodds(h):
    k=tuple(sorted(h))
    if k in rl.F: return rl.F[k],True
    s=frozenset(ix[u] for u in h); return 0.75/v2.trim[s],False
def todds(h):
    if h in rl.S: return rl.S[h],True
    return 0.725/v2.TM[tuple(ix[u] for u in h)],False
def ev(T,fuku,tan):
    cost=sum(fuku.values())+sum(tan.values()); hit=prof=e=0; pays=[]
    for o,p in T.items():
        h=tuple(H[i][0] for i in o)
        r=fuku.get(tuple(sorted(h)),0)*fodds(h)[0]+tan.get(h,0)*todds(h)[0]
        e+=p*r
        if r>0: hit+=p; pays.append((r,p))
        if r>cost: prof+=p
    pays.sort(); acc=0; med=0
    for r,p in pays:
        acc+=p
        if acc>=hit/2: med=r; break
    return cost,hit,prof,med,e/cost
if __name__=='__main__':
    print('\n馬|合議の点|執事v2勝率|合議だけ勝率|混ぜた勝率')
    for i in sorted(range(18),key=lambda i:-p_mix[i]):
        print(f"{H[i][0]}{H[i][1]}|{S.get(H[i][0],0)}|{win_v2[i]*100:.1f}%|{p_tip[i]*100:.1f}%|{p_mix[i]*100:.1f}%")
# 合議案(12,000円): 1・9を同格、17・3を相手の筆頭に。1か9の片方が崩れた時も拾う
F2={}
for u,a in [(17,1000),(3,1000),(12,900),(13,600),(5,600),(7,1000)]: F2[tuple(sorted((1,9,u)))]=a
for u in (6,15,18,2,16,8): F2[tuple(sorted((1,9,u)))]=100
for x,y in itertools.combinations([17,3,12,13,5,7],2):
    a=300 if {x,y}=={17,3} else (200 if {x,y} in ({17,12},{3,12}) else 100)
    for ax in (1,9): F2[tuple(sorted((ax,x,y)))]=a
T2={}
for h in [(9,1,17),(1,9,17),(9,1,3),(1,9,3),(9,17,1),(1,17,9),(9,3,1),(1,3,9)]: T2[h]=200
for h in [(9,1,12),(1,9,12),(9,1,13),(1,9,13),(9,1,5),(1,9,5),(1,9,7)]: T2[h]=100
T2[(9,1,7)]=200
if __name__=='__main__':
    print('\n比べる(当たる率・黒字の率・当たり時の中央値・推定回収率)。オッズは本物が無い組は推定')
    for name,T in [('執事の見立てで測る',v2.T),('合議だけで測る',T_tip),('半々で測る',T_mix)]:
        for pn,f,t in [('今の案',rl.fuku,rl.tan),('合議案',F2,T2)]:
            c,h,pr,md,r=ev(T,f,t); print(f"{name} {pn}: 投資{c} 当たる{h*100:.1f}% 黒字{pr*100:.1f}% 中央値{int(md):,} 推定回収{r*100:.0f}%")
    est=[k for k in F2 if k not in rl.F]; print('3連複で本物のオッズが無い組',len(est),'/',len(F2))
    for k in [(1,3,17),(1,12,17),(3,9,12),(1,3,13),(5,9,13)]: print(k,'推定',round(fodds(k)[0],1),'倍')
if __name__=='__main__':
    with open('keiba_paper/2026-12-13_hanshinjf_gougi.csv','w') as f:
        f.write('plan,type,combination,amount\n')
        for k,a in sorted(F2.items(),key=lambda x:-x[1]): f.write(f"gougi,3連複,{k[0]}={k[1]}={k[2]},{a}\n")
        for k,a in T2.items(): f.write(f"gougi,3連単,{k[0]}-{k[1]}-{k[2]},{a}\n")
    # トリガミ(当たっても赤字)の確率
    for name,T in [('執事',v2.T),('合議',T_tip),('半々',T_mix)]:
        for pn,f_,t_ in [('今の案',rl.fuku,rl.tan),('合議案',F2,T2)]:
            c,h,pr,md,r=ev(T,f_,t_); print(name,pn,'トリガミ',round((h-pr)*100,1),'%')
