"""12/28 22:47 ご主人様「3連単3連複、夢、宝くじ15000円で！」 東京大賞典15,000円。
オッズは netkeiba 3連単人気順(rank=2の頁、更新時刻の表示なし)、3連複は12/28 19:17の保存版。[ ]は推定"""
import csv,itertools
T={k:float(v) for k,v in (x.split(':') for x in '5-8-11:9.4 5-11-8:11.9 8-5-11:15.4 11-5-8:23 8-11-5:37.4 11-8-5:43 5-8-14:26 5-8-3:27 5-8-6:38.3 5-11-3:39.7 5-11-14:56.9 5-11-6:85.7 8-5-14:56.9 8-5-3:61.3 8-5-6:82.7 11-5-14:128.8 11-5-3:154.2 11-5-6:201.2 3-5-8:198.2 3-8-5:243.8 3-11-8:310.5 3-8-11:352.4 11-3-5:324.4'.split())}
F={'5-7-8':21.3,'5-8-12':28.2,'5-8-14':11.2,'5-7-11':31.9,'5-11-12':60.5,'5-11-14':23.5,'3-6-14':185.1}
W={1:174.8,2:228.6,3:27.6,4:213.1,5:1.5,6:22.1,7:28.2,8:5,9:212.3,10:220.6,11:6,12:25.5,13:218,14:16.3,15:241.3}
s=sum(1/v for v in W.values());P={u:1/v/s for u,v in W.items()}
est=lambda a,b,c:round(.725/(P[a]*P[b]/(1-P[a])*P[c]/(1-P[a]-P[b])))
L=[('3連単','5','8 11','8 11',1800),('3連単','8','5 11','5 11',1200),('3連単','11','5 8','5 8',800),('3連単','5','8 11','3 6 14',700),('3連単','8 11','5','3 6 14',300),('3連複','5','8 11','7 12 14',100),('3連単・夢','3','5 8 11','5 8 11',100),('3連単・宝くじ','14','3','6',100),('3連複・宝くじ','14','3','6',100)]
out=[];tot=0;hit={};seen=set()
for n,a,b,c,y in L:
    r=[]
    for t in itertools.product(a.split(),b.split(),c.split()):
        if len(set(t))<3: continue
        if '3連複' in n: k='-'.join(sorted(t,key=int));o=F[k];q=.75/o;e=''
        else:
            k='-'.join(t);o=T.get(k);e=''
            if o is None:o=est(*map(int,t));e='推定'
            q=.725/o
        assert (n[:3],k) not in seen;seen.add((n[:3],k));r.append((k,o,e,q))
    m=y*len(r);tot+=m;out.append([n,a,b,c,y,len(r),m,min(x[1] for x in r),max(x[1] for x in r),round(y*min(x[1] for x in r)),round(y*max(x[1] for x in r)),round(100*sum(x[3] for x in r),2),' '.join(x[0] for x in r if x[2])]);print(out[-1])
print('合計',tot,'点',sum(x[5] for x in out),'3連単5行',round(sum(x[11] for x in out[:5]),1))
w=csv.writer(open('keiba_paper/2026-12-29_tokyodaishoten_15000.csv','w',newline=''));w.writerow('券種 1着 2着 3着 各円 点 計 最低倍率 最高倍率 最低払戻 最高払戻 的中率% 推定の目'.split());w.writerows(out)
