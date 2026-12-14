# 12-14 종이 복약 달력 사진 — 360·420 화면 + 인쇄 PDF 한 장(A4)
import http.server, socketserver, threading, functools, pathlib, json, sys, datetime
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health/_시안/약지도/출시_1214'); OUT.mkdir(parents=True, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
taking = ['cls:bp.arb', 'cls:chol.statin', 'omeprazole', 'acetaminophen']
ME = {'age': 'senior', 'easy': True, 'taking': taking, 'sched': {taking[0]: ['08:00', '19:00'], taking[1]: ['22:00'], taking[2]: ['08:00']}, 'prn': {'acetaminophen': 1}, 'qty': {taking[0]: 2}, 'taken': {}, 'pub': {}}
BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));" + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});"
err = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    def ctx(w, base=BASE):
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': w, 'height': 800}, device_scale_factor=1); c.add_init_script(base); return c
    for w in (360, 420):
        c = ctx(w); p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
        p.goto(URL + '#/paper'); p.wait_for_selector('.pp-sheet', timeout=25000); p.wait_for_timeout(1200)
        sw = p.evaluate('document.documentElement.scrollWidth'); p.screenshot(path=str(OUT / f'종이달력_{w}.png'), full_page=True); print(w, '넘침' if sw > w else 'ok', sw)
        if w == 420: p.emulate_media(media='print'); p.pdf(path=str(OUT / '종이달력_인쇄.pdf'), format='A4', print_background=True)
        c.close()
    c = ctx(360, BASE.replace(json.dumps(json.dumps(ME)), json.dumps(json.dumps({'taking': []})))); p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
    p.goto(URL + '#/paper'); p.wait_for_selector('.pp-sheet', timeout=25000); p.wait_for_timeout(800); p.screenshot(path=str(OUT / '종이달력_빈칸_360.png'), full_page=True); c.close()
print('JS 오류', len(err), err[:3])
