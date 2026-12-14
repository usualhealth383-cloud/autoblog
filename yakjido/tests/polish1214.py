# 12-14 디자인 손질 잣대 — 360·420: 글자 잘림·넘침 · 하단 탭 활성 표시(아이콘+글자 함께 칠함 · 가운데 어긋남 ≤4px) · 칸 위아래 여백 차 ≤4px
import http.server, socketserver, threading, functools, pathlib, json, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
tk = ['cls:bp.arb', 'omeprazole', 'ibuprofen', 'naproxen']
ME = {'age': 'senior', 'taking': tk, 'sched': {tk[0]: ['08:00'], tk[1]: ['08:00']}, 'taken': {}, 'pub': {}}
SEED = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));" + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});"
R = [('home', '/home'), ('together', '/together'), ('drug', '/drug/ibuprofen'), ('paper', '/paper'), ('bag', '/bag'), ('drugs', '/drugs'), ('me', '/me'), ('talk', '/talk')]
M = r"""()=>{const out={clip:[],tab:[],pad:[]};const W=innerWidth;
 for(const e of document.querySelectorAll('#view *')){ if(!e.offsetParent) continue; const s=getComputedStyle(e), r=e.getBoundingClientRect();
   if(r.right>W+1 && !e.closest('[class*=wrap],.tabs,.chips,.cal,.pp-wrap,.ask-chips,.schtabs,[style*=overflow]')) out.clip.push('넘침 '+(e.className||e.tagName)+':'+(e.innerText||'').slice(0,16));
   if(!/(^| )vh( |$)/.test(e.className)&&(s.overflow==='hidden'||s.textOverflow==='ellipsis') && e.scrollWidth>e.clientWidth+2 && e.children.length===0 && (e.innerText||'').trim()) out.clip.push('잘림 '+(e.className||e.tagName)+':'+e.innerText.slice(0,16));
   if(/BUTTON|A/.test(e.tagName) && e.children.length<=3 && r.height>=36 && r.height<120){ const kids=[...e.children].filter(c=>c.offsetParent); if(kids.length){ const top=Math.min(...kids.map(c=>c.getBoundingClientRect().top))-r.top, bot=r.bottom-Math.max(...kids.map(c=>c.getBoundingClientRect().bottom)); if(Math.abs(top-bot)>4 && s.display!=='block') out.pad.push((e.className||'').slice(0,20)+':'+(e.innerText||'').slice(0,12)+' 위'+top.toFixed(0)+' 아래'+bot.toFixed(0)); } } }
 const b=document.querySelector('nav.tabbar button.on'); if(b){ const svg=b.querySelector('svg'), lab=[...b.childNodes].map(n=>n.textContent).join('').trim(); const bs=getComputedStyle(b), is=svg?getComputedStyle(svg):null;
   const paths=svg?[...svg.querySelectorAll('path,circle,rect,line,polyline')].map(p=>getComputedStyle(p).stroke+'|'+getComputedStyle(p).fill):[]; const uniq=[...new Set(paths)];
   const br=b.getBoundingClientRect(), sr=svg?svg.getBoundingClientRect():null; const off=sr?Math.abs((sr.left+sr.right)/2-(br.left+br.right)/2):0;
   out.tab.push({lab, color:bs.color, svgColor:is&&is.color, strokes:uniq.length, off:+off.toFixed(1), bg:bs.backgroundImage!=='none'?bs.backgroundImage.slice(0,40):bs.backgroundColor}); }
 return out;}"""
bad = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for w in (360, 420):
        for n, h in R:
            c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': w, 'height': 760}); c.add_init_script(SEED); p = c.new_page()
            p.goto(URL + '#' + h); p.wait_for_timeout(2500)
            if n == 'talk':
                inp = p.locator('#view textarea, #view input[type=search], #view input[type=text]').first
                try: inp.fill('어머니가 혈압약이랑 당뇨약이랑 위장약을 같이 드시는데 요즘 어지럽다고 하시고 밤에 잠도 못 주무시는데 수면제를 더 드려도 되는지 궁금해요 '*2); p.wait_for_timeout(400)
                except Exception: pass
            r = p.evaluate(M)
            if r['clip'] or r['pad'] or any(t['strokes'] > 1 or t['off'] > 4 for t in r['tab']): bad += 1; print(w, n, json.dumps(r, ensure_ascii=False)[:600])
            if OUT and w == 360 and n in ('home', 'me'): p.locator('nav.tabbar').screenshot(path=str(OUT / f'탭_{n}_{w}.png'))
            c.close()
print('흠 화면', bad)
