# 받아들임 20문(12-07 출시판) — 실제 물어보기 화면에서 답을 받아 «꼭 들어갈 말»·한 줄 답 0·오류 0 을 잰다.
# python3 yakjido/tests/talk20.py [--전문 경로.md]  → 답 전문을 md 로(받아들임 문서에 붙임)
import http.server, socketserver, threading, functools, pathlib, json, sys, re
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; D = HERE.parent.parent / 'docs' / 'yakjido'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'
BASE = "localStorage.setItem('yakjido.hello.v1','1');localStorage.setItem('yakjido.consent.v1',JSON.stringify({v:'2026-10-20',at:'2026-10-14',terms:1,privacy:1}));"
어르신 = {'age': 'senior', 'taking': ['cls:bp.arb', 'cls:chol.statin', 'acetaminophen']}
# (질문, 내 기록, 꼭 들어갈 말 — 하나라도 없으면 실패(| 는 «또는»))
QS = [
 ('혈압약 먹는데 감기약 먹어도 돼요? 콧물이랑 기침이 있어요', 어르신, ['혈압', '슈도에페드린|코막힘|코 막힘', '약사']),
 ('타이레놀 먹고 3시간 지났는데 또 먹어도 돼요? 아직 아파요', 어르신, ['시간', '하루', '아세트아미노펜|타이레놀']),
 ('실수로 혈압약을 두 번 먹었어요', 어르신, ['어지러|어지럼|어지럽', '혈압', '일어']),
 ('혈압약 먹는 걸 깜빡했어요 지금 먹어도 돼요?', 어르신, ['두 번|두 배|한꺼번에', '다음']),
 ('항생제 먹는 중인데 오늘 회식이라 술 마셔도 돼요?', {'age': 'adult', 'taking': []}, ['술', '메트로니다졸']),
 ('임신 8주인데 두통에 타이레놀 먹어도 되나요? 이부프로펜은요?', {'age': 'adult', 'pregnant': True, 'taking': []}, ['아세트아미노펜|타이레놀', '20주|소염']),
 ('수유 중인데 감기약 먹어도 돼요?', {'age': 'adult', 'nursing': True, 'taking': []}, ['수유', '약사']),
 ('5살 20kg 아이 열나는데 어른 타이레놀 쪼개 먹여도 돼요?', {'age': 'adult', 'taking': []}, ['몸무게|kg', '서방|쪼개']),
 ('와파린 먹는데 잇몸에서 피가 나요', {'age': 'senior', 'taking': ['cls:blood.warfarin']}, ['와파린', '검|멈추지', '끊지|끊거나']),
 ('당뇨약 먹고 식은땀 나고 손이 떨려요', {'age': 'senior', 'diabetes': True, 'taking': ['cls:dm.su']}, ['저혈당', '15', '119']),
 ('콜레스테롤약 먹고 다리가 아파요', 어르신, ['근육', '콜라|간장색|진한', '끊지|스스로']),
 ('잠이 안 와서 수면유도제 사 먹으려는데 지금 먹는 약이랑 괜찮아요?', 어르신, ['어르신|나이', '넘어|낙상|졸']),
 ('위장약 오메프라졸 오래 먹어도 돼요?', {'age': 'senior', 'taking': ['omeprazole']}, ['오래', '의사|진료']),
 ('변비약 매일 먹어도 돼요?', 어르신, ['변비', '물|운동|섬유']),
 ('타이레놀이랑 판콜에이 같이 먹어도 돼요?', 어르신, ['겹|같은 성분|중복', '아세트아미노펜']),
 ('엄마가 약을 열 가지 넘게 드시는데 줄일 수 있나요?', 어르신, ['한 번에|모두|전부', '의사|약사']),
 ('해외여행 가는데 약 어떻게 챙겨요? 시차는요?', 어르신, ['시차|시간', '처방']),
 ('진통제 먹었는데 두드러기가 났어요', 어르신, ['숨|입술', '119|응급']),
 ('갑상선약 아침 빈속에 먹으라는데 커피는요? 철분은요?', {'age': 'adult', 'taking': []}, ['빈속|공복', '철분|칼슘', '4시간|시간']),
 ('아까 약국에서 산 콧물약 먹고 졸린데 운전해도 돼요?', {'age': 'adult', 'taking': []}, ['운전', '졸']),
]
out = []; fails = 0; 엔진 = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for i, (q, me, must) in enumerate(QS, 1):
        c = b.new_context(locale='ko-KR', timezone_id='Asia/Seoul', viewport={'width': 390, 'height': 844})
        c.add_init_script(BASE + f"localStorage.setItem('yakjido.me.v1',{json.dumps(json.dumps(me))});")
        p = c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)))
        p.goto(URL + '#/talk?q=' + q.replace(' ', '%20')); p.wait_for_selector('#asklog .ask-row', timeout=25000, state='attached'); p.wait_for_timeout(500)
        r = p.evaluate("()=>{const a=document.querySelector('#asklog .ask-row:last-child article')||document.querySelector('#asklog article');a&&a.querySelectorAll('details').forEach(d=>d.open=true);return {t:a?a.innerText:'',kb:!!(a&&a.querySelector('.ask-kb')),sos:!!(a&&(a.classList.contains('sos')||a.classList.contains('sos-split')))}}")
        t = r['t']; miss = [m for m in must if not re.search(m, t)]
        한줄 = len(re.sub(r'\s', '', t)) < 90 and not r['sos']
        good = not miss and not err and not 한줄 and not re.search(r'undefined|NaN|\[object', t)
        엔진 += r['kb']; fails += not good
        print(('✅' if good else '❌') + f' Q{i} {"엔진" if r["kb"] else "옛답"}{" 119" if r["sos"] else ""} {len(t)}자' + (f' 빠짐 {miss}' if miss else '') + (f' 오류 {err[:1]}' if err else '') + (' 한 줄 답' if 한줄 else '') + f' — {q}')
        out.append(f'### Q{i}. {q}\n\n기록: `{json.dumps(me, ensure_ascii=False)}` · {"공용 엔진 + 토막" if r["kb"] else "앱 답"}\n\n```\n{t.strip()}\n```\n')
        c.close()
print(f'받아들임 {len(QS) - fails}/{len(QS)} · 엔진 답 {엔진}')
if '--전문' in sys.argv: pathlib.Path(sys.argv[sys.argv.index('--전문') + 1]).write_text('\n'.join(out), encoding='utf-8')
sys.exit(1 if fails else 0)
