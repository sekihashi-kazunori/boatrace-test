"""12/27 15:25「めちゃくちゃ分かりづらい」→ 最後に出した8行(36点・15,000円)。オッズは空欄(確定払戻で精算)"""
import csv,itertools
N={1:'クロワデュノール',2:'ダノンデサイル',7:'コスモキュランダ',8:'メイショウタバル',9:'スティンガーグラス',10:'マスカレードボール',11:'レガレイラ',12:'ヘデントール',13:'ロブチェン',14:'ジュウリョクピエロ',15:'バステール',16:'ゴリアット'}
F=[([2],[1,10,13],[1,10,13],1000),([2],[1],[8,11,15,16],500),([1],[2],[8,10,11,13],500),([1],[8,10,11,13],[2],500),([8,10,11],[1,2],[1,2],300),([2],[13,14],[13,14],100)]
R=[('3連単',p,m) for a,b,c,m in F for p in itertools.product(a,b,c) if len(set(p))==3]
R+=[('3連複',tuple(sorted((1,2,x))),100) for x in(7,9,12,14,15,16)]+[('3連複',tuple(sorted((2,10,x))),100) for x in(8,11,13,15)]
assert sum(r[2] for r in R)==15000 and len({r[:2] for r in R})==len(R)==36,(sum(r[2] for r in R),len(R))
with open('keiba_paper/2026-12-27_arima_8gyo.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['plan','type','umaban','combination','amount','odds'])
    for ty,c,m in R:
        s='→' if ty=='3連単' else '='; w.writerow(['執事',ty,s.join(map(str,c)),s.join(N[x] for x in c),m,''])
