"""블로그 썸네일(1000x1000 PNG).  사용법: python3 make_thumb.py 출력.png "꼬리표" "12.28" "제목 1줄" "2줄" "3줄" """
import sys, os, html, subprocess, shutil
from playwright.sync_api import sync_playwright
out, tag, date, *lines = sys.argv[1:]
F = '/tmp/pretendard/package/dist/web/variable/woff2/PretendardVariable.woff2'
if not os.path.exists(F):
    os.makedirs('/tmp/pretendard', exist_ok=True)
    subprocess.run('npm pack pretendard@1.3.9 && tar xzf pretendard-1.3.9.tgz', shell=True, check=True, cwd='/tmp/pretendard', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
e = html.escape; d = '0,892 160,886 280,862 400,876 540,812 630,834 760,742 850,770 1000,664'
open('/tmp/th.html', 'w', encoding='utf-8').write(f"""<meta charset=utf-8><style>@font-face{{font-family:PT;src:url('file://{F}');font-weight:45 920}}*{{margin:0}}body{{width:1000px;height:1000px;overflow:hidden;background:#16233F;color:#F6F1E7;font-family:PT;letter-spacing:-.03em}}svg,div,h1{{position:absolute}}h1{{left:68px;top:170px;font-size:112px;font-weight:800;line-height:1.2;white-space:nowrap}}</style>
<svg width=1000 height=1000><circle cx=790 cy=742 r=120 fill="#F2643D"/><polygon points="0,1000 {d} 1000,1000" fill="#0F1930"/><polyline points="{d}" fill="none" stroke="#F6F1E7" stroke-width=4 /></svg>
<div style="left:72px;top:76px;font-size:34px;font-weight:700;color:#F2643D">{e(tag)}</div><div style="right:72px;top:76px;font-size:34px;font-weight:500;color:#8FA3C7">{e(date)}</div><h1>{'<br>'.join(map(e, lines))}</h1><div style="left:72px;bottom:44px;font-size:32px;font-weight:700">밤사이 경제</div>""")
with sync_playwright() as p:
    x = shutil.which('google-chrome') or shutil.which('chromium'); b = p.chromium.launch(**({'executable_path': x} if x else {}))
    g = b.new_page(viewport=dict(width=1000, height=1000)); g.goto('file:///tmp/th.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(200)
    g.evaluate('()=>{const h=document.querySelector("h1");let s=112;while(s>50&&(h.offsetWidth>864||h.offsetHeight>440)){s-=4;h.style.fontSize=s+"px"}}'); g.screenshot(path=out); b.close()
