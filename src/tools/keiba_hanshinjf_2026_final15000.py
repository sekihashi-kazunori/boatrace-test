"""2026-12-13 阪神JF 本番 15,000円(12/13 ご主人様「夢入れて15000で！」)
= 今の案12,000円 + 夢枠1,200円 + スクショ合議の要点1,800円(1-7-9の押さえ・3の着順・1-3-17)
オッズ: 3連複は 12/13 2:16 の本物(無い組は推定)、3連単1着1は2:16・1着9は12/12 21:36、無い組は推定"""
import importlib.util,io,contextlib,csv
s=importlib.util.spec_from_file_location('tp','src/tools/keiba_hanshinjf_2026_tipsters.py'); tp=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(tp)
rl=tp.rl; v2=tp.v2
raw="""010317:103.6 010312:95.4 011217:67.9 010313:119.9 010305:124.3 010307:67.0 011213:115.4 010512:97.1 010712:52.4 010513:147.9 010713:82.7 010507:69.3 011317:121.3 010517:100.9 010717:52.6 030912:70.2 030913:85.6 030509:82.4 030709:56.1 091213:90.1 050912:74.3 070912:52.5 050913:100.0 070913:63.5 050709:54.6 010309:19.6 010709:12.5 010912:19.2 010913:24.0 010509:21.8 010917:18.2 030917:63.4 091217:55.5 091317:84.1 050917:73.1 070917:48.9 010609:78.7 010915:54.6 010918:115.0 010209:183.3 010916:68.5 010809:95.9"""
for t in raw.split():
    k,v=t.split(':'); rl.F[(int(k[:2]),int(k[2:4]),int(k[4:]))]=float(v)
rl.S.update({(1,9,17):51.2,(1,9,3):53.1,(1,17,9):101.0,(1,3,9):99.6,(1,9,12):58.0,(1,9,13):68.7,(1,9,5):62.0,(1,9,7):35.7})
fuku=dict(rl.fuku); tan=dict(rl.tan)
for r in csv.DictReader(open('keiba_paper/2026-12-13_hanshinjf_yume.csv')):
    k=tuple(int(x) for x in r['combination'].replace('=','-').split('-'))
    if r['type']=='3連複': fuku[tuple(sorted(k))]=fuku.get(tuple(sorted(k)),0)+int(r['amount'])
    else: tan[k]=tan.get(k,0)+int(r['amount'])
add_f={(1,7,9):1200,(1,3,17):300,(1,3,12):200,(7,9,17):100,(1,9,15):100,(1,9,16):100}  # 12/13 ご主人様「ガミらない？」→ トリガミの組を15,000円以上に
add_t={(1,3,9):200,(9,3,1):200}
for k,a in add_f.items(): fuku[k]=fuku.get(k,0)+a
for k,a in add_t.items(): tan[k]=tan.get(k,0)+a
# 財源: 3連複で15,000円以上戻る 9→1→2・6・15・16・18 と、1→13→17 を外す
for k in [(9,1,2),(9,1,6),(9,1,15),(9,1,16),(9,1,18),(1,13,17)]: tan.pop(k)
if __name__=='__main__':
    for name,T in [('執事の見立て',v2.T),('32人の合議',tp.T_tip),('半々',tp.T_mix)]:
        c,h,pr,md,r=tp.ev(T,fuku,tan); print(f"{name}: 投資{c} 当たる{h*100:.1f}% 黒字{pr*100:.1f}% トリガミ{(h-pr)*100:.1f}% 中央値{int(md):,} 推定回収{r*100:.0f}%")
    with open('keiba_paper/2026-12-13_hanshinjf_real15000.csv','w') as f:
        f.write('plan,type,combination,amount\n')
        for k,a in sorted(fuku.items(),key=lambda x:-x[1]): f.write(f"real15000,3連複,{k[0]}={k[1]}={k[2]},{a}\n")
        for k,a in sorted(tan.items(),key=lambda x:-x[1]): f.write(f"real15000,3連単,{k[0]}-{k[1]}-{k[2]},{a}\n")
    for h in [(1,7,9),(1,9,7),(9,1,7),(7,1,9),(1,3,17),(1,9,17),(9,1,17),(1,3,9),(9,3,1),(17,3,12),(3,9,17)]:
        f_=fuku.get(tuple(sorted(h)),0)*tp.fodds(tuple(sorted(h)))[0] if tuple(sorted(h)) not in rl.F else fuku.get(tuple(sorted(h)),0)*rl.F[tuple(sorted(h))]
        t_=tan.get(h,0)*(rl.S[h] if h in rl.S else tp.todds(h)[0])
        print(h,'払戻',int(f_+t_))
