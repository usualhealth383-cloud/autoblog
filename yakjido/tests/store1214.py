# 12-14 스토어 사진 초안 6장(360×740, 2배) — 홈(다음 약) · 같이 먹어도 되나 · 약 한 장 · 종이 달력 · 약사님께 보여드리기 · 가족 알림
import http.server, socketserver, threading, functools, pathlib, json, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health/_시안/약지도/스토어_1214'); OUT.mkdir(parents=True, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
tk = ['cls:bp.arb', 'cls:chol.statin', 'omeprazole', 'ibuprofen', 'naproxen']
ME = {'age': 'senior', 'taking': tk, 'sched': {tk[0]: ['08:00', '19:00'], tk[1]: ['22:00'], tk[2]: ['08:00']}, 'taken': {}, 'pub': {}}
SEED = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));" + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});"
S = [('1_홈_다음약', '/home', None), ('2_같이먹어도', '/together', None), ('3_약한장', '/drug/ibuprofen', None), ('4_종이달력', '/paper', None), ('5_약사님께', '/bag', None), ('6_가족알림', '/notify', '#fam')]
err = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for n, h, anchor in S:
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 360, 'height': 740}, device_scale_factor=2); c.add_init_script(SEED); p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
        p.goto(URL + '#' + h); p.wait_for_timeout(4000)
        if anchor: p.evaluate(f"()=>{{const e=document.querySelector('{anchor}'); if(e) window.scrollTo(0, e.getBoundingClientRect().top+scrollY-90)}}"); p.wait_for_timeout(500)
        p.evaluate("document.fonts.ready"); p.screenshot(path=str(OUT / f'{n}.png')); c.close()
print('JS 오류', len(err), err[:2])
