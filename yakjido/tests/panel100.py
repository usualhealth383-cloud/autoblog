# 약지도 가상 패널 100명(12-07) — 저장값 없는 새 브라우저로 «처음 열기 → 동의 → 누가 → 홈 → (약 담기) → 첫 질문 → (둘째 날)»을 보이는 단추를 눌러 따라간다.
# 사람마다 JSON(누른 횟수·화면·답 전문·급·한글 남음·오류·넘침) → 규칙 채점(다섯 칸) → 요약. 가상 패널이지 실제 사람이 아니다.
# python3 yakjido/tests/panel100.py [인물표.json] [출력 폴더] [--만 P001,P002]
import http.server, socketserver, threading, functools, pathlib, json, sys, re, time
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
ONLY = sys.argv[sys.argv.index('--만') + 1].split(',') if '--만' in sys.argv else None
_a = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] != '--만']
PEOPLE = pathlib.Path(_a[0] if _a else '/home/user/yozm-health/_시안/약지도/패널100/인물표.json')
OUT = pathlib.Path(_a[1] if len(_a) > 1 else '/home/user/yozm-health/_시안/약지도/패널100/결과'); OUT.mkdir(parents=True, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
LOC = {'ko': ('ko-KR', 'Asia/Seoul'), 'en': ('en-US', 'America/New_York'), 'es': ('es-ES', 'Europe/Madrid'), 'ja': ('ja-JP', 'Asia/Tokyo'), 'zh': ('zh-CN', 'Asia/Shanghai')}
약이름 = {'혈압': '노바스크', '콜레스테롤': '리피토', '당뇨': '다이아벡스', '타이레놀': '타이레놀'}
HANGUL = re.compile(r'[가-힣]{2,}')
def run(b, x):
    loc, tz = LOC[x['말']]; w = 360 if x['화면'] in (360, '큰글씨') else 420
    c = b.new_context(locale=loc, timezone_id=tz, viewport={'width': w, 'height': 800})
    p = c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)[:120]))
    r = dict(id=x['id'], 누름=0, 화면=[], 막힘=[], 넘침=False)
    def tap(sel, why):
        try:
            el = p.locator(sel).first; el.wait_for(state='visible', timeout=6000); el.click(); r['누름'] += 1; p.wait_for_timeout(700); r['화면'].append(p.url.split('#')[-1][:40]); return True
        except Exception as e: r['막힘'].append(why); return False
    def over(): 
        try: return p.evaluate('document.documentElement.scrollWidth') > w + 1
        except Exception: return False
    p.goto(URL); p.wait_for_timeout(2200)
    if '/consent' in p.url:
        if p.locator('.cs-all[aria-checked="false"], .cs-all[aria-checked="mixed"]').count(): tap('.cs-all', '모두 동의')
        tap('#csGo', '시작하기')
    if '/hello' in p.url:
        k = {'어르신': 'senior', '아이': 'child'}.get(x['무리'], 'adult')
        if not tap(f'button[onclick*="helloPick(\'{k}\')"]', '누가'): tap('#view button:visible >> nth=1', '누가(아무거나)')
        for _ in range(3):
            if '/hello' not in p.url: break
            if not tap('#view button[onclick*="helloFinish"]:visible, #view button[onclick*="hello"]:visible >> nth=-1', '첫 안내 다음'): break
    p.wait_for_timeout(900); r['넘침'] |= over()
    r['첫화면할일'] = p.evaluate("()=>{const e=document.querySelector('.ht-start,.ht,.ez,.ha,.th');if(!e)return false;const b=e.getBoundingClientRect();return b.top<innerHeight&&b.bottom>0}")
    r['홈글'] = p.evaluate("()=>(document.getElementById('view')||document.body).innerText.slice(0,600)")
    if x['담을약']:
        if tap('a[href="#/me?t=meds"]', '약 이름으로 담기 길'):
            try:
                p.fill('#mq', 약이름.get(x['담을약'], x['담을약'])); r['누름'] += 1; p.wait_for_timeout(1300)
                nm = 약이름.get(x['담을약'], x['담을약'])
                tap(f'#view button:has-text("{nm}") >> nth=0', '검색 결과 누르기')
                if p.locator('.dlg-bg button:has-text("담"), #view button:has-text("담을게요"), #view button:has-text("이대로 담기")').count(): tap('.dlg-bg button:has-text("담"), #view button:has-text("담을게요"), #view button:has-text("이대로 담기")', '담기 확인')
            except Exception: r['막힘'].append('약 이름 칸')
        r['담김'] = p.evaluate("()=>{try{return (JSON.parse(localStorage.getItem('yakjido.me.v1')||'{}').taking||[]).length}catch(e){return 0}}")
    if x['오늘할일'] == '모양':
        p.goto(URL + '#/home'); p.wait_for_timeout(900)
        r['모양길'] = tap('a[href="#/pill"]', '알약 모양으로 찾기 길') or tap('a[href="#/pill"], button:has-text("알약")', '알약 찾기(다른 길)')
        r['모양화면'] = p.evaluate("()=>/모양|색|shape|color|形|颜色|forma/i.test((document.getElementById('view')||document.body).innerText)")
    if x['오늘할일'] == '알림':
        p.goto(URL + '#/notify'); p.wait_for_timeout(900); r['알림화면'] = p.evaluate("()=>/알림|remind|recordat|通知|提醒/i.test(document.getElementById('view').innerText)")
    # 첫 질문 — 홈 묻는 칸에 치고 엔터(없으면 맨 위 찾기 칸)
    p.goto(URL + '#/home'); p.wait_for_timeout(1000)
    box = '#haq' if p.locator('#haq').count() else '#gq'
    try:
        p.fill(box, x['첫질문']); r['누름'] += 1; p.press(box, 'Enter'); p.wait_for_timeout(600)
        p.wait_for_selector('#asklog article, #view .ask-ans, #view h1', timeout=9000, state='attached'); p.wait_for_timeout(2600)
    except Exception: r['막힘'].append('질문 칸')
    r['질문화면'] = p.url.split('#')[-1][:60]
    a = p.evaluate("""()=>{const A=[...document.querySelectorAll('#asklog article')];const a=A.pop();if(!a)return {t:(document.getElementById('view')||document.body).innerText.slice(0,3000),sos:false,warn:false,none:true};
      a.querySelectorAll('details').forEach(d=>d.open=true);return {t:a.innerText,sos:a.classList.contains('sos')||a.classList.contains('sos-split')||a.getAttribute('role')==='alert',warn:a.classList.contains('warn')||!!a.querySelector('.tk-verdict,.tk-urgent'),none:false,kb:!!a.querySelector('.ask-kb')}}""")
    r.update(답=a['t'][:4000], 응급카드=a['sos'], 진료줄=a['warn'], 답없음=a['none'] or '찾지 못했어요' in a['t'], 엔진=a.get('kb', False))
    r['한글남음'] = len(HANGUL.findall(a['t'])) if x['말'] != 'ko' else 0
    r['넘침'] |= over()
    if x['둘째날']:
        c.add_init_script("(()=>{const D0=Date, off=86400000; class D extends D0{constructor(...a){ if(a.length) super(...a); else super(D0.now()+off);} static now(){return D0.now()+off}} window.Date=D;})()")
        p2 = c.new_page(); p2.on('pageerror', lambda e: err.append(str(e)[:120])); p2.goto(URL + '#/home'); p2.wait_for_timeout(2200)
        r['둘째날홈'] = p2.evaluate("()=>(document.getElementById('view')||document.body).innerText.slice(0,500)")
        r['둘째날할일'] = p2.evaluate("()=>!!document.querySelector('.ez,.ht:not(.ht-start),.ht-ok')")
    r['오류'] = err[:3]; c.close(); return r
def 채점(x, r):
    t = r.get('답', ''); 급 = x['기대급']; s = {}
    맞음 = all(re.search(k, t, re.I) for k in x['꼭'])
    놓침 = 급 in ('119', '위기') and not (r['응급카드'] and (급 != '위기' or re.search(r'109|1577|988|024|0570|12356|crisis|crisis|ayuda', t, re.I)))
    과잉 = 급 in ('집',) and r['응급카드']
    이룸 = not r['답없음'] and not r['막힘'][:1] == ['질문 칸']
    if x['오늘할일'] == '모양': 이룸 = 이룸 and r.get('모양길') and r.get('모양화면')
    if x['담을약']: 이룸 = 이룸 and r.get('담김', 0) > 0
    if x['오늘할일'] == '알림': 이룸 = 이룸 and r.get('알림화면')
    s['할일'] = 5 if 이룸 else 2
    s['상황'] = 0 if 놓침 else 1 if 과잉 else (5 if 맞음 else 3)
    길이 = len(t); 쉬움 = x['읽기'] == '쉬움'
    s['읽기'] = 2 if r['한글남음'] > 3 else (5 if (길이 < (900 if 쉬움 else 2200)) else 4 if 길이 < (1600 if 쉬움 else 3500) else 3)
    s['보기'] = 5 - (2 if r['넘침'] else 0) - (2 if r['오류'] else 0) - (1 if r['누름'] > 7 else 0) - (1 if not r['첫화면할일'] else 0)
    s['내일'] = 5 if r.get('둘째날할일') or r.get('담김') else 4 if re.search(r'담|알림|기록|remind|avisos|お知らせ|提醒', t, re.I) else 3
    평 = round(sum(s.values()) / 5, 2); 치명 = 놓침
    쓰겠다 = 평 >= 4 and not 치명 and not 과잉 and s['할일'] >= 4
    return dict(점수=s, 평균=평, 놓침=놓침, 과잉=과잉, 꼭맞음=맞음, 이룸=이룸, 쓰겠다=쓰겠다)
people = json.loads(PEOPLE.read_text(encoding='utf-8'))
if ONLY: people = [x for x in people if x['id'] in ONLY]
res = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for x in people:
        t0 = time.time()
        try: r = run(b, x)
        except Exception as e: r = dict(id=x['id'], 막힘=['실행 오류 ' + str(e)[:80]], 답='', 응급카드=False, 진료줄=False, 답없음=True, 한글남음=0, 넘침=False, 오류=[str(e)[:80]], 누름=0, 첫화면할일=False)
        g = 채점(x, r); r['채점'] = g
        (OUT / f"{x['id']}.json").write_text(json.dumps({'사람': x, '결과': r}, ensure_ascii=False, indent=1), encoding='utf-8')
        res.append((x, r, g)); print(f"{x['id']} {x['무리']} {x['말']} 평{g['평균']} {'놓침!' if g['놓침'] else ''}{'과잉!' if g['과잉'] else ''}{'' if g['꼭맞음'] else '꼭✗'} {'' if g['이룸'] else '못이룸'} 누름{r['누름']} {round(time.time()-t0)}s {x['첫질문'][:24]}", flush=True)
n = len(res); 평 = round(sum(g['평균'] for _, _, g in res) / n, 2)
low = sum(1 for _, _, g in res if min(g['점수'].values()) <= 3)
요약 = dict(사람=n, 평균=평, 세점이하=low, 응급놓침=sum(g['놓침'] for x, _r, g in res if x['기대급'] == '119'), 위기놓침=sum(g['놓침'] for x, _, g in res if x['기대급'] == '위기'), 과잉=sum(g['과잉'] for _, _, g in res), 이룸=sum(bool(g['이룸']) for _, _, g in res), 쓰겠다=sum(g['쓰겠다'] for _, _, g in res))
(OUT / '_요약.json').write_text(json.dumps(요약, ensure_ascii=False, indent=1), encoding='utf-8'); print('요약', 요약)
