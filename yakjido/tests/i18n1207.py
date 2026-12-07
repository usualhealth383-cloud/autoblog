# 번역(출시판 칸 9) — 첫 화면·설정·알림·위기 줄이 en·es·ja·zh 에서 한글 남음 0, 나라별 응급 번호
import http.server, socketserver, threading, functools, pathlib, json, sys, re
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
CASES = [('en', 'US', 'America/New_York', '911'), ('es', 'ES', 'Europe/Madrid', '112'), ('ja', 'JP', 'Asia/Tokyo', '119'), ('zh', 'CN', 'Asia/Shanghai', '120')]
fails = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for L, cc, tz, emg in CASES:
        c = b.new_context(locale=L, timezone_id=tz, viewport={'width': 390, 'height': 844})
        c.add_init_script(f"localStorage.setItem('yakjido.lang','{L}');localStorage.setItem('yakjido.cc','{cc}');localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({{v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}}));localStorage.setItem('yakjido.me.v1',JSON.stringify({{age:'senior',easy:true,taking:['acetaminophen'],sched:{{acetaminophen:['08:00']}}}}));")
        p = c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)))
        for h in ('/home', '/notify'):
            p.goto(URL + '#' + h); p.wait_for_timeout(1800)
            t = p.evaluate("()=>document.getElementById('view')?document.getElementById('view').innerText:''")
            ko = re.findall(r'[가-힣]{2,}[^\n]{0,20}', t)
            ok = not ko and not err
            if h == '/home': ok = ok and emg in p.evaluate("()=>document.body.innerText")
            fails += not ok
            print(('✅' if ok else '❌'), L, h, f'한글 {len(ko)}', ko[:3], err[:1])
        c.close()
sys.exit(1 if fails else 0)
