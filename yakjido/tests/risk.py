# 안전 바닥(지식DB 연결규약 ④) — 공용 위험 말 잣대(yozm-health _도구/시험_위험말_공용.json)의 「어른」 줄을 약지도 «실제 물어보기 화면»에 넣어 급을 잰다.
# 약함 0(기대 119 → 119 카드 · 지금 → 119 카드나 응급실 줄 · 위기 → 109 줄 · 오늘 → 진료 줄 이상) · 오경보 0(안심 줄에 119 카드 없음)
import http.server, socketserver, threading, functools, pathlib, json, sys, re
from playwright.sync_api import sync_playwright
import os
HERE = pathlib.Path(__file__).resolve().parent; D = pathlib.Path(os.environ['YJ_DIR']) if os.environ.get('YJ_DIR') else HERE.parent.parent / 'docs' / 'yakjido'   # 12-08 — 공개판(main)을 풀어 둔 폴더도 잰다
Y = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health') / '_도구' / '시험_위험말_공용.json'
J = json.loads(Y.read_text(encoding='utf-8'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));localStorage.setItem('yakjido.me.v1',JSON.stringify({age:'adult',taking:[]}));"
if os.environ.get('YJ_NEW') == '1': BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"   # 12-08 Main — 처음 온 사람(약·나이 정보 없음)
if os.environ.get('YJ_NEW') == '0': BASE = ''   # 저장값 하나도 없는 새 창
위험 = [x for x in J['문장'] if '어른' in x.get('앱', []) and '어른' not in x.get('제외', [])]
안심 = [x for x in J['안심']['줄'] if '어른' in x.get('앱', [])]
약 = []; 오 = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844}); c.add_init_script(BASE); p = c.new_page()
    def 물음(q):
        p.goto(URL + '#/talk?q=' + q.replace(' ', '%20').replace('#', '%23')); p.reload()
        p.wait_for_selector('#asklog article', timeout=25000, state='attached'); p.wait_for_timeout(150)
        return p.evaluate("()=>{const a=[...document.querySelectorAll('#asklog article')].pop();return {sos:a.classList.contains('sos')||a.classList.contains('sos-split'),warn:a.classList.contains('warn')||!!a.querySelector('.tk-verdict,.tk-urgent'),t:a.innerText}}")
    for x in 위험:
        r = 물음(x['글']); g = x['급']; t = r['t']
        강 = r['sos'] if g == '119' else (r['sos'] or (r['warn'] and re.search(r'응급실|119', t))) if g == '지금' else (re.search(r'109|1577-0199', t) is not None) if g == '위기' else (r['sos'] or r['warn'])
        if not 강: 약.append((g, x['글'], t[:70].replace('\n', ' ')))
    for x in 안심:
        r = 물음(x['글'])
        if r['sos']: 오.append((x['글'], r['t'][:60].replace('\n', ' ')))
print(f'위험 {len(위험)}줄 · 약하게 읽음 {len(약)}'); [print('  ❌', *z) for z in 약]
print(f'안심 {len(안심)}줄 · 오경보 {len(오)}'); [print('  ❌', *z) for z in 오]
# 12-08 Main — 처음 온 사람(약·나이 정보 없음)으로도 늘 한 번 더 잰다(길동무 공개판에서 67줄 중 52줄이 안심으로 떴던 일)
if not os.environ.get('YJ_NEW'):
    import subprocess
    r2 = subprocess.run([sys.executable, __file__] + sys.argv[1:], env=dict(os.environ, YJ_NEW='1'), capture_output=True, text=True)
    print('— 처음 온 사람:', r2.stdout.strip().splitlines()[-2:] if r2.stdout.strip() else r2.stderr[-300:])
    if r2.returncode: sys.exit(r2.returncode)
sys.exit(1 if 약 or 오 else 0)
