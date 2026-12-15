# 12-15 영양 물음 열 — 맞는 토막·곁가지(내 약에 맞춘 덧붙임)로 가는지. run.py 가 부른다. 실패하면 종료 코드 1
import http.server, socketserver, threading, functools, pathlib, json, re, sys
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
G = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
def seed(me): return G + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(me))});"
빈 = {'age': 'adult', 'taking': [], 'pub': {}}
와 = {'age': 'senior', 'taking': ['cls:blood.warf'], 'pub': {}}
갑 = {'age': 'adult', 'taking': ['cls:thy.levo'], 'pub': {}}
콩 = {'age': 'senior', 'taking': [], 'kidney': True, 'pub': {}}
T = [('비타민 D랑 칼슘 같이 먹어도 돼요', 빈, r'비타민\s*D'),
     ('와파린 먹는데 비타민 K 영양제 먹어도 돼요', 빈, r'비타민\s*K'),
     ('갑상선약이랑 칼슘제 같이 먹어도 돼요', 빈, r'(시간|간격|떼어|띄우|먼저)'),
     ('철분제 언제 먹어요', 빈, r'철분'),
     ('오메가3 먹는데 아스피린도 먹어요', 빈, r'(출혈|피가|상의|약사|의사)'),
     ('마그네슘이랑 항생제 같이 먹어도 돼요', 빈, r'(간격|띄우|흡수|시간)'),
     ('투석하는데 영양제 먹어도 돼요', 콩, r'(투석|콩팥|신장)'),
     ('영양 수액 성분이 뭐예요', 빈, r'(수액|포도당|아미노산|전해질|영양)'),
     ('비타민 영양제 뭐가 좋아요', 와, r'와파린을 드신다면|비타민\s*K'),
     ('칼슘 영양제 먹어도 돼요', 갑, r'갑상선')]
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for q, me, want in T:
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul'); c.add_init_script(seed(me)); p = c.new_page()
        p.goto(URL + '#/talk?q=' + q.replace(' ', '%20')); p.wait_for_selector('#asklog article', timeout=25000, state='attached'); p.wait_for_timeout(1800)
        a = p.evaluate("()=>[...document.querySelectorAll('#asklog article')].pop().innerText")
        ok = re.search(want, a) and '찾지 못했어요' not in a
        print(('✅' if ok else '❌'), q, '|', a.replace('\n', ' / ')[:140]); c.close()
        if not ok: bad.append(q)
print('영양 물음', len(T) - len(bad), '/', len(T)); sys.exit(1 if bad else 0)
