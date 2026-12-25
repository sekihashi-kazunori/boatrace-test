import itertools,json,csv,collections,re
O=dict(ダ=4.8,ロ=5.0,マ=6.7,ク=7.2,ゴ=8.5,バ=8.6,レ=10.0,ヘ=11.6,タ=13.5,ピ=18,テ=38,ス=39,フ=49,コ=53,エ=91.8,ヴ=180)
N=dict(ダ='ダノンデサイル',ロ='ロブチェン',ク='クロワデュノール',ゴ='ゴリアット',レ='レガレイラ',マ='マスカレードボール',バ='バステール',ヘ='ヘデントール',タ='メイショウタバル',テ='アドマイヤテラ',ピ='ジュウリョクピエロ',ス='スティンガーグラス',フ='ファミリータイム',コ='コスモキュランダ',エ='エコロディノス',ヴ='ヴェルテンベルク')
K=list(O)
def mk(a,g,h):
    p={k:v**-a for k,v in O.items()};z=sum(p.values());p={k:v/z for k,v in p.items()}
    q={k:v**g for k,v in p.items()};r={k:v**h for k,v in p.items()};Q=sum(q.values());S=sum(r.values())
    return lambda i,j,k:p[i]*q[j]/(Q-q[i])*r[k]/(S-r[i]-r[j])
t1=mk(1.1,.9,.8);t2=mk(1,.85,.75)
assert abs(sum(t1(*c) for c in itertools.permutations(K,3))-1)<1e-9
key=lambda c:''.join(sorted(c,key=K.index))
rnd=lambda x:round(x,1) if x<100 else round(x)
def o3t(c):return rnd(.725/t1(*c))
def o3f(c):return rnd(.75/sum(t2(*x) for x in itertools.permutations(c)))
def F(a,b,c):return [''.join(x) for x in itertools.product(a,b,c) if len(set(x))==3]
def U(a,b,c):return list(dict.fromkeys(key(x) for x in F(a,b,c)))
def T(a,b,c):return('t',f'{a}/{b}/{c}',F(a,b,c))
def Y(a,b,c):return('f',f'{a}/{b}/{c}',U(a,b,c))
def TB(s):return('t','BOX:'+s,[''.join(x) for x in itertools.permutations(s,3)])
def YB(s):return('f','BOX:'+s,[key(x) for x in itertools.combinations(s,3)])
def TP(*l):return('t','点:'+' '.join(l),list(l))
def YP(*l):return('f','点:'+' '.join(l),[key(x) for x in l])
P=[]
def add(src,day,bets,kind,note=''):P.append(dict(src=src,day=day,bets=bets,kind=kind,note=note))
# A 本人が3連単・3連複を書いている
A=lambda s,d,n,*b:add(s,d,list(b),'A',n)
A('昭和ストロング画像','12/16','',T('タゴレ','バ','ダマ'),YB('タゴレバダマ'))
A('minegishigiken','12/17','馬名の頭文字の語呂合わせ',TP('クダエ'))
A('yoshiya098','12/17','予言の投稿',TP('マダゴ'))
A('satoshi.sakanasukidesu','12/21','',TB('ダレバ'))
A('manaboon2021','12/21','',TB('タコマレ'))
m=sorted({c for x in 'バダク' for c in F('ゴ'+x,'ゴピ'+x,'ゴピ'+x) if {'ゴ','ピ',x}==set(c)},key=o3t)
A('masahikoboy1969','12/21','ピエロは2・3着だけ',('t','ゴリアット・ピエロ・もう1頭(バステール/ダノン/クロワ)の組。ピエロは1着なし',m))
A('アカウント名不明(4年連続的中と自称)','12/21','良馬場なら、の条件つき',T('ク','レゴ','レゴ'),YP('クレゴ'))
A('イラスト印(ゴリアット本命)','12/21','',T('ゴ','ピロ','ダ'),YP('ゴピダ','ゴロダ'))
A('b.lhonvte','12/22','',TP('ゴクダ'))
A('b.lhonvteへの返信','12/22','',TP('ロゴレ'))
A('racekaico','12/22','',TP('クレダ'))
A('keiba_dokugaku','12/22','',T('クレ','ロマ','ダゴ'))
A('barbara_music_camp','12/22','',T('レゴバ','レゴバダ','レゴバダ'))
A('himemiku3939','12/22','3連単はダノン1着とだけ記載。相手は3連複と同じ5頭で計算',T('ダ','クレマタロ','クレマタロ'),YB('ダクレマタロ'))
A('otokomeshikeiba','12/22','チャンピオンズCの本命が1着だった方',TP('クダタ'))
A('saigonosikyaku','12/22','',Y('ダ','タレロピマク','タレロピマク'))
A('bobu20250525','12/22','',TP('レダゴ','クダゴ','レゴダ','クゴダ','ゴレダ','ゴクダ'))
A('kamoyan1129','12/22','',TP('ゴダマ'))
A('yu_kipon2343','12/24','前日の168点から変更。各2,000円と記載',TB('レバゴ'))
A('photo__tai','12/23','',TP('マコダ','レコダ','ダコロ','ダコク','マタダ','ダタロ'),YP('ダロマ','ダクレ'))
A('rinau_ma','12/23','',Y('レバロピ','クダゴマ','クダゴマ'))
A('_yossy_y','12/23','',TP('クバダ','ピクダ'))
A('goat.5404832','12/25朝','3連複が2通り。12/23の形から枠順後に組み直し',Y('ク','マレダタバ','マレダタバ'),Y('ク','マレダ','エテフス'))
nA=len(P)
# B 印の順番つき: 3連単 ◎→2・3番手→印の全馬 / 3連複 ◎−2・3番手−印の全馬
def B(s,d,o,n='',jiku=None):
    j=o[1:3]
    P.append(dict(src=s,day=d,bets=[T(o[0],j,o[1:]),Y(o[0],j,o[1:])],kind='B',note=n,order=o))
B('全頭診断(12/12)','12/12','クダタバマロレ')
B('keiba_memo_note','12/22','ダクレマロバゴ')
B('予想オッズ画面の印','12/17','ダロゴクバ')
B('rabbit.43333176','12/21','クゴダレバフ')
B('tajusai_keiba','12/21','ゴダバレピクコタ')
B('黄金の蹄鉄','12/21','レダクマロ','追い切りの評価順')
B('mei913chichi','12/21','クダレコ')
B('uekin_','12/21','バフクピヘ')
B('yuna_l7l.o5','12/21','ダレクロ')
B('korokoro.smile','12/21','タダロクレ')
B('rim_bloody','12/21','ダロクゴレ','本人は馬連とワイドで購入')
B('higemetron','12/21','ダロクレマ')
B('yuanjijitian','12/21','ダマタクロ')
B('pomuover.2','12/21','レダクロゴマピエス')
B('blue_sea7500','12/21','クダレゴタロバ')
B('t.960808','12/21','ロクバゴ')
B('_9_kz47','12/22','クダバレロゴマ')
B('lu_keiba','12/22','クゴダレマロ')
B('現時点の予想画像','12/22','ロダコタバ')
B('or_keiba','12/22','クゴダレマバロタピ')
B('shing.takahashi','12/22','ロレダクマゴバピコ')
B('nao525525','12/22','ゴロレダス')
B('tatsuyoshinyourheart','12/22','ロゴダ')
B('netkeiba画面の印','12/22','ダレロクゴ')
B('sm_my68','12/22','ダレクマロコ')
B('egastyle','12/22','ゴクタバ','本人は馬連とワイドで購入')
B('nakaji_0923','12/22','クレダマロバゴピ')
B('keiba_yosou_kiroku','12/22','ダロク')
B('challenger_theory','12/22','レダテタ')
B('weekend_solo_trip','12/22','ダクレマロ','AIの採点順')
B('岡田牧雄','12/22','クタマダゴレ')
B('白井寿昭','12/22','ダクロバレゴピ')
B('tagaone2','12/23','クマゴレエ','ほか2頭は画面に出ておらず不明')
B('shinta__shami','12/23','クロダマゴレバタ')
B('marill_keiba','12/23','レクダロゴバマタテコ','40点満点の採点順')
B('gran3f','12/23','テダロタクエ')
B('rinao_voxy','12/23','ピレロダヘ','CGの模擬レースの着順')
B('black_cherry_keiba','12/23','クゴダロレマバピタス','本命が2頭(クロワ・ゴリアット)')
P[-1]['bets']=[T('クゴ','クゴダロ','クゴダロレマバピタス'),Y('クゴ','クゴダロ','クゴダロレマバピタス')]
B('uma_data_merideme','12/23','ダクレロマタ','AI作成とみられる順位の上位6頭')
B('松本ヒロシ','12/23','ロバレダクゴヘマ')
B('椋木宏','12/23','マダレクゴピバフロ')
B('superchab11','12/23','クダタレバマ')
B('oshihorse_channel','12/23','コダバロタピ')
B('tanjyoui0414','12/23','タダクロゴ','雨で湿った馬場の想定。上位5頭')
B('うまログ スミレ','12/23','クダレピバロ')
B('うまログ けんしろう','12/23','ダレロタクピバマ','追い切りの評価順')
B('候補の分類(名前不明)','12/23','ダクレマバ')
B('umasiru','12/23','クマタ','騎手で選んだ3頭')
# C 軸と相手 / 順番なし
def J(s,d,ax,ai,n=''):
    al=ax+ai;P.append(dict(src=s,day=d,kind='C',note=n,axis=(ax,ai),bets=[T(ax,ax,al),Y(ax,ax,al)]))
J('atbomcd2','12/23','ダクマ','バタロ')
J('las_wota','12/23','タバピ','ゴテエ')
J('ka.zuya967','12/22','クゴマ','ダロレ')
J('mimi__7775','12/21','ゴマロ','コピダバレ')
P.append(dict(src='shenerjiecheng',day='12/22',kind='C',note='軸はタバルかバステールのどちらか',axis=('タバ','クダロゴ'),bets=[T('タバ','クダロゴ','クダロゴ'),Y('タバ','クダロゴ','クダロゴ')]))
def X(s,d,h,n=''):P.append(dict(src=s,day=d,kind='D',note=n,box=h,bets=[TB(h),YB(h)]))
X('giraffe_marunouhi','12/21','テクロバダマタ')
X('mchan_bbm','12/21','ダロゴタピ','本人は3連複にクロワも加えると記載');P[-1]['bets'][1]=YB('ダロゴタピク')
X('uzura.kotsubu','12/21','クダマレ','本人は馬連BOXで購入')
X('taa_rtaa','12/22','ロクダレ')
X('jiantailangjinsen','12/23','ダゴロ','3年連続的中と自称')
X('hakunamatata8136','12/23','ダロクレ','「勝ち候補」の4頭')
B('shougai.junbi','12/24','ダクロ','想定上位3頭の優先順。前日はクロワ・バステール・マスカ')
X('march0088.neko','12/23','ダクレバ','消去データで残った4頭')
X('kusetsuyodaichimaru','12/23','ピレタエ','本人はワイドと単勝で購入')
# 12/24 10:05 追加
A('ow_kohei','12/24','',T('ク','ダレロゴ','ダレロゴ'))
A('ryou.04181225','12/24','3連複の2頭軸',Y('ダ','コ','ゴレクバ'))
A('raggapiero','12/24','AIの「予言」(遊び)と書かれた投稿',TP('ダクバ'))
B('keiba.yoso.desu','12/24','ダレクマゴロ','全頭診断のB+以上')
B('uma3j','12/24','レダタバス','調教で挙げた馬')
B('AIの暫定評価表','12/24','ダクゴレロコタ')
B('11項目分析の画像','12/24','ダレクマロコ')
B('新聞 斉藤','12/24','レクダゴロマヘスピテ','新聞の印')
B('新聞 山口大','12/24','テゴマクロレダピコ','新聞の印')
B('新聞 板津','12/24','ゴロマダレバピクエ','新聞の印')
B('新聞 綿越','12/24','ダロレクマバゴピコ','新聞の印')
B('新聞 内海','12/24','マダクレロヘバゴ','新聞の印')
# 12/24夜 枠順確定後
L0=len(P)
A('ke.3349','12/24夜','良馬場の想定。重馬場なら別の印',T('ゴク','ゴクレマ','レマ'),YB('ゴクレマ'))
A('syo18_1919','12/24夜','',TP(*[a+b for a in('クダ','ダク') for b in 'マレロタ']))
A('yaku.sandayo','12/24夜','1万円の予想',T('クダマ','クダタマレロ','クダテタマレヘロピバ'))
A('pomu.dakero','12/24夜','AIに出させた買い目。本人はこの通りには買わないと記載',T('クダ','クダマレ','クダフタマレロ'))
A('you_official31','12/24夜','ゴリアットは切るか迷っていると記載',Y('ク','ダレ','ダレバゴロ'))
A('yuna_ai.diary','12/24夜','AIの予想',Y('ダ','ク','マレタロ'))
A('osakekowai114','12/24夜','',Y('レ','クダタロゴ','クダフヴコタマロゴ'))
A('rou_rou_0221','12/24夜','',TP('マレピ','マレバ','マレゴ','マクレ'))
A('nm.amdd','12/24夜','',Y('レ','ダバヘゴスピ','ダバヘゴスピ'))
for n,o,m in [('hidesan','クダロレタピテ',''),('straight_go_','ダロクマレピバ',''),('public_dining_room_kansai','ダレクマロバタ',''),('suepon_yuno','レゴマクピ',''),('blossom.art.music','ダクマレゴタ',''),('ほか印11レースで単勝回収220.9%と自称','ダレクマロコ',''),('akihitox_777','クゴマレエバヘフタ',''),('murakami_takasi','ダクゴマバ',''),('sudo_pear_luna','ダロクゴバマピ','本人は買わない参考予想'),('ohken37','マダバタレコ','AIの予想'),('iccyan49','タクダバフテレロ',''),('kaerusankeiba','クダロマレタゴ','AIの試算の勝率順'),('brkeyj','クダマバレタヴ','')]:B(n,'12/24夜',o,m)
L1=len(P)
# 12/25朝 枠順確定後
Q='12/25朝'
A('yuthegodman38',Q,'',Y('ダ','クマレロ','クマレロ'))
A('hakodatedragon',Q,'ほかに単勝・複勝',Y('ダロ','クタスマピバ','クコタスマレゴ'))
A('kota_goma_keiba',Q,'最終版と記載。本命枠10点と穴狙い枠10点',TP(*'ダロク ダロレ ダクロ ダレロ ロダク クダロ レダロ ロクレ ダスレ ダロヘ ロピダ ダピロ ロピス ダロゴ ゴダロ ダゴク タダロ ダコロ バロダ ロヘダ'.split()))
A('shantianxiongda35',Q,'5頭BOX',TB('クダマレロ'),YB('クダマレロ'))
A('mori_a_syura',Q,'AIの予想',T('ダ','タロ','クタマレロゴ'),YP(*'ダタロ ダタマ ダタク ダマロ クダロ ダロゴ ダレロ ダマゴ'.split()))
A('_xomchipu',Q,'',TP('マレピ','マレバ','マレゴ'))
A('yu_yu.165',Q,'3頭BOXが6組',*[TB(x) for x in 'フスマ エコス ヴロバ ダスロ ヴヘゴ クマロ'.split()])
A('noah_the_keisuke',Q,'5,000円の例',TP('ダクレ'),YP('ダクレ'))
A('horiuchi_hiroki',Q,'',TP('ロダク','ロダレ'))
A('horiuchi_hirokiのAI(SASUKE)',Q,'AIの予想',TP('ダロク','ダロレ'))
A('miky_kuro_has',Q,'2着欄の14番は書き方からの読み取り',T('レピ','クダフピ','クダフ'),TP('フレク','フレピ'))
add('h.kazumi_74',Q,[T('レダマ','レダマバクゴロヘス','レダマバクゴロヘスコ'),Y('レダマ','レダマバクゴロヘス','レダマバクゴロヘスコ')],'C','「本命級・2着まで・3着まで」の区分から')
add('metameta_mon2',Q,[TB('ダレロ'),YB('ダレロ')],'D','')
for n,o,m in [('maaasa.9603','ダマロクスレバゴコタ',''),('toooriii____1812','ゴマバクダレヘロフ',''),('go_ri_ra_','バレダマフク','土曜の馬場を見て決めると記載'),('yukitosakurach','レクダタマロバゴコス',''),('krnkrnkrnkrna','クレロテコ','本命は1と11の2頭'),('hawk.6149050','クロマダレヘゴバ','本命候補と対抗のあとは能力の点数順'),('勝率推定BEST5の画像','レダマクテバロタ','推定の勝率順'),('myimyi0708','ダロクマレバゴコ',''),('ragdolllove32','レクバゴエフ','良馬場の想定'),('aviyasubeatle','クダタマレテヘバ',''),('keibastat','ダクレマロ','予想着順'),('kimushin775','ダクレフロヴコバス',''),('ts1_2_0_6','クピダレロコ','')]:B(n,Q,o,m)
for n,o,m in [('週刊Gallop 和田稔夫','レダマゴクコピバロ','枠順の前の印'),('shigahayato','クダバレゴ','枠順の前の印'),('うまログ you','クテゴダバマタレロ','血統の評価。枠順の前'),('安田隆行 調教評価','レロダゴク','調教の点数順'),('umaak16730','レダマクロピバ','調教の評価順')]:B(n,'12/24',o,m)
# 12/25昼
Q='12/25昼'
A('meechan_free_ai',Q,'AIの予想。ほかに単勝・馬連',Y('ダ','クマレヘロゴ','クマレヘロゴ'))
A('genba_papa.life',Q,'2頭軸が2組。ほかにワイド',YP(*'ダレク ダレゴ ダレロ ダレピ ロピク ロピゴ ロピダ ロピレ'.split()))
A('hnppekiss',Q,'',TP('ダクロ','ダロク'),YP('ダクロ'))
A('toru0305',Q,'ほかに馬連・ワイド',Y('ピ','ダマヴコタ','ダマヴコタ'))
A('ryo.k_707',Q,'AIの予想',TP('ダクレ'))
A('dai32160424',Q,'3連単はダノン軸のマルチ。ほかに単勝',('t','1頭軸マルチ(軸はダノンデサイル)',[c for c in F('ダクタレロ','ダクタレロ','ダクタレロ') if 'ダ' in c]),Y('ダ','クタレロ','クタレロ'))
A('asami_iijima_sashimura',Q,'手書きのメモ',TP(*'クエコ エコレ ダテレ タレダ タダク ダタク レダク マバゴ'.split()))
A('tehno_police',Q,'3連単12点と3連複13点',TP(*'ダレク ダクレ レダク クダレ ダレロ ダクロ レダロ クダロ ダレバ レダバ ロダレ タクダ'.split()),YP(*'ダクレ ダレロ ダクロ クレロ ダタレ ダクタ ダマレ ダレバ ダコレ ダレピ クタバ ダテロ タレバ'.split()))
A('naokihirano_hiranofarm',Q,'2点で合計10,000円と記載',TP('クダレ','クレダ'))
A('ChatGPTの3万円の買い目',Q,'AIの予想。3連複28点',Y('ダ','クマレロスゴバピ','クマレロスゴバピ'))
add('cyi127',Q,[TB('ダタマレロ'),YB('ダタマレロ')],'D','3連複の5頭BOX')
add('loto_nbex',Q,[TB('ダロタ'),YB('ダロタ')],'D','枠順抽選の順番')
for n,o,m in [('motoyan_daiki1122','レダバタフマロ',''),('__._innocent_.__','ダクマバレ',''),('meechan_free_aiの相手(ゼノ)','ダクレマバ','AIの予想'),('meechan_free_aiの相手(アウル)','ダレクマロゴタピ','AIの予想'),('kyuutarohy','クマダゴロテエヴタ',''),('aibou_news_works','ダクタレマロ','着順予想'),('aibou_news_worksのChatGPT','ダクタコレマテ','AIの予想'),('aibou_news_worksのMuse','ダマレタクロ','AIの予想'),('makahanarye','レクダタマゴバ',''),('全頭診断の点数(katukon66の投稿)','クマレゴダロタ','点数順。出演2人の本命は10と1'),('aqua_nekoichi','レマダスバヘクゴ','AIの予想'),('keepkou','ダレヘコタスバ','')]:B(n,Q,o,m)
# 12/25夕 (15時台のスクショ)
def MU(x,o):return('t','1頭軸マルチ(軸は'+N[x]+')',[c for c in F(x+o,x+o,x+o) if x in c])
A('7t.k7',Q,'ほかに複勝・単勝・ワイド',Y('ダ','クレバゴマタ','クレバゴマタ'))
B('予想オッズ画面の印(枠順前・本命2頭)','12/24','クレバダロマゴピ','本命はクロワとレガの2頭')
A('da_shima99',Q,'',T('レ','ロバ','クダ'))
A('md.cr.jra_0214',Q,'1頭軸マルチが2組。ほかに枠連',MU('ク','スマレヘゴ'),MU('ダ','コタロピバ'))
A('keep_smiling_aichi',Q,'最終確定と記載。2組目は本人の点数表記と合わず、書き方どおりに全部入れた',YB('クマレロ'),('f','クロワ・マスカ・レガ・ロブから2頭と、ダノンかゴリアット',[key(x+y+z) for x,y in itertools.combinations('クマレロ',2) for z in 'ダゴ']))
A('syomi1315',Q,'',TP('ダロタ'))
A('papa_keiba1105',Q,'1万円の案。ほかに馬単・馬連・ワイド',T('ダマ','ダマコスバ','ダマクレロ'),T('ダマ','ピ','ロ'),('f','ダノンとマスカの2頭軸と、もう1つの組み合わせ',list(dict.fromkeys([key('ダマ'+x) for x in 'クエコスレロピバ']+U('ダマ','コスバ','レロ')))))
A('馬場とペース別の着順予想(画像6枚)',Q,'馬場3通り×ペース2通りの1〜3着',TP('レタダ','レダバ','レバダ','ダバレ','タダバ'))
add('djflavor65',Q,[T('ダマレ','ダマレ','ダマレタクロゴ'),Y('ダマレ','ダマレ','ダマレタクロゴ')],'C','')
add('live.lifechan',Q,[T('マレ','エフロバ','エフロバクダ'),Y('マレ','エフロバ','エフロバクダ')],'C','馬場しだいで変えると記載')
for n,o,m in [('r.vm.joseのAI','レクバ','AIの予想'),('sunday_keiba_j','ダレバピヘマコ','')]:B(n,Q,o,m)
# 本人が片方の券種しか書いていない時は、もう片方を換算して足す
for p in P:
    if p['kind']!='A':continue
    ks={b[0] for b in p['bets']}
    if ks=={'t'}:
        c=sorted({key(x) for b in p['bets'] for x in b[2]},key=o3f);p['bets'].append(('f','上の3連単と同じ3頭の組',c,1))
    if ks=={'f'}:
        p['bets'].append({'you_official31':T('ク','ダレ','ダレバゴロ')+(1,),'yuna_ai.diary':T('ダク','ダク','マレタロ')+(1,),'osakekowai114':T('レ','クダタロゴ','クダフヴコタマロゴ')+(1,),'nm.amdd':T('レ','ダバヘゴスピ','ダバヘゴスピ')+(1,),
          'saigonosikyaku':T('ダ','タレロピマク','タレロピマク')+(1,),
          'rinau_ma':T('レバロピ','クダゴマ','クダゴマ')+(1,),
          'ryou.04181225':T('ダコ','ダコ','ゴレクバ')+(1,),'goat.5404832':T('ク','マレダ','マレダタバエテフス')+(1,),'ChatGPTの3万円の買い目':T('ダ','クマレロスゴバピ','クマレロスゴバピ')+(1,),'7t.k7':T('ダ','クレバゴマタ','クレバゴマタ')+(1,),'keep_smiling_aichi':T('クマレロ','クマレロ','クマレロダゴ')+(1,),'meechan_free_ai':T('ダ','クマレヘロゴ','クマレヘロゴ')+(1,),'genba_papa.life':T('ピ','ダレ','ダレロクゴ')+(1,),'toru0305':T('ピ','ダマ','ダマヴコタ')+(1,),'yuthegodman38':T('ダ','クマレロ','クマレロ')+(1,),'hakodatedragon':T('ダロ','クタスマピバ','クコタスマレゴ')+(1,)}[p['src']])
    p['bets'].sort(key=lambda b:b[0]!='t')
# 検査
for i,p in enumerate(P,1):
    p['no']=i
    for b in p['bets']:
        assert len(b[2])==len(set(b[2]))>0 and all(len(set(c))==3 and set(c)<=set(K) for c in b[2]),(p['src'],b)
assert len({p['src'] for p in P})==len(P)
c3=collections.Counter();c1=collections.Counter();heads=collections.Counter();inn=collections.Counter()
for p in P:
    f=set();t=set()
    for b in p['bets']:(t if b[0]=='t' else f).update(b[2])
    f|=set() 
    for c in f|{key(x) for x in t}:c3[c]+=1
    for c in t:c1[c]+=1
    for h in {c[0] for c in t}:heads[h]+=1
    for h in {x for c in f|t for x in c}:inn[h]+=1
if __name__=='__main__':
    q=[p for p in P if p['day'] in('12/24夜','12/25朝','12/25昼')];h=collections.Counter();n3=collections.Counter()
    for p in q:
        for x in {c[0] for b in p['bets'] if b[0]=='t' for c in b[2]}:h[x]+=1
        for x in {y for b in p['bets'] for c in b[2] for y in c}:n3[x]+=1
    print('枠順後',len(q),h.most_common(),n3.most_common())
    print(len(P),nA,collections.Counter(p['kind'] for p in P),sum(len(b[2]) for p in P for b in p['bets']))
    print('3複',[(c,n,o3f(c)) for c,n in c3.most_common(16)]);print('3単',[(c,n,o3t(c)) for c,n in c1.most_common(20)])
    print('頭',heads.most_common());print('入',inn.most_common())
    def mine(p,t):
        return sum(len(b[2]) for b in p['bets'] if b[0]==t)
    for p in P[:nA]:
        print(p['no'],p['src'],[(b[0],b[1][:30],len(b[2]),min(map(o3t if b[0]=='t' else o3f,b[2])),max(map(o3t if b[0]=='t' else o3f,b[2]))) for b in p['bets']])
    json.dump(dict(N=N,O=O,A=nA,
      t={''.join(c):o3t(c) for c in itertools.permutations(K,3)},f={''.join(c):o3f(c) for c in itertools.combinations(K,3)},
      top3=c3.most_common(12),top1=[x for x in c1.most_common(12)],
      P=[dict(no=p['no'],day=p['day'],k=p['kind'],note=p['note'],o=p.get('order',''),b=[[b[0],b[1],b[2],len(b)>3] for b in p['bets']]) for p in P]),open('d.json','w'),ensure_ascii=False,separators=(',',':'))
    with open('yosou.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('no,予想家,日付,区分,券種,形,組み合わせ,見込みオッズ'.split(','))
        for p in P:
            for b in p['bets']:
                for c in b[2]:w.writerow([p['no'],p['src'],p['day'],('執事が換算' if len(b)>3 else '')or dict(A='本人の買い目',B='印から執事が組んだ',C='軸と相手から執事が組んだ',D='頭数からBOX')[p['kind']],'3連単' if b[0]=='t' else '3連複',b[1],('→' if b[0]=='t' else '-').join(N[x] for x in c),(o3t if b[0]=='t' else o3f)(c)])
