import csv,re
from playwright.sync_api import sync_playwright
D='/home/claude/boatrace-test/keiba_paper/2026-12-27_arima_yoru_%s_1227d.csv'
S={1:'クロワデュノール',2:'ダノンデサイル',7:'コスモキュランダ',8:'メイショウタバル',9:'スティンガーグラス',10:'マスカレードボール',11:'レガレイラ',12:'ヘデントール',13:'ロブチェン',14:'ジュウリョクピエロ',15:'バステール',16:'ゴリアット'}
W={1:1,2:1,7:4,8:4,9:5,10:5,11:6,12:6,13:7,14:7,15:8,16:8}
C={1:('#fff','#111'),4:('#2456b8','#fff'),5:('#f4cf2e','#111'),6:('#23844a','#fff'),7:('#e8862b','#111'),8:('#ee8fb0','#111')}
def b(h): x,y=C[W[h]]; return f'<span class=u style="background:{x};color:{y}">{h}</span>{S[h]}'
def load(n):
    t={};f={}
    for r in csv.DictReader(open(D%n)):
        c=tuple(map(int,re.findall(r'\d+',r['umaban']))); d=t if r['type']=='3連単' else f
        k=c if d is t else tuple(sorted(c)); a,o=d.get(k,(0,float(r['odds']))); d[k]=(a+int(r['amount']),o)
    return t,f
od=lambda o:f'{o:,.1f}倍'
def plan(n,ttl,rate,note):
    t,f=load(n); A=sum(a for a,_ in t.values()); B=sum(a for a,_ in f.values()); assert A+B==15000
    pay=lambda c:t[c][0]*t[c][1]+(f[tuple(sorted(c))][0]*f[tuple(sorted(c))][1] if tuple(sorted(c)) in f else 0)
    h=f'<section><h1>{ttl}</h1><p class=n>{note}</p><p class=s>合計 <b>15,000円</b>（{len(t)+len(f)}点）　3連単 {A:,}円／3連複 {B:,}円<br>{rate}</p><h2>3連単　{A:,}円</h2>'
    assert {c[0] for c in t}<={2,1,11,10,13,8}
    for x in (2,1,11,10,13,8):
        g=sorted([c for c in t if c[0]==x],key=lambda c:(-t[c][0],t[c][1]))
        if not g: continue
        h+=f'<table><caption>1着 {b(x)}<i>{sum(t[c][0] for c in g):,}円・{len(g)}点</i></caption><tr><th>2着<th>3着<th>金額<th>倍率<th>当たれば'
        for c in g: h+=f'<tr><td>{b(c[1])}<td>{b(c[2])}<td class=r>{t[c][0]}円<td class=r>{od(t[c][1])}<td class="r p">{pay(c)/10//1*10:,.0f}円'
        h+='</table>'
    h+=f'<h2 style="break-before:page">3連複　{B:,}円（全点100円・着順は問わない）</h2><table><tr><th>3頭の組<th><th><th>金額<th>倍率<th>当たれば'
    for c in sorted(f,key=lambda c:(-f[c][0],f[c][1])): h+='<tr>'+''.join(f'<td>{b(x)}' for x in c)+f'<td class=r>{f[c][0]:,}円<td class=r>{od(f[c][1])}<td class="r p">{round(f[c][0]*f[c][1]):,}円'
    return h+'</table></section>'
css='''@page{size:148mm 248mm;margin:9mm 8mm}*{box-sizing:border-box}body{font-family:"Noto Sans CJK JP","Noto Sans JP","IPAexGothic",sans-serif;color:#171717;font-size:11pt;line-height:1.5;margin:0}
section{break-before:page}h1{font-size:17pt;margin:0 0 2mm;border-bottom:.8mm solid #7a1f2b;padding-bottom:1.5mm}h2{font-size:13pt;margin:5mm 0 2mm;color:#7a1f2b;break-after:avoid}
p{margin:0 0 2.5mm}.s{background:#f5efe6;padding:2mm 3mm}table{width:100%;border-collapse:collapse;margin:0 0 4mm;font-size:10pt}caption{text-align:left;font-weight:700;font-size:11.5pt;padding:1mm 0;break-after:avoid}caption i{font-style:normal;font-weight:400;float:right;font-size:10pt}
th{text-align:left;font-size:9pt;color:#555;border-bottom:.3mm solid #999;font-weight:400;padding:.6mm 1mm}td{border-bottom:.15mm solid #d8d8d8;padding:1mm;white-space:nowrap}tr{break-inside:avoid}.r{text-align:right}th:nth-last-child(-n+3){text-align:right}.p{font-weight:700}
.u{display:inline-block;min-width:5.6mm;text-align:center;border:.2mm solid #555;font-weight:700;margin-right:1mm;font-size:9pt;line-height:4.8mm}.t td{font-size:9pt}'''
m=[('◎',2),('○',1),('▲',10),('△',13),('△',11),('☆',12),('☆',9),('☆',15),('夢',8)]
first='<h1>有馬記念 執事の予想</h1><p>12月27日(日) 中山11R 芝2500m 15:40発走<br>2:55時点の案。購入は最終版（14:45まで）を見てから。</p><h2>印</h2><table>'+''.join(f'<tr><td style="width:14mm;font-size:13pt;font-weight:700">{a}<td>{b(h)}' for a,h in m)+'''</table><h2>どちらの案で買うか</h2><table><tr><td><b>芝が「良」</b><td>レガレイラを厚くする案（次のページから）<tr><td><b>芝が「稍重」以上</b><td>メイショウタバルを厚くする案（後半）</table>
<h2>見方</h2><p>「当たれば」は戻りの金額です。3連単の欄には、同時に当たる3連複の分も入れています。</p><p>倍率は、3連単が26日21:18、3連複が27日2:45の数字です。締切まで動きます。</p><h2>弱点</h2><p>3連複だけが当たった時は、多くの組で戻りが15,000円を下回ります。</p><p>ダノンデサイルとクロワデュノールが両方4着以下なら、ほぼ全滅です。</p>'''
html=f'<meta charset=utf-8><style>{css}</style>'+first+plan('ryo','芝が「良」の案','計算上の確率：元が取れる 約31%／3連複だけ当たって損 約11%','この案だけで15,000円です。もう一方とは両方買いません。')+plan('yayaomo','芝が「稍重」以上の案','計算上の確率：元が取れる 約28%／3連複だけ当たって損 約11%','この案だけで15,000円です。もう一方とは両方買いません。').replace('<table><tr><th>3頭','<table class=t><tr><th>3頭')
html=html.replace('<table><tr><th>3頭','<table class=t><tr><th>3頭')
with sync_playwright() as p:
    q=p.chromium.launch(); g=q.new_page(); g.set_content(html); g.pdf(path='有馬記念_執事の予想.pdf',prefer_css_page_size=True,print_background=True)
