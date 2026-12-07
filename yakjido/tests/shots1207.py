# 출시판 사진 6장(12-07) — 360 홈 · 420 홈(어르신 한 화면) · 급한 답 · 안 급한 답 · 기록 달력 · 알림 설정
import http.server, socketserver, threading, functools, pathlib, json, sys, datetime
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health/_시안/약지도/출시판_1207')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
now = datetime.datetime.utcnow() + datetime.timedelta(hours=9); h = f'{now.hour:02d}:00'
taking = ['cls:bp.arb', 'cls:chol.statin', 'omeprazole']
taken = {}
for i in range(1, 12):
    d = (now - datetime.timedelta(days=i)).strftime('%Y-%m-%d')
    if i not in (4, 9): taken[d] = [x + '@08:00' for x in taking] + [taking[0] + '@' + h]
ME = {'age': 'senior', 'easy': True, 'taking': taking, 'sched': {taking[0]: ['08:00', h], taking[1]: ['08:00'], taking[2]: ['08:00']}, 'taken': taken, 'pub': {}}
BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));" + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});"
err = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    def shot(name, w, hash_, wait, full=False):
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': w, 'height': 800}, device_scale_factor=2); c.add_init_script(BASE)
        p = c.new_page(); p.on('pageerror', lambda e: err.append(name + ': ' + str(e)))
        p.goto(URL + '#' + hash_); p.wait_for_selector(wait, timeout=25000, state='attached'); p.wait_for_timeout(1500)
        sw = p.evaluate('document.documentElement.scrollWidth')
        if hash_.startswith('/talk'): p.evaluate("()=>{const a=[...document.querySelectorAll('#asklog article')].pop(); a&&a.scrollIntoView()}"); p.wait_for_timeout(300)
        p.screenshot(path=str(OUT / name), full_page=full); print(name, '넘침' if sw > w else 'ok', sw); c.close()
    shot('1_홈_360.png', 360, '/home', '.ez,.ht')
    shot('2_홈_420.png', 420, '/home', '.ez,.ht')
    shot('3_급한답.png', 390, '/talk?q=' + '가슴이 쥐어짜듯 아프고 식은땀이 나요'.replace(' ', '%20'), '#asklog article')
    shot('4_안급한답.png', 390, '/talk?q=' + '엄마가 약을 열 가지 넘게 드시는데 줄일 수 있나요?'.replace(' ', '%20'), '#asklog article')
    shot('5_기록.png', 390, '/schedule', '#view')
    shot('6_알림설정.png', 390, '/notify', '#view')
print('JS 오류', len(err), err[:3])
