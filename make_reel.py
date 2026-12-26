"""릴스(1080x1920 MP4, AI 목소리)를 만든다.  사용법: python3 make_reel.py cards/2026-12-28/reel.json
필요: pip install supertonic soundfile faster-whisper playwright, ffmpeg, npm
JSON: {"voice":"M1","scenes":[ ... ]}  voice는 영상 전체를 읽는 목소리(M1 남자 / F1 여자).
모든 장면에 "say"(읽을 문장, 숫자는 한글로: 삼십이 주째)가 필요하다. 장면 종류:
 {"type":"hook","top":"기름값이","big":"32주째","after":"내렸어요","trend":"down","say":""}   trend: up/down/flat
 {"type":"slam","top":"올해 한국 수출","big":["1조","달러"],"sub":"사상 처음","bg":"orange","say":""}   화면을 꽉 채우는 큰 글자. bg: orange/navy. 첫 장면에 추천
 {"type":"bars","lines":["제목"],"rows":[["소득",0.8,"+0.8%"],["지출",5.1,"+5.1%"]],"note":"기준","say":""}   막대 2~3개 비교, 마지막 막대가 주황
 {"type":"number","lines":["제목 1줄","2줄"],"label":"휘발유 1리터","value":"1,850","unit":"원대","note":"기준 날짜","say":""}
 {"type":"list","lines":["제목"],"items":["한 줄","한 줄"],"say":""}
 {"type":"answer","title":"그래서 내 지갑에는","lines":["짧은 줄","최대 4줄"],"say":""}
마지막 '밤사이' 장면은 자동으로 붙는다. 결과: 같은 폴더의 reel.mp4, 확인용 /tmp/reel_sheet.png"""
import json, sys, os, subprocess, shutil, re
import numpy as np, soundfile as sf
from playwright.sync_api import sync_playwright
src = os.path.abspath(sys.argv[1]); out = os.path.dirname(src); c = json.load(open(src, encoding='utf-8'))
F = '/tmp/pretendard/package/dist/web/variable/woff2/PretendardVariable.woff2'
if not os.path.exists(F):
    os.makedirs('/tmp/pretendard', exist_ok=True)
    subprocess.run('npm pack pretendard@1.3.9 && tar xzf pretendard-1.3.9.tgz', shell=True, check=True, cwd='/tmp/pretendard', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
sc = c['scenes'] + [{'type': 'outro', 'say': '자고 일어난 사이, 내 지갑에 생긴 일. 밤사이였습니다.'}]
from supertonic import TTS
tts = TTS(auto_download=True); sr = tts.sample_rate; V = sys.argv[2] if len(sys.argv) > 2 else c.get('voice', 'M1'); st = tts.get_voice_style(voice_name=V)
seg, T = [], [0.0]
for i, s in enumerate(sc):
    # 표준 발음대로 적어 주면 더 정확하게 읽는다
    say = s['say'].replace('유가', '유까').replace('물가', '물까')
    w = np.asarray(tts.synthesize(say, voice_style=st, lang='ko', total_steps=16, speed=1.1)[0]).reshape(-1)
    k = np.where(np.abs(w) > .024 * np.abs(w).max())[0]; w = w[max(0, k[0] - int(.04 * sr)):k[-1] + int(.12 * sr)]
    w = w / np.sqrt((w ** 2).mean()) * .1
    x = np.concatenate([np.zeros(int(.12 * sr)), w, np.zeros(int(sr * (.32 if i < len(sc) - 1 else 1.3)))]); seg.append(x); T.append(T[-1] + len(x) / sr)
a = np.concatenate(seg); rng = np.random.default_rng(1)
def put(t0, x):
    i = max(0, int(t0 * sr)); n = min(len(x), len(a) - i); a[i:i+n] += x[:n]
for i, s in enumerate(sc):
    if s['type'] == 'slam':
        t = np.arange(int(.55 * sr)) / sr; put(T[i], .42 * np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 18)))) * np.exp(-t * 7) * np.minimum(1, t * 400))
    elif i:
        t = np.arange(int(.26 * sr)) / sr; n = np.convolve(rng.standard_normal(len(t)), np.ones(9) / 9, 'same'); put(T[i] - .13, .05 * n * np.sin(np.pi * t / .26) ** 2)
sf.write('/tmp/reel.wav', np.clip(a, -1, 1), sr)
HTML = r"""<!doctype html><meta charset=utf-8><style>@font-face{font-family:PT;src:url('file://FONT');font-weight:45 920}*{margin:0}body{overflow:hidden;background:#16233F}text{font-family:PT;letter-spacing:-.03em}</style>
<svg id=s width=1080 height=1920 viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg"></svg><script>
const SC=__SC__,T=__T__,P='#F6F1E7',O='#F2643D',S='#A9B9D8',D='#0F1930',L='#33425F';
const cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,esc=t=>String(t??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const cx=document.createElement('canvas').getContext('2d'),wd=(t,s,w)=>{cx.font=`${w} ${s}px PT`;cx.letterSpacing=(-.03*s)+'px';return cx.measureText(t).width},fit=(ts,s,w,m)=>{while(s>30&&Math.max(...ts.map(t=>wd(t,s,w)))>m)s-=2;return s};
const ridge=[[-40,1590],[200,1580],[380,1520],[560,1544],[740,1450],[900,1480],[1120,1390]],path=p=>p.map((q,i)=>(i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)).join('');
const tx=(x,y,s,w,f,t,o=1)=>`<text x="${x}" y="${y}" font-size="${s}" font-weight="${w}" fill="${f}" opacity="${o}">${esc(t)}</text>`;
const say=(ls,l,s,y,f=P)=>{s=fit(ls,s,800,900);return ls.map((x,i)=>{const k=out((l-i*.14)/.4);return tx(90,y+i*s*1.24+(1-k)*36,s,800,f,x,k)}).join('')};
function draw(c,l){
 if(c.type=='hook'){const s=fit([c.big],168,850,900),bw=wd(c.big,s,850),same=c.after&&bw+36+wd(c.after,104,800)<=900,k=io(l/1.3),dir={up:-1,down:1}[c.trend]||0,y0=dir<0?1190:760,a=[];
  for(let j=0;j<=32*k;j++)a.push([90+j*27.5,(dir?y0:980)+dir*j*13+Math.sin(j*1.7)*6]);const e=a.at(-1);
  return say([c.top],l,104,330)+tx(90,540,s,850,O,c.big,out((l-.12)/.3))+(c.after?(same?tx(90+bw+36,540,104,800,P,c.after,out((l-.5)/.35)):tx(90,680,104,800,P,c.after,out((l-.5)/.35))):'')
  +(c.trend?`<path d="${path(a)}" fill="none" stroke="${P}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${e[0]}" cy="${e[1]}" r="20" fill="${O}"/>`+tx(90,1310,34,500,S,'이해를 돕는 그림',out((l-.5)/.4)):'')}
 if(c.type=='slam'){const q=c.bg!='navy',f=q?'#16233F':P,k=1-Math.pow(1-cl(l/.2),3),s=fit(c.big,430,900,900),z=1.22-.22*k,y=860+s*.35-(c.big.length-1)*s*.52;
  return (q?`<rect width="1080" height="1920" fill="${O}"/>`:'<rect width="1080" height="1920" fill="#16233F"/>')+`<g transform="translate(540 850) scale(${z+l*.012}) translate(-540 -850)">`+tx(90,y-s*.95,fit([c.top],92,800,900),800,q?'#16233F':O,c.top)+c.big.map((t,i)=>tx(84,y+i*s*1.04,s,900,f,t)).join('')+(c.sub?tx(90,y+(c.big.length-1)*s*1.04+150,fit([c.sub],92,800,900),800,f,c.sub,out((l-.35)/.25)):'')+'</g>'}
 if(c.type=='bars'){const n=c.rows.length,m=Math.max(...c.rows.map(x=>Math.abs(x[1]))),w=(900-(n-1)*60)/n;
  return say(c.lines,l,100,330)+c.rows.map((x,i)=>{const k=out((l-.35-i*.35)/.7),h=Math.max(16,Math.abs(x[1])/m*560*k),X=90+i*(w+60),f=i==n-1?O:S,o=out((l-.3-i*.35)/.3);return `<g opacity="${o}"><rect x="${X}" y="${1240-h}" width="${w}" height="${h}" rx="14" fill="${f}"/>`+tx(X,1240-h-30,fit([x[2]],110,850,w),850,f==O?O:P,x[2])+tx(X,1315,56,700,P,x[0])+'</g>'}).join('')+`<path d="M90 1240H990" stroke="${P}" stroke-width="5"/>`+(c.note?tx(90,1385,34,500,S,c.note,out((l-.6)/.4)):'')}
 if(c.type=='number'){const k=out((l-.3)/.5),u=c.unit||'';let s=200;while(s>70&&wd(c.value,s,850)+18+wd(u,s*.44,800)>790)s-=4;
  return say(c.lines,l,100,330)+`<g opacity="${k}" transform="translate(0 ${(1-k)*30})"><rect x="90" y="700" width="900" height="430" rx="28" fill="${D}" stroke="${L}" stroke-width="3"/>`+tx(145,815,fit([c.label||''],50,600,790),600,S,c.label)+tx(145,1035,s,850,P,c.value)+tx(145+wd(c.value,s,850)+18,1035,s*.44,800,P,u)+(c.note?tx(90,1200,38,500,S,c.note):'')+'</g>'}
 if(c.type=='list'){const s=fit(c.items,62,700,840);return say(c.lines,l,100,330)+c.items.map((t,i)=>{const k=out((l-.4-i*.3)/.4),y=720+i*150;return `<g opacity="${k}" transform="translate(0 ${(1-k)*24})"><path d="M90 ${y+52}H990" stroke="${L}" stroke-width="3"/>`+tx(90,y,s,700,P,t)+'</g>'}).join('')}
 if(c.type=='answer')return say([c.title],l,64,300,O)+say(c.lines,l-.3,108,470);
 const k=out(l/.5);return tx(90,560+(1-k)*40,220,850,P,'밤사이',k)+tx(96,680,58,600,P,'자고 일어난 사이,',out((l-.3)/.5))+tx(96,760,58,600,P,'내 지갑에 생긴 일',out((l-.5)/.5))+tx(96,870,42,500,S,'매일 아침 알려 드려요',out((l-.9)/.5))+tx(96,945,34,500,S,'AI의 도움을 받아 정리 · 투자 권유가 아닙니다',out((l-1)/.5))}
function render(t){const n=SC.length,cy=mix(1700,1290,io(t/(T[n]-1)));let i=0;while(i<n-1&&t>=T[i+1])i++;const l=t-T[i],d=T[i+1]-T[i],x=i<n-1&&SC[i].type!='slam'&&SC[i+1].type!='slam'?cl((l-(d-.22))/.22):0;
 document.getElementById('s').innerHTML=`<circle cx="800" cy="${cy}" r="150" fill="${O}"/><path d="${path(ridge)}V1960H-40Z" fill="${D}"/><path d="${path(ridge)}" fill="none" stroke="${P}" stroke-width="6" stroke-linejoin="round"/><g opacity="${1-x}" transform="translate(0 ${-24*x})">${draw(SC[i],l)}</g>`}
</script>""".replace('FONT', F).replace('__SC__', json.dumps(sc, ensure_ascii=False).replace('</', '<\\/')).replace('__T__', json.dumps(T))
open('/tmp/reel.html', 'w', encoding='utf-8').write(HTML); FPS = 30
with sync_playwright() as p:
    x = shutil.which('google-chrome') or shutil.which('chromium')
    b = p.chromium.launch(**({'executable_path': x} if x else {})); g = b.new_page(viewport=dict(width=1080, height=1920)); g.goto('file:///tmp/reel.html')
    g.evaluate('Promise.all([500,600,700,800,850,900].map(w=>document.fonts.load(w+" 100px PT","가A1")))'); g.evaluate('render(1)'); g.wait_for_timeout(300)
    for i in range(len(sc)): g.evaluate(f'render({T[i+1]-.35})'); g.screenshot(path=f'/tmp/rs{i:02d}.jpg', type='jpeg', quality=80)
    f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(FPS), '-i', '-', '-i', '/tmp/reel.wav', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out + '/reel.mp4'], stdin=subprocess.PIPE)
    for k in range(int(T[-1] * FPS)): g.evaluate(f'render({k / FPS})'); f.stdin.write(g.screenshot(type='jpeg', quality=95))
    f.stdin.close(); assert f.wait() == 0; b.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/rs%02d.jpg', '-vf', f'scale=340:-1,tile={len(sc)}x1:padding=8:color=white', '-frames:v', '1', '/tmp/reel_sheet.png'], check=True)
print('길이', round(T[-1], 1), '초, 목소리', V)
try:
    from faster_whisper import WhisperModel
    subprocess.run('ffmpeg -y -loglevel error -i /tmp/reel.wav -ar 16000 -ac 1 /tmp/r16.wav', shell=True, check=True)
    s, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(sf.read('/tmp/r16.wav', dtype='float32')[0], language='ko')
    print('받아쓰기:', ' '.join(q.text.strip() for q in s))
except Exception as e: print('받아쓰기 확인을 못 했습니다:', e)
