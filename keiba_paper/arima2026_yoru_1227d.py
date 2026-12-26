"""12/27 07:45 稍重以上の案だけ変更: 16ゴリアット(道悪で好成績)の2・3着を600円分足し、道悪4戦とも4着以下の11レガレイラを2着・3着に置く600円分を外す。良の案は_1227cと同じ"""
import csv,sys,shutil
sys.path.insert(0,'keiba_paper')
from arima2026_yoru_1227c import rd,rep
P='keiba_paper/2026-12-27_arima_yoru_%s_1227%s.csv'
N={1:'クロワデュノール',2:'ダノンデサイル',7:'コスモキュランダ',8:'メイショウタバル',9:'スティンガーグラス',10:'マスカレードボール',11:'レガレイラ',12:'ヘデントール',13:'ロブチェン',14:'ジュウリョクピエロ',15:'バステール',16:'ゴリアット'}
shutil.copy(P%('ryo','c'),P%('ryo','d'))
t,f=rd('yayaomo','1227c'); rep('前',t,f)
for c in((2,10,11),(2,11,10),(10,2,11),(10,11,2)): del t[c]
for c,o in{(1,2,16):179.8,(1,16,2):189.0,(2,10,16):320.3,(2,16,10):423.5}.items(): assert c not in t; t[c]=[100,o]
for c in((2,1,16),(2,16,1)): t[c][0]+=100
rep('後',t,f)
with open(P%('yayaomo','d'),'w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for d,ty,s in((t,'3連単','→'),(f,'3連複','=')):
        for c,(a,o) in d.items(): w.writerow(['執事',ty,s.join(map(str,c)),s.join(N[x] for x in c),a,o])
pay=lambda c:t[c][0]*t[c][1]+(f[tuple(sorted(c))][0]*f[tuple(sorted(c))][1] if tuple(sorted(c)) in f else 0)
for c in t:
    if 16 in c: print(c,t[c],round(pay(c)))
