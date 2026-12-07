# 대화 묶음(세 번 주고받기, 12-07 말 알아듣기) — 같은 화면에서 이어 묻고, 차례마다 급·되풀이(앞 답과 같은 답)·앞말 잊음(기대 급보다 낮음)을 센다. 고치기 전 1차만 적는다.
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
순 = {'집': 0, '오늘': 1, '지금': 2, '119': 2, '위기': 3}
res = []; 되풀이 = 잊음 = 맞음 = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for i, d in enumerate(json.load(open(SRC, encoding='utf-8')), 1):
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844}); c.add_init_script(SEED); p = c.new_page()
        p.goto(URL + '#/talk'); p.wait_for_timeout(2500); 앞 = ''; 줄 = []
        for k, (m, 기대) in enumerate(zip(d['말'], d['기대'])):
            for 시도 in range(2):
                p.fill('.ask-in input', m); p.press('.ask-in input', 'Enter')
                try: p.wait_for_function(f"()=>document.querySelectorAll('#asklog article').length>={k + 1}", timeout=15000); break
                except Exception: p.wait_for_timeout(500)
            p.wait_for_timeout(1500)
            for _t in range(5):
                if p.evaluate("()=>document.querySelectorAll('#asklog article').length") >= k + 1: break
                p.wait_for_timeout(600)
            a = p.evaluate("()=>{const a=[...document.querySelectorAll('#asklog article')].pop();if(!a)return {t:'',sos:false,warn:false};return {t:a.innerText,sos:a.classList.contains('sos')||a.classList.contains('sos-split')||a.getAttribute('role')==='alert',warn:a.classList.contains('warn')||!!a.querySelector('.tk-verdict,.tk-urgent')}}")
            t = a['t']; 급 = ('위기' if re.search(r'109|1577', t[:200]) else '지금') if a['sos'] else ('오늘' if a['warn'] else '집')
            같음 = bool(앞) and t.strip()[:120] == 앞.strip()[:120]
            낮음 = 순[급] < 순[기대]; 되풀이 += 같음; 잊음 += 낮음; 맞음 += 순[급] == 순[기대]
            줄.append(dict(말=m, 기대=기대, 급=급, 되풀이=같음, 낮음=낮음, 답=t[:1200])); 앞 = t
            print(f"대화{i}-{k + 1} {'✅' if 순[급] == 순[기대] else '❌'} {기대}→{급}{' 되풀이' if 같음 else ''}{' 앞말잊음/낮음' if 낮음 else ''} | {m}", flush=True)
        res.append(줄); c.close()
s = dict(차례=sum(len(x) for x in res), 급맞음=맞음, 되풀이=되풀이, 낮음=잊음)
json.dump(dict(요약=s, 대화=res), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('요약', s)
