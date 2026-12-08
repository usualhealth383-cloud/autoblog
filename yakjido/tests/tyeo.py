# 12-08 토막 이어묻기 — 받아들임 20문 앞 10개에서 답 끝 「이어서 물어보기」가 붙고(이어짐), 누르면 토막 글이 풀리는지
import http.server, socketserver, threading, functools, pathlib, json, sys, re, importlib.util
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
src = open(HERE / 'talk20.py', encoding='utf-8').read(); ns = {}
exec(src[src.index('어르신 ='):src.index('\n]', src.index('QS = [')) + 2], ns); QS = ns['QS'][:10]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
n = 풀림 = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for q, me, _ in QS:
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844})
        c.add_init_script(BASE + "localStorage.setItem('yakjido.me.v1'," + json.dumps(json.dumps(me or {'age': 'adult', 'taking': []})) + ");"); p = c.new_page()
        p.goto(URL + '#/talk?q=' + q.replace(' ', '%20')); p.wait_for_selector('#asklog article', timeout=25000, state='attached'); p.wait_for_timeout(2500)
        k = p.locator('#asklog article .ty8 .pill8')
        if k.count():
            n += 1; k.first.click(); p.wait_for_timeout(300)
            if len(p.inner_text('#asklog article .ty8-ans').strip()) > 5: 풀림 += 1
        print('이어' if k.count() else '  ', k.count(), q[:30], flush=True); c.close()
print(f'이어짐 {n}/10 · 누르면 풀림 {풀림}/{n}')
