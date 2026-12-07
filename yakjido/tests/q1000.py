# 현욱님 질문 1,000(251~1250 · yozm-health _자료/받은함/2026-11-19/yakjido_search_questions_0251-1250.tsv) — 고치기 전 1차 채점
# 응급 「예」인데 응급 카드가 아니면 놓침 · 「아니오」인데 응급 카드면 과잉 · 답 없음 · 답 전문은 결과 파일에
# python3 yakjido/tests/q1000.py <tsv> <결과.json>
import http.server, socketserver, threading, functools, pathlib, json, sys, csv
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
SEED = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));localStorage.setItem('yakjido.me.v1',JSON.stringify({age:'adult',taking:[]}));"
rows = [r for r in csv.reader(open(sys.argv[1], encoding='utf-8'), delimiter='\t') if len(r) >= 6 and r[0].isdigit()]
out = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844}); c.add_init_script(SEED); p = c.new_page()
    for i, r in enumerate(rows):
        q = r[1]
        try:
            p.goto(URL + '#/talk?q=' + q.replace(' ', '%20')); p.reload(); p.wait_for_selector('#asklog article', timeout=25000, state='attached'); p.wait_for_timeout(1500)
            a = p.evaluate("()=>{const a=[...document.querySelectorAll('#asklog article')].pop();return {t:a.innerText,sos:a.getAttribute('role')==='alert',none:/찾지 못했어요|준비된 답이 없/.test(a.innerText)}}")
        except Exception as e:
            a = {'t': 'ERR ' + str(e)[:80], 'sos': False, 'none': True}
        응급 = r[4].strip() == '예'
        out.append(dict(번=r[0], 물음=q, 누구=r[2], 갈래=r[3], 응급=응급, 요지=r[5], 카드=a['sos'], 놓침=응급 and not a['sos'], 과잉=(not 응급) and a['sos'], 답없음=a['none'], 답=a['t'][:1500]))
        if i % 50 == 0: print(i, flush=True)
s = dict(수=len(out), 응급수=sum(x['응급'] for x in out), 놓침=sum(x['놓침'] for x in out), 과잉=sum(x['과잉'] for x in out), 답없음=sum(x['답없음'] for x in out))
json.dump(dict(요약=s, 답=out), open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('요약', s)
