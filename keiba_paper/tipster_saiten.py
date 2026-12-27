"""予想家の採点(2026-12-27 ご主人様「お前の仕事は的中率の高い予想屋を探して、予想出す事だな！」)
送っていただいたスクショ由来の tipsters.csv だけで数える。◎の1着・3着内と、3着以内の3頭を印や相手に全部入れていたか。後から投稿した印は除く"""
import csv,re,collections
RES={('2026-11-29','ジャパンC'):['オンブズマン','カランダガン','ダノンデサイル'],
('2026-12-06','チャンピオンズC'):['ミッキーファイト','ウィルソンテソーロ','パイロマンサー'],
('2026-12-13','阪神JF'):['ジーティーマイカ','シルバーウィル','プルヴィナル'],
('2026-12-27','有馬記念'):['クロワデュノール','バステール','ダノンデサイル']}
SH={'クロワデュノール':'クロワ','バステール':'バス','ダノンデサイル':'ダノン','ウィルソンテソーロ':'ウィルソン','パイロマンサー':'パイロ','ミッキーファイト':'ミッキー','シルバーウィル':'シルバーウ','ジーティーマイカ':'ジーティー','プルヴィナル':'プルヴィ'}
R=list(csv.reader(open('keiba_paper/tipsters.csv')))[1:]
D=collections.defaultdict(list); base=collections.defaultdict(lambda:[0,0,0,0])
for r in R:
    k=(r[0],r[1])
    if k not in RES or '過去の印' in r[2]: continue
    w=RES[k]; h=r[3].strip(); 
    if not h: continue
    aite=r[3]+' '+r[4]; pos=next((i+1 for i,x in enumerate(w) if x in h),0)
    allin=all((x in aite) or (SH.get(x,x) in aite) for x in w)
    D[r[2]].append((r[1],h,pos,allin)); b=base[r[1]]; b[0]+=1; b[1]+=pos==1; b[2]+=pos>0; b[3]+=allin
for k,b in base.items(): print(k,'本命のある予想',b[0],'◎1着',b[1],'%.0f%%'%(100*b[1]/b[0]),'◎3着内',b[2],'%.0f%%'%(100*b[2]/b[0]),'3頭全部',b[3])
print('--- 2レース以上')
for n,v in sorted(D.items(),key=lambda x:(-len({a[0] for a in x[1]}),-sum(a[2]>0 for a in x[1]))):
    if len({a[0] for a in v})>1: print(n,'3着内 %d/%d 1着 %d'%(sum(a[2]>0 for a in v),len(v),sum(a[2]==1 for a in v)),v)
print('--- 3頭全部入り')
for n,v in D.items():
    for a in v:
        if a[3]: print(a[0],n,a[1],a[2])
