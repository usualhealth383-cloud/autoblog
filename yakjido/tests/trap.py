# 이름 덫 시험(12-07) — 약·성분·증상·영양제·처방 갈래 이름 하나만 넣었을 때 위험층(옛 위험·공용 위험표·말 알아듣기)이 응급을 내면 덫이다(리피토→피토, 아토피→토피, 발목→목).
import http.server, socketserver, threading, functools, pathlib, json, glob, re, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parents[1]; D = R.parent / 'docs' / 'yakjido'
names = set()
for f in glob.glob(str(R / 'content' / '*.json')):
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    for x in (d if isinstance(d, list) else []):
        if isinstance(x, dict):
            for k in ('name', 'n', 'short'):
                if x.get(k): names.add(str(x[k]).split(' (')[0])
            for p in x.get('products', []) or []:
                if isinstance(p, dict) and p.get('name'): names.add(p['name'])
for v in json.load(open(R / 'rxguide.json', encoding='utf-8'))['guides'].values():
    for k in v.get('kinds', []): names.update(re.split(r'[·,()…\s]+', k['n']))
names.update(['아토피', '리피토', '발목', '손목', '토피라메이트', '나프토피딜', '장 경련', '근육 경련', '피부', '피로', '토요일', '토마토'])
names = sorted(n for n in names if len(n) >= 2)
# 12-08 — 약·제품 이름 + 「먹었어요」도 응급이 아니어야 한다(둘코락스의 «락스»를 표백제로 읽던 덫)
names = names + sorted(n + ' 먹었어요' for n in names if re.search(r'[가-힣]', n) and not re.search(r'패치|담배|니코틴|두\s*배|\d|양만', n))   # 패치·니코틴을 «먹은» 것은 진짜 중독이라 뺌
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul'); c.add_init_script("localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));")
    p = c.new_page(); p.goto(f'http://127.0.0.1:{srv.server_address[1]}/#/talk'); p.wait_for_timeout(3000); p.evaluate("()=>window.__근거준비&&__근거준비()"); p.wait_for_timeout(2000)
    bad = p.evaluate("N=>N.filter(n=>{const a=window.약지도대화.공용위험?window.약지도대화.공용위험(n):window.약지도대화.위험(n); return !!a})", names)
print(f'이름 {len(names)}개 · 덫 {len(bad)}', bad[:20]); sys.exit(1 if bad else 0)
