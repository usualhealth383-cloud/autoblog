# 지식 DB 연결 다섯 칸(yozm-health docs/shared/지식DB_연결규약.md) — 약지도 판. python3 yakjido/tests/kb.py [yozm-health 경로]
# ① 토막: 묶음에 약지도 토막이 있다 ② 묶음: yakjido/tomak.json 판 = yozm-health med/약손_앱/토막.json 판(있을 때)
# ③ 엔진: yakjido/sangdam.js 판 = yozm-health _도구/상담_부품.js 판 ④ 안전 바닥: 공용 위험 말(앱 어른·곁에 줄) 화면 급 약함 0 ⑤ 받아들임: tests/talk20.py
import json, pathlib, re, sys, subprocess
R = pathlib.Path(__file__).resolve().parents[2]; Y = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/yozm-health')
f = 0
def ok(c, t):
    global f; f += not c; print(('✅ ' if c else '❌ ') + t)
T = json.loads((R / 'yakjido' / 'tomak.json').read_text(encoding='utf-8'))
ok(T.get('앱') == '약지도' and len(T.get('토막', [])) >= 60, f"① 토막 {len(T.get('토막', []))}개 · 앱 {T.get('앱')}")
판 = lambda p: (re.search(r"const 판 = '([^']+)'", p.read_text(encoding='utf-8')) or [None, None])[1]
ok(판(R / 'yakjido' / 'sangdam.js') is not None, f"③ 엔진 판 {판(R / 'yakjido' / 'sangdam.js')}")
if Y.exists():
    Yt = Y / 'med' / '약손_앱' / '토막.json'
    if Yt.exists(): ok(json.loads(Yt.read_text(encoding='utf-8'))['판'] == T['판'], f"② 묶음 판 {T['판']} = yozm-health {json.loads(Yt.read_text(encoding='utf-8'))['판']}")
    ok(판(Y / '_도구' / '상담_부품.js') == 판(R / 'yakjido' / 'sangdam.js'), f"③ 엔진 판 = yozm-health {판(Y / '_도구' / '상담_부품.js')}")
else: print('… yozm-health 없음 — ②③ 대조는 건너뜀')
ok((R / 'docs' / 'yakjido' / 'data' / 'tomak.json').exists() and (R / 'docs' / 'yakjido' / 'sangdam.js').exists(), '배포본에 토막·엔진이 들어감')
print('④ 안전 바닥 → tests/risk.py · ⑤ 받아들임 → tests/talk20.py')
sys.exit(1 if f else 0)
