"""카드 4장(1080x1350 JPEG)을 만든다.  사용법: python3 make_cards.py cards/2026-12-28/cards.json
JSON: {"tag":"밤사이 소식","date":"12.28","cover":["제목 1줄","2줄"],
 "points":{"title":"밤사이 핵심 세 가지","items":[["소제목","설명"]]},
 "numbers":{"title":"숫자로 보는 하루","rows":[["다우","50,539","+0.86%"]],"note":"기준 날짜"},
 "wallet":{"title":"그래서 내 지갑에는","items":[["소제목","설명"]]}}
numbers가 없으면 그 장은 건너뛴다."""
import json, sys, os, html, subprocess, shutil
from playwright.sync_api import sync_playwright
from PIL import Image
src = os.path.abspath(sys.argv[1]); out = os.path.dirname(src); c = json.load(open(src, encoding='utf-8'))
F = '/tmp/pretendard/package/dist/web/variable/woff2/PretendardVariable.woff2'
if not os.path.exists(F):
    os.makedirs('/tmp/pretendard', exist_ok=True)
    subprocess.run('npm pack pretendard@1.3.9 && tar xzf pretendard-1.3.9.tgz', shell=True, check=True, cwd='/tmp/pretendard', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
N, P, O, S, D = '#16233F', '#F6F1E7', '#F2643D', '#A9B9D8', '#0F1930'; W, H = 1080, 1350
e = html.escape
d = '0,1130 200,1120 380,1060 560,1084 740,985 900,1015 1080,930 1260,1010 1500,1120 1750,1160 2000,1140 2160,1165 2450,1150 2700,1180 3000,1150 3240,1165 3500,1150 3800,1165 4060,1120 4320,1090'
bg = lambda i: f'<svg viewBox="{i*W} 0 {W} {H}" width="{W}" height="{H}"><circle cx="985" cy="965" r="170" fill="{O}"/><polygon points="0,{H} {d} 4320,{H}" fill="{D}"/><polyline points="{d}" fill="none" stroke="{P}" stroke-width="5" stroke-linejoin="round"/></svg>'
items = lambda b: f'<h2>{e(b["title"])}</h2>' + ''.join(f'<div class=p><b>{e(h)}</b>{e(t)}</div>' for h, t in b['items'])
cards = [f'<div class=tag>{e(c["tag"])}<em>{e(c.get("date", ""))}</em></div><h1>{"<br>".join(map(e, c["cover"]))}</h1>', items(c['points'])]
if c.get('numbers'):
    n = c['numbers']
    cards.append(f'<h2>{e(n["title"])}</h2>' + ''.join(f'<div class=r><span>{e(a)}</span><b>{e(v)}</b><i>{e(x)}</i></div>' for a, v, x in n['rows']) + f'<p class=n>{e(n.get("note", ""))}</p>')
cards.append(items(c['wallet']) + '<div class=go>자세한 이야기는 네이버 블로그<br><b>밤사이 경제</b>에서</div><p class=n>투자 권유가 아닙니다</p>')
css = f"""@font-face{{font-family:PT;src:url('file://{F}');font-weight:45 920}}
*{{margin:0;box-sizing:border-box}}body{{font-family:PT;word-break:keep-all;letter-spacing:-.02em}}.c{{position:relative;width:{W}px;height:{H}px;background:{N};color:{P};padding:100px 84px;overflow:hidden}}
svg{{position:absolute;inset:0}}.c>*:not(svg){{position:relative}}.tag{{font-size:42px;font-weight:700;color:{O}}}em{{font-style:normal;color:{S};font-weight:500;margin-left:22px}}
h1{{font-size:138px;font-weight:800;line-height:1.16;letter-spacing:-.04em;margin-top:52px;white-space:nowrap;width:max-content}}h2{{font-size:76px;font-weight:800;letter-spacing:-.035em;margin-bottom:64px}}
.p{{font-size:41px;line-height:1.5;color:#DDE3EF;margin-bottom:52px}}.p b{{display:block;font-size:54px;font-weight:750;color:{P};line-height:1.35;margin-bottom:10px}}
.r{{display:grid;grid-template-columns:1fr auto 210px;align-items:baseline;padding:29px 0;border-bottom:2px solid #33425F;font-size:44px}}.r b{{font-size:60px;font-weight:750;font-variant-numeric:tabular-nums}}.r i{{font-style:normal;text-align:right;color:{S};font-size:40px}}.n{{font-size:32px;color:{S};margin-top:32px}}
.go{{font-size:46px;line-height:1.5;margin-top:70px}}.go b{{color:{O};font-weight:800}}.f{{position:absolute!important;left:84px;bottom:64px;font-size:38px;font-weight:700}}"""
with sync_playwright() as p:
    x = shutil.which('google-chrome') or shutil.which('chromium')
    b = p.chromium.launch(**({'executable_path': x} if x else {})); g = b.new_page(viewport=dict(width=W, height=H)); bad = []
    for i, body in enumerate(cards):
        open('/tmp/card.html', 'w', encoding='utf-8').write(f'<meta charset=utf-8><style>{css}</style><div class=c>{bg(i)}{body}<div class=f>밤사이</div></div>')
        g.goto('file:///tmp/card.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(200)
        # 표지는 해(높이 780) 위에서, 나머지는 산 선(높이 1100) 위에서 끝나야 한다. 표지 글자는 자동으로 줄인다.
        lim = 800 if i == 0 else 1090
        if i == 0: g.evaluate('()=>{const h=document.querySelector("h1");let s=138;while(s>70&&(h.offsetWidth>912||h.getBoundingClientRect().bottom>845)){s-=4;h.style.fontSize=s+"px"}}')
        end = g.evaluate('()=>Math.max(...[...document.querySelectorAll(".c>*:not(svg):not(.f)")].map(x=>x.getBoundingClientRect().bottom))')
        if i and end > lim: bad.append(f'{i+1}번 카드 글이 {round(end-lim)}px 넘침')
        g.screenshot(path='/tmp/card.png'); Image.open('/tmp/card.png').convert('RGB').save(f'{out}/{i+1}.jpg', quality=95, subsampling=0)
    b.close()
ims = [Image.open(f'{out}/{i+1}.jpg').resize((540, 675)) for i in range(len(cards))]
s = Image.new('RGB', (560 * len(ims), 675), 'white'); [s.paste(m, (560 * i, 0)) for i, m in enumerate(ims)]; s.save('/tmp/card_sheet.png')
print('카드', len(cards), '장', '/ 문제:', bad or '없음')
