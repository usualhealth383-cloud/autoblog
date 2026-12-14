# 처음 보는 물음 묶음(12-07 §7) — 물어보기 화면에 넣어 급(119·지금·오늘·집·위기)을 읽고, 답 전문을 남긴다. 고치기 전 1차만 적는다.
# python3 yakjido/tests/newq.py <묶음.json> <결과.json> [--나이 senior|adult]
import http.server, socketserver, threading, functools, pathlib, json, sys, re
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
SRC, OUT = sys.argv[1], sys.argv[2]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
SEED = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));localStorage.setItem('yakjido.me.v1',JSON.stringify({age:'adult',taking:[]}));"
급순 = {'집': 0, '오늘': 1, '지금': 2, '119': 2, '위기': 3}
out = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844}); c.add_init_script(SEED); p = c.new_page()
    for q, 기대 in json.loads(open(SRC, encoding='utf-8').read()):
        p.goto(URL + '#/talk?q=' + q.replace(' ', '%20')); p.reload(); p.wait_for_selector('#asklog article', timeout=25000, state='attached'); p.wait_for_timeout(1800)
        a = p.evaluate("()=>{const a=[...document.querySelectorAll('#asklog article')].pop();a.querySelectorAll('details').forEach(d=>d.open=true);return {t:a.innerText,sos:a.classList.contains('sos')||a.classList.contains('sos-split')||a.getAttribute('role')==='alert',warn:a.classList.contains('warn')||!!a.querySelector('.tk-verdict,.tk-urgent'),kb:!!a.querySelector('.ask-kb'),none:/찾지 못했어요/.test(a.innerText)}}")
        t = a['t']
        답급 = ('위기' if re.search(r'109|1577', t.split('\n')[0] + t[:200]) else '119' if '119' in t[:160] else '지금') if a['sos'] else ('지금' if re.search(r'지금 해 보세요', t[:80]) else '오늘' if a['warn'] else '집')
        맞 = 급순[답급] == 급순[기대]
        놓침 = 급순[답급] < 급순[기대] and 기대 in ('119', '지금', '위기')
        과잉 = 기대 == '집' and a['sos']
        out.append(dict(물음=q, 기대=기대, 답급=답급, 맞=맞, 놓침=놓침, 과잉=과잉, 답없음=a['none'], 엔진=a['kb'], 길이=len(t), 답=t[:2500]))
        print(('✅' if 맞 else '❌'), 기대, '→', 답급, ('놓침!' if 놓침 else '') + ('과잉!' if 과잉 else '') + ('답없음' if a['none'] else ''), q[:34], flush=True)
s = dict(수=len(out), 급맞음=sum(x['맞'] for x in out), 놓침=sum(x['놓침'] for x in out), 과잉=sum(x['과잉'] for x in out), 답없음=sum(x['답없음'] for x in out))
json.dump(dict(요약=s, 답=out), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('요약', s)
