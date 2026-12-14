# 12-14 관제 화면 순회 — 360·420 · 넘침(가로 스크롤)·말줄임(text-overflow: ellipsis 로 잘린 글) 재기 + 한 장 모음
import http.server, socketserver, threading, functools, pathlib, json, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health/_시안/약지도/출시_1214/순회'); OUT.mkdir(parents=True, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
GATE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
def me(o): return GATE + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(o))});"
M1 = {'age': 'senior', 'taking': ['ibuprofen', 'naproxen', 'acetaminophen', 'cls:bp.arb'], 'sched': {'cls:bp.arb': ['08:00']}, 'taken': {}, 'pub': {}}
M2 = {'age': 'adult', 'taking': ['fexofenadine', 'cls:bp.arb'], 'taken': {}, 'pub': {}}
M3 = {'age': 'adult', 'taking': ['acetaminophen', 'pub:x'], 'pub': {'pub:x': {'name': '이름 모를 한약 환'}}, 'taken': {}}
S = [('drugs', '/drugs', me(M2)), ('supp', '/supp', me(M2)), ('me', '/me', me(M1)), ('tog_stop', '/together', me(M1)), ('tog_warn', '/together', me(M2)), ('tog_unk', '/together', me(M3)),
     ('drug', '/drug/acetaminophen', me(M2)), ('notify', '/notify', me(M1)), ('bag', '/bag', me(M1)), ('home_new', '/home', GATE)]
bad, err = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for w in (360, 420):
        for n, h, seed in S:
            c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': w, 'height': 760}); c.add_init_script(seed); p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
            p.goto(URL + '#' + h); p.wait_for_timeout(3500)
            r = p.evaluate("""()=>{const sw=document.documentElement.scrollWidth, el=[...document.querySelectorAll('#view *')].filter(e=>{const s=getComputedStyle(e);return s.textOverflow==='ellipsis'&&e.scrollWidth>e.clientWidth+1&&e.offsetParent}).map(e=>e.innerText.slice(0,30));
              const wide=[...document.querySelectorAll('#view *')].filter(e=>{const r=e.getBoundingClientRect();return e.offsetParent&&r.right>innerWidth+1&&!e.closest('.pp-wrap,.cal,[style*=overflow]')}).slice(0,3).map(e=>e.className+':'+(e.innerText||'').slice(0,20));return {sw,el,wide}}""")
            if r['sw'] > w or r['el'] or r['wide']: bad.append((w, n, r))
            p.screenshot(path=str(OUT / f'{n}_{w}.png')); c.close()
print('흠', len(bad)); [print(x) for x in bad]; print('JS 오류', len(err), err[:3])
