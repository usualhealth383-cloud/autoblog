# 12-14 빈 화면·멈춤 전수 — 탭·타일·시트·약 한 장·알림 흐름의 누를 수 있는 것을 모두 눌러 본다(전화·바깥 링크·지우기·로그인 제외)
# 누른 뒤 0.6초: #view 글이 20자 아래(빈 화면)·화면 오류 카드·JS 오류를 센다. python3 yakjido/tests/click1214.py
import http.server, socketserver, threading, functools, pathlib, json
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
tk = ['cls:bp.arb', 'omeprazole', 'ibuprofen', 'acetaminophen']
ME = {'age': 'senior', 'taking': tk, 'sched': {tk[0]: ['08:00'], tk[1]: ['08:00']}, 'prn': {'acetaminophen': 1}, 'taken': {}, 'pub': {}}
SEED = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));" + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});" + "window.print=()=>{};window.open=()=>null;window.confirm=()=>false;window.alert=()=>{};"
R = ['/home', '/drugs', '/supp', '/me', '/me?t=meds', '/me?t=set', '/schedule', '/schedule?t=sc2', '/schedule?t=sc3', '/schedule?t=sc5', '/notify', '/paper', '/together', '/bag', '/drug/ibuprofen', '/drug/acetaminophen', '/symptom/cold', '/senior', '/kinds', '/tips', '/myths', '/visits', '/vitals', '/visit', '/news', '/pill', '/askdoc', '/talk']
SKIP = r'tel:|http|삭제|지우|탈퇴|로그인|로그아웃|계정|구독|결제|이용권|사진|카메라|바코드|공유|보내기|복사|받기|내려받|파일'
bad, err, n = [], [], 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 800}); c.add_init_script(SEED); p = c.new_page()
    p.on('pageerror', lambda e: err.append((p.url, str(e)[:120])))
    for r in R:
        p.goto(URL + '#' + r); p.wait_for_timeout(1500)
        k = p.evaluate(f"""()=>[...document.querySelectorAll('#view button, #view a[href^="#"], #view summary, nav.tabbar button')].filter(e=>e.offsetParent&&!new RegExp({json.dumps(SKIP)}).test((e.innerText||'')+(e.getAttribute('href')||'')+(e.getAttribute('onclick')||''))).length""")
        for i in range(min(k, 30)):
            p.goto(URL + '#' + r); p.wait_for_timeout(500)
            try:
                lab = p.evaluate(f"""i=>{{const L=[...document.querySelectorAll('#view button, #view a[href^="#"], #view summary, nav.tabbar button')].filter(e=>e.offsetParent&&!new RegExp({json.dumps(SKIP)}).test((e.innerText||'')+(e.getAttribute('href')||'')+(e.getAttribute('onclick')||'')));const e=L[i];if(!e)return null;const t=(e.innerText||e.getAttribute('aria-label')||'').slice(0,24);e.click();return t}}""", i)
            except Exception as e: lab = 'ERR ' + str(e)[:40]
            if lab is None: break
            n += 1; p.wait_for_timeout(600)
            st = p.evaluate("()=>{const v=document.getElementById('view');return {len:(v&&v.innerText||'').trim().length,oops:/이 화면을 열다가 문제가 생겼어요/.test(v?v.innerText:'')}}")
            if st['len'] < 20 or st['oops']: bad.append((r, lab, st))
print('누름', n, '· 빈 화면·오류 카드', len(bad), '· JS 오류', len(err))
for x in bad[:10]: print(' ', x)
for x in err[:10]: print(' JS', x)
