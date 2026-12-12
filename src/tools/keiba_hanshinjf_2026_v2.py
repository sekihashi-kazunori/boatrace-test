"""2026-12-13 阪神JF 執事の見立て v2(12/12 ご主人様「明日のG1の予想にチカラ入れよう！」)
12/12 午後: ご主人様のスクショ(予想家9人・追い切り評価・消しデータ)で 3・6・7・12・13・18 の倍率を見直し、②の2着を 1・17・13 に
土台: netkeiba 前日単勝オッズ(2026-12-12 11:46)。各馬の個別データ(近走内容・距離経験・上がり・脚質・
間隔・騎手・調教評価)で倍率を付けるハイブリッド。倍率は執事の判断で、過去データでの検証はしていない(紙上)。"""
import itertools, collections
# 馬番, 馬名, 前日単勝, 倍率, 理由
H=[(1,'ジーティーマイカ',2.5,0.95,'2戦2勝・中京2歳S 上がり33.0で差し切り。ただ1600は初・3か月半ぶり'),
(2,'ラプチュラス',87.9,1.05,'赤松賞(東京1600)0.1差。1600を2戦経験・先行できる'),
(3,'ローズサルーテ',14.0,0.95,'アルテミスS 2着(11番手から上がり34.1)。ただ前走10番人気以下はこのレース0-0-0-12(予想家の消しデータ)、稍重に恵まれた見方も'),
(4,'タンタフェリチア',92.0,1.00,'東京1600 未勝利勝ち'),
(5,'シルバーウィル',17.0,0.95,'逃げて2戦2勝(サフラン賞で12に0.2差)。G1の逃げは厳しく、武豊→浜中に乗り替わり'),
(6,'レイクイーン',45.8,0.95,'逃げて未勝利勝ち・阪神外回り1600の経験あり。420kgと小柄(前走阪神&439kg以下は0-0-0-24の消しデータに近い)'),
(7,'ルークウォーム',7.7,0.85,'逃げて2戦2勝(ダリア賞)だが1400まで・4か月ぶり・関東からの輸送。逃げ馬は過去10年1-0-0-9。追い切りは抜群の評価'),
(8,'イモージェン',66.3,0.85,'ファンタジーS 0.4差。1400まで。調教C(多少良化)'),
(9,'プルヴィナル',3.6,1.15,'アルテミスS 1着・新馬1800勝ち。距離の不安なし・ルメール'),
(10,'タプティ',200.0,0.80,'アルテミス0.8差・白菊賞1.0差と力負け。調教C'),
(11,'サルーミアモール',117.0,0.95,'1400の未勝利をハナ差勝ち'),
(12,'リサナウト',17.5,1.05,'サフラン賞2着は最速上がりで0.2差(ルメール談: 力み過ぎ)・新馬1800勝ち。追い切り良化。坂井'),
(13,'フェリチタ',17.6,1.00,'函館2歳S勝ち・ファンタジーS同タイム2着(上がり33.7)。陣営「1200じゃ忙しい」で延長はプラス、ただマイルは未知。追い切り良化'),
(14,'コスモハナミズキ',82.3,0.80,'札幌2歳S 1.0差・3か月半ぶり。調教C'),
(15,'ラムラベイ',43.0,0.95,'2戦2勝(りんどう賞)だが1400まで'),
(16,'ビップヴィーナス',49.1,1.00,'紫菊賞(2000m)0.0差。スタミナはあるがマイルの速さは未知数'),
(17,'シティオブドリーム',16.0,1.15,'野路菊S(阪神外回り1600)上がり32.8・アルテミスS 0.4差。同じ舞台の経験と末脚・横山典'),
(18,'ワンダフルワールド',57.8,0.85,'新馬1戦のみ(上がり33.1)・初の右回り。4月生まれ&美浦は0-0-0-11(予想家の消しデータ)')]
N=len(H); BETA=0.85  # 2歳牝馬G1は荒れやすいので少し平らに
def probs(use_mult):
    q=[(0.8/h[2])*(h[3] if use_mult else 1) for h in H]; q=[x**(BETA if use_mult else 1) for x in q]; s=sum(q); return [x/s for x in q]
def harv(p,o):
    a,b,c=o; return p[a]*p[b]/(1-p[a])*p[c]/(1-p[a]-p[b])
P=probs(True); M=probs(False)
T={o:harv(P,o) for o in itertools.permutations(range(N),3)}; TM={o:harv(M,o) for o in T}
win=collections.Counter(); t3=collections.Counter()
for o,x in T.items():
    win[o[0]]+=x
    for i in o: t3[i]+=x
t3m=collections.Counter()
for o,x in TM.items():
    for i in o: t3m[i]+=x
print('馬|単勝|倍率|執事勝率|執事3着内|オッズだけ3着内')
for i in sorted(range(N),key=lambda i:-win[i]):
    print(f"{H[i][0]}{H[i][1]}|{H[i][2]}|{H[i][3]}|{win[i]*100:.1f}%|{t3[i]*100:.1f}%|{t3m[i]*100:.1f}%")
ix={h[0]:i for i,h in enumerate(H)}
tri=collections.Counter(); trim=collections.Counter()
for o,x in T.items(): tri[frozenset(o)]+=x
for o,x in TM.items(): trim[frozenset(o)]+=x
def ev_tan(lst):
    p=sum(T[tuple(ix[u] for u in o)] for o in lst)
    pays=sorted(0.725/TM[tuple(ix[u] for u in o)]*100 for o in lst)
    e=sum(T[tuple(ix[u] for u in o)]*0.725/TM[tuple(ix[u] for u in o)]*100 for o in lst)
    return len(lst),round(p*100,1),round(e/(len(lst)*100)*100,1),int(pays[len(pays)//2])
def ev_fuku(lst):
    p=sum(tri[frozenset(ix[u] for u in s)] for s in lst)
    e=sum(tri[frozenset(ix[u] for u in s)]*0.75/trim[frozenset(ix[u] for u in s)]*100 for s in lst)
    pays=sorted(0.75/trim[frozenset(ix[u] for u in s)]*100 for s in lst)
    return len(lst),round(p*100,1),round(e/(len(lst)*100)*100,1),int(pays[len(pays)//2])
form=lambda a,b,c:[o for o in itertools.product(a,b,c) if len(set(o))==3]
WIDE=[3,17,12,5,13,7,2,16,6,15,18,4]
plans={
 'A 3連単 1着9,1→2着9,1,17,3→3着広く':form([9,1],[9,1,17,3],[9,1,17,3]+[x for x in WIDE if x not in(3,17)]),
 'B 3連単 1着9→2着1,17,3,12→3着広く':form([9],[1,17,3,12],[1,17,3,12]+[x for x in WIDE if x not in(3,17,12)]),
}
for k,v in plans.items(): print(k,'点数,的中%,推定回収%,中央値払戻',ev_tan(v))
fk={
 'C 3連複 9軸-相手1,17,3,12,5,13,7 (7頭BOX相手)':[ (9,a,b) for a,b in itertools.combinations([1,17,3,12,5,13,7],2)],
 'D 3連複 1-9軸 流し':[(1,9,u) for u in WIDE],
 'E 3連複 9-17軸 流し':[(9,17,u) for u in [1,3,12,5,13,7,2,16,6,15]],
}
for k,v in fk.items(): print(k,ev_fuku(v))
print('3連複 上位12')
for s,x in tri.most_common(12):
    print('-'.join(str(H[i][0]) for i in sorted(s,key=lambda i:H[i][0])),f"{x*100:.2f}% 推定{0.75/trim[s]*100:,.0f}円 期待{x*0.75/trim[s]:.2f}")
print('--- 提案 ---')
R1=[3,17,12,5,13,15,6,16,18,2]          # 7は外す
p1=[(1,9,u) for u in R1]
p2=form([9],[1,17,13],[1,17,13,3,12,5,7,15,6,16,18,2])
p3=[(9,17,u) for u in [1,3,12,5,13,15,6,16,18,2]]
p4=form([1],[9,17,3],[9,17,3,12,5,13,7,15,6,16,18,2])
print('① 3連複 1-9軸 7抜き',ev_fuku(p1))
print('② 3連単 9→1,17,13→広く',ev_tan(p2))
print('④ 3連単 1→9,17,3→広く',ev_tan(p4))
print('③ 3連複 9-17軸',ev_fuku(p3))
# 合算 的中確率(どれか当たる)
def hit_any(o):
    s=set(o); r=False
    if {1,9}<=s and (s-{1,9}).pop() in R1: r=True
    if {9,17}<=s and (s-{9,17}).pop() in [1,3,12,5,13,15,6,16,18,2]: r=True
    if o[0]==9 and o[1] in(1,17,13): r=True
    if o[0]==1 and o[1] in(9,17,3): r=True
    return r
tot=sum(x for o,x in T.items() if hit_any(tuple(H[i][0] for i in o)))
print('どれか当たる',round(tot*100,1))
print('1-9が両方3着内',round(sum(x for s,x in tri.items() if ix[1] in s and ix[9] in s)*100,1),'7抜きで',round(sum(tri[frozenset({ix[1],ix[9],ix[u]})] for u in R1)*100,1))
with open('keiba_paper/2026-12-13_hanshinjf_v2.csv','w') as f:
    f.write('plan,type,combination,amount\n')
    for o in p1: a=sorted(o); f.write(f"v2_fuku19,3連複,{a[0]}={a[1]}={a[2]},100\n")
    for o in p2: f.write(f"v2_tan9,3連単,{o[0]}-{o[1]}-{o[2]},100\n")
    for o in p3: a=sorted(o); f.write(f"v2_fuku917,3連複,{a[0]}={a[1]}={a[2]},100\n")
