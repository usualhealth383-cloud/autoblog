# 12-14 글꼴 — Pretendard 가 온라인·다시 열기(워커)·오프라인에서 실리는지(document.fonts.check)
import http.server, socketserver, threading, functools, json
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(Q,directory=''+str(__import__('pathlib').Path(__file__).resolve().parents[2]/'docs'/'yakjido')+'')); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/'
SEED="localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
JS="""async()=>{await document.fonts.ready; const faces=[...document.fonts].filter(f=>/Pretendard/.test(f.family)); return {check:document.fonts.check('16px "Pretendard Variable"','가'), loaded:faces.filter(f=>f.status==='loaded').length, total:faces.length, body:getComputedStyle(document.body).fontFamily.slice(0,40), sw:!!navigator.serviceWorker.controller}}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
    c=b.new_context(locale='ko-KR'); c.add_init_script(SEED); p=c.new_page()
    p.goto(U+'#/home'); p.wait_for_timeout(5000); print('온라인 첫 방문', p.evaluate(JS))
    p.reload(); p.wait_for_timeout(4000); print('다시 열기(워커)', p.evaluate(JS))
    c.set_offline(True); p.reload(); p.wait_for_timeout(4000); print('오프라인', p.evaluate(JS))
    c.set_offline(False); p.goto(U+'#/paper'); p.wait_for_timeout(3000)
