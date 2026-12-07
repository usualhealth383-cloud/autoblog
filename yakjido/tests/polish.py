# 다듬기 재기(11-30) — 8 화면 × 420·360 × 밝은·어두운 판. 흠을 수치로:
# AA(글자 4.5 · 큰 글자 3) · 넘침 · 큰 면 진한 단색/그라데이션(밝은 판) · 나열식(같은 꼴 카드 5개↑ 연달아) · 겁주는 말 · 빈 값
import http.server, socketserver, threading, functools, pathlib, json, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D))); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
import datetime; T = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date().isoformat()
ME = {'age': 'senior', 'kidney': True, 'taking': ['ibuprofen', 'naproxen', 'acetaminophen', 'cls:bp.arb', 'omeprazole', 'supp:calcium', 'pub:199902738'],
      'pub': {'pub:199902738': {'name': '에스로반연고', 'full': '에스로반연고(무피로신)', 'ingr': '무피로신', 'rx': '', 'seq': '199902738'}},
      'where': {'ibuprofen': '사랑정형외과', 'naproxen': '튼튼내과', 'cls:bp.arb': '튼튼내과'},
      'sched': {'cls:bp.arb': ['08:00'], 'omeprazole': ['07:30', '19:00']}, 'taken': {T: ['cls:bp.arb@08:00']}, 'chg': [{'d': T, 'id': 'cls:bp.arb', 'a': 1}],
      'allergy': [{'ing': 'ibuprofen', 'r': 'hives'}]}
MOM = {'age': 'senior', 'taking': ['cls:chol.statin'], 'sched': {'cls:chol.statin': ['21:00']}, 'taken': {}}
SEED = ("localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
        f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(ME))});localStorage.setItem('yakjido.me.v1@mom',{json.dumps(json.dumps(MOM))});"
        "localStorage.setItem('yakjido.profiles.v1',JSON.stringify({active:'me',list:[{id:'me',name:'나'},{id:'mom',name:'어머니'}]}));")
SCREENS = sys.argv[1:] or ['/talk?q=타이레놀 먹었는데 또 먹어도 돼요', '/home', '/map', '/me?t=meds', '/people', '/drug/ibuprofen?full=1', '/drug/ibuprofen', '/visit?s=fever', '/news', '/support']
JS = r"""()=>{const out={aa:[],big:[],list:[],scare:[],junk:0,sw:document.documentElement.scrollWidth};
const L=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;const [r,g,b,a]=m.map(Number);return {r,g,b,a:a===undefined?1:a}};
const lum=({r,g,b})=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
const bgOf=e=>{let n=e;const st=[];while(n&&n.nodeType===1){const c=L(getComputedStyle(n).backgroundColor);if(c&&c.a>0){st.push(c);if(c.a>=.99)break}n=n.parentElement}let base={r:255,g:255,b:255};const bb=L(getComputedStyle(document.body).backgroundColor);if(bb&&bb.a>.99&&!st.some(c=>c.a>=.99))base=bb;for(const c of st.reverse()){base={r:c.r*c.a+base.r*(1-c.a),g:c.g*c.a+base.g*(1-c.a),b:c.b*c.a+base.b*(1-c.a)}}return base};
const view=document.getElementById('view')||document.body;
[...view.querySelectorAll('*')].forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')return;const r=e.getBoundingClientRect();if(!r.width||!r.height)return;
 if([...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())&&!e.closest('details:not([open]) > :not(summary)')){const fg=L(cs.color);if(fg&&fg.a>.5){const bg=bgOf(e);const a=lum(fg),b=lum(bg);const cr=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);const fs=parseFloat(cs.fontSize),bold=+cs.fontWeight>=700;const need=(fs>=24||(fs>=18.66&&bold))?3:4.5;if(cr<need-.05)out.aa.push((e.className||e.tagName)+':'+cr.toFixed(2)+':'+e.textContent.trim().slice(0,14))}}
 if(r.width>=innerWidth*.6&&r.height>=72){const c=L(cs.backgroundColor);if(/gradient/.test(cs.backgroundImage))out.big.push('그라데이션 '+(e.className||e.tagName));else if(c&&c.a>.9&&lum(c)<.18&&!/btn|tabbar|nav/.test(e.className))out.big.push('진한 면 '+(e.className||e.tagName))}});
[...view.querySelectorAll('*')].forEach(p=>{let run=1,best=1,prev='';[...p.children].forEach(k=>{const kc=getComputedStyle(k),card=(parseFloat(kc.borderTopLeftRadius)>=10)&&(kc.boxShadow!=='none'||(L(kc.backgroundColor)||{a:0}).a>.5);const s=k.tagName+'.'+k.className;if(s===prev&&card&&k.getBoundingClientRect().height>60){run++;best=Math.max(best,run)}else run=1;prev=s});if(best>=5)out.list.push((p.className||p.tagName)+' ×'+best)});
const tx=view.innerText;out.junk=/undefined|NaN|\[object|null(?![가-힣])/.test(tx)?1:0;out.scare=(tx.match(/치명적|사망할|죽을 수|목숨/g)||[]);
out.home=location.hash.startsWith('#/home')?(!!document.querySelector('.ht,.ez')):null;return out}"""
tot = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for theme in ('light', 'dark'):
        for w in (420, 360):
            c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': w, 'height': 900}, color_scheme=theme); c.add_init_script(SEED)
            p = c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)[:80]))
            for h in SCREENS:
                p.goto(URL + '#' + h); p.wait_for_timeout(1500)
                r = p.evaluate(JS)
                bad = []
                if r['sw'] > w: bad.append(f'넘침 {r["sw"]}')
                if r['aa']: bad.append(f'AA {len(r["aa"])} ' + ' | '.join(sorted(set(r['aa']))[:4]))
                if theme == 'light' and r['big']: bad.append('큰 면 ' + ', '.join(sorted(set(r['big']))[:3]))
                if r['list']: bad.append('나열식 ' + ', '.join(sorted(set(r['list']))[:3]))
                if r['scare']: bad.append('겁주는 말 ' + ','.join(set(r['scare'])))
                if r['junk']: bad.append('빈 값')
                if r['home'] is False: bad.append('홈에 오늘 약 없음')
                if err: bad.append('오류 ' + err[0]); err.clear()
                tot += len(bad)
                if bad: print(f'✗ {theme} {w} {h}: ' + ' · '.join(bad))
            c.close()
    b.close()
import subprocess, os
for w in ('420', '360'):
    out = subprocess.run(['/opt/node22/bin/node', str(HERE / 'align.mjs'), URL, *SCREENS], env=dict(os.environ, SEED=SEED, ONLY_HASH='1', W=w), capture_output=True, text=True, timeout=400).stdout
    n = int(out.split('세로 정렬 흠 ')[1].split('곳')[0]) if '세로 정렬 흠 ' in out else -1
    tot += max(n, 0) if n else 0
    if n: print(f'✗ 세로 가운데 {w}: {n}곳\n' + '\n'.join(out.splitlines()[1:14]))
print('흠', tot)
