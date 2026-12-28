#!/usr/bin/env python3
"""박찬 통합과학 학원 홈페이지 시안 7 — 메디나눔(medinanum.com) 디자인 언어(Pretendard·부드러운 카드·남색 패널·질문 상자).
사용: python3 build.py → index.html"""
import html, json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
B = 'https://blog.naver.com/parkchan3577/'
e = html.escape

CHK = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'

CLASSES = [
 dict(id='c-mid', g='mid', name='중등부 겨울 특강반', who='목 · 토 · 겨울방학 개강', tag=('w', '겨울방학 모집'),
      line='외우는 과학이 아니라 「왜 그런지」가 보이는 과학. 기본 개념과 원리부터 차근차근 다집니다.',
      times=[('목요반', '오후 2시 ~ 5시'), ('토요반', '오후 1시 ~ 4시')], note='겨울방학 개강',
      pts=['기본 개념과 원리 중심 강의', '그래프 · 실험 · 자료를 스스로 설명할 때까지', '꼼꼼한 학생 관리'], link=B + '224480078542', open=True),
 dict(id='c-mid2', g='mid', name='중등부 내신반', who='새 학기 · 학교 시험 대비', tag=('s', '새 학기'),
      line='겨울 특강에서 다진 개념으로 학교 시험과 수행평가를 준비합니다.',
      times=[('수업 시간', '새 학기 시작 전에 안내해 드립니다')], note='',
      pts=['학교 교과서와 시험 범위에 맞춘 정리', '수행평가 · 탐구 보고서 쓰는 법'], link=None),
 dict(id='c-h1p', g='high', name='고1 예비반', who='현 중3 · 일요반 · 기존 반 · 겨울 수요반', tag=('w', '겨울방학 모집'),
      line='고1 내신부터 고3 수능까지 이어지는 통합과학을 처음부터 차근차근 공부합니다.',
      times=[('일요반', '오후 1시 ~ 4시 · 처음부터'), ('기존 반', '화 · 수 · 금 오후 5시 30분 · 물질과 규칙성부터'), ('겨울 수요반', '오후 2시 ~ 5시 · 처음부터')], note='',
      pts=['개념 위주의 이해 중심 강의', '사고력 · 응용력을 키우는 문제 풀이', 'EBS 강의실 같은 집중 수업'], link=B + '224480077519'),
 dict(id='c-h1', g='high', name='고1 내신반', who='새 학기 고1 · 학교별 내신', tag=('s', '새 학기'),
      line='학교별 시험 범위에 맞춰 통합과학 내신을 준비합니다.',
      times=[('수업 시간', '새 학기 시작 전에 안내해 드립니다')], note='',
      pts=['학교 교과서 · 기출 중심 정리', '시험 전 범위 다시 보기'], link=None),
 dict(id='c-h3', g='high', name='고3 수능 준비반', who='현 고2 · 토 · 일 오후 4시 ~ 7시', tag=None,
      line='2028학년도 첫 통합과학 수능. 이론 정리부터 EBS 연계 교재까지 계획대로 갑니다.',
      times=[('토요반', '오후 4시 ~ 7시'), ('일요반', '오후 4시 ~ 7시')], note='',
      pts=['12월 ~ 2월 통합과학 이론 정리', '3월 ~ 5월 EBS 수능특강 · 수능완성', '6월 모의평가 결과를 보고 다음 계획'], link=B + '224480078183'),
]

ANS = {
 'm1': [dict(id='c-mid', k='w', when='겨울방학', name='중등부 겨울 특강반', time='목 오후 2시 ~ 5시 · 토 오후 1시 ~ 4시'),
        dict(id='c-mid2', k='s', when='새 학기', name='중등부 내신반', time='학교 시험 · 수행평가 대비')],
 'm3': [dict(id='c-h1p', k='w', when='겨울방학', name='고1 예비반', time='일 오후 1시 ~ 4시 · 겨울 수요반 오후 2시 ~ 5시'),
        dict(id='c-h1', k='s', when='새 학기', name='고1 내신반', time='학교별 통합과학 내신 대비')],
 'h2': [dict(id='c-h3', k='n', when='지금', name='고3 수능 준비반', time='토 · 일 오후 4시 ~ 7시 · 2028 수능 대비')],
}
ANS['m2'] = ANS['m1']

WAYS = [
 ('개념과 원리 중심', '용어를 외우기 전에 현상이 왜 일어나는지부터 함께 따라갑니다.', '<circle cx="12" cy="10" r="5.5"/><path d="M9.5 18h5M10.5 21h3"/>'),
 ('스스로 설명하는 힘', '그래프 한 장, 실험 하나를 학생이 자기 말로 설명할 때까지 다집니다.', '<path d="M4 20h16M7 16v-4M12 16V8M17 16v-6"/>'),
 ('EBS 강의실 같은 집중', '짧고 분명한 설명과 바로 이어지는 문제 풀이로 수업 시간을 알차게 씁니다.', '<rect x="3.5" y="5" width="17" height="11" rx="2"/><path d="M9 20h6M12 16v4"/>'),
 ('원장 직강 · 학생 관리', '원장이 맡을 수 있는 반만 열어, 어디에서 막히는지 끝까지 함께 찾습니다.', '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c1-4 3.6-6 7-6s6 2 7 6"/>'),
]

# 주간 시간표: (요일 0=월, 시작, 끝 or None, 긴 이름, 짧은 이름, 색)
WK = [(6, 13, 16, '고1 예비 · 일요반', '고1', 'b'), (1, 17.5, None, '고1 예비 · 기존 반', '고1', 'b'), (2, 17.5, None, '고1 예비 · 기존 반', '고1', 'b'),
      (4, 17.5, None, '고1 예비 · 기존 반', '고1', 'b'), (2, 14, 17, '고1 예비 · 겨울 수요반', '고1', 'b2'), (3, 14, 17, '중등부 특강', '중등', 'g'),
      (5, 13, 16, '중등부 특강', '중등', 'g'), (5, 16, 19, '고3 수능 준비', '고3', 'n'), (6, 16, 19, '고3 수능 준비', '고3', 'n')]
DAYS = ['월', '화', '수', '목', '금', '토', '일']
H0, H1 = 13, 20

def hm(x):
    h = int(x) - 12
    return f'{h}시 30분' if x % 1 else f'{h}시'

def tt():
    pct = lambda x: (x - H0) / (H1 - H0) * 100
    days = ''.join(f'<div class="day{" we" if i >= 5 else ""}" style="grid-column:{i + 2}">{d}</div>' for i, d in enumerate(DAYS))
    hrs = ''.join(f'<div class="hr" style="top:{pct(h):.3f}%"><span>{h - 12}시</span></div>' for h in range(H0, H1 + 1))
    lanes = []
    for i in range(7):
        bl = []
        for d, s, t, n, sn, c in WK:
            if d != i: continue
            end = t or s + 1.5
            when = f'{hm(s)} ~ {hm(t)}' if t else f'{hm(s)} 시작'
            bl.append(f'<div class="blk {c}{"" if t else " open"}" style="top:{pct(s):.3f}%;height:{pct(end) - pct(s):.3f}%"><b class="f">{e(n)}</b><b class="s">{e(sn)}</b><span>{e(when)}</span></div>')
        lanes.append(f'<div class="lane" style="grid-column:{i + 2}">{"".join(bl)}</div>')
    return f'<div class="ttgrid" role="img" aria-label="한 주 강의 시간표">{days}<div class="hours">{hrs}</div>{"".join(lanes)}</div>'

def rows(g):
    out = []
    for c in [x for x in CLASSES if x['g'] == g]:
        tag = f'<span class="tag {c["tag"][0]}">{e(c["tag"][1])}</span>' if c['tag'] else '<span></span>'
        slots = ''.join(f'<div class="slot"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in c['times'])
        pts = ''.join(f'<li>{CHK}{e(p)}</li>' for p in c['pts'])
        more = f'<a class="btn ghost" href="{c["link"]}">블로그에서 자세히</a>' if c['link'] else ''
        head = '수업 시간' + (f' · {e(c["note"])}' if c['note'] else '')
        out.append(f'''<details class="cls" id="{c['id']}"{' open' if c.get('open') else ''}><summary><span class="nm"><b>{e(c['name'])}</b><small>{e(c['who'])}</small></span>{tag}<span class="pm" aria-hidden="true"></span></summary>
<div class="body"><p class="ln">{e(c['line'])}</p><div><h4>{head}</h4><div class="slots">{slots}</div></div><div><h4>이렇게 가르칩니다</h4><ul class="points">{pts}</ul></div>
<div class="acts"><a class="btn" href="tel:0532133577">이 반 상담하기</a>{more}</div></div></details>''')
    return ''.join(out)

def ways():
    return ''.join(f'<div class="way"><i aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg></i><b>{e(t)}</b><p>{e(d)}</p></div>' for t, d, p in WAYS)

SCENE = '''<svg class="scene" viewBox="0 0 1440 230" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6F8FA"/><stop offset="1" stop-color="#EAF1F7"/></linearGradient></defs>
<rect width="1440" height="230" fill="url(#sky)"/>
<path d="M0 150 C 180 110, 330 120, 470 140 S 760 100, 900 128 S 1200 96, 1440 132 L1440 230 L0 230Z" fill="#DCE9E1"/>
<path d="M0 182 C 220 150, 420 168, 610 176 S 980 146, 1180 168 S 1360 160, 1440 166 L1440 230 L0 230Z" fill="#C9DFD1"/>
<path d="M0 210 C 300 192, 600 204, 860 200 S 1260 190, 1440 198 L1440 230 L0 230Z" fill="#B7D3C1"/>
<g transform="translate(212 96)"><path d="M14 0h18M17 0v22L4 52a5 5 0 0 0 4.6 7h28.8a5 5 0 0 0 4.6-7L29 22V0" fill="#fff" stroke="#9FB4C8" stroke-width="2.5" stroke-linejoin="round"/><path d="M9 42h28l4 10a3 3 0 0 1-2.8 4.2H7.8A3 3 0 0 1 5 52z" fill="#8FD0B5"/><circle cx="20" cy="47" r="2.6" fill="#fff" opacity=".8"/><circle cx="28" cy="51" r="1.8" fill="#fff" opacity=".8"/></g>
<g transform="translate(1150 54)"><circle cx="26" cy="26" r="20" fill="#F7D79A"/><ellipse cx="26" cy="27" rx="38" ry="9" fill="none" stroke="#E5B864" stroke-width="3" transform="rotate(-14 26 27)"/><circle cx="20" cy="20" r="4" fill="#fff" opacity=".45"/></g>
<g transform="translate(560 40)" fill="none" stroke="#A9BEE6" stroke-width="2.4"><ellipse cx="24" cy="24" rx="24" ry="9"/><ellipse cx="24" cy="24" rx="24" ry="9" transform="rotate(60 24 24)"/><ellipse cx="24" cy="24" rx="24" ry="9" transform="rotate(120 24 24)"/><circle cx="24" cy="24" r="4.5" fill="#6F93DA" stroke="none"/></g>
<g transform="translate(905 92)"><path d="M0 0v22a16 16 0 0 0 32 0V0" fill="none" stroke="#E58C7A" stroke-width="10"/><rect x="-5" y="-6" width="10" height="10" fill="#C7D0DA"/><rect x="27" y="-6" width="10" height="10" fill="#C7D0DA"/></g>
<g transform="translate(380 140)"><path d="M10 34V12" stroke="#5E9C7C" stroke-width="2.4"/><path d="M10 20c-8-1-11-7-10-12 6 0 10 5 10 12zM10 16c6-2 10-7 9-12-6 1-9 6-9 12z" fill="#7DBB98"/></g>
<g transform="translate(1290 150)"><path d="M10 30V10" stroke="#5E9C7C" stroke-width="2.4"/><path d="M10 16c-8-1-11-7-10-12 6 0 10 5 10 12z" fill="#7DBB98"/><circle cx="10" cy="7" r="5" fill="#F3B6A8"/></g>
<g fill="#fff" opacity=".9"><circle cx="760" cy="168" r="3"/><circle cx="1040" cy="150" r="2.5"/><circle cx="150" cy="172" r="2.5"/></g>
</svg>'''

MAP = '''<svg viewBox="0 0 520 250" role="img" aria-label="월성 CGV 옆 그루타워 5층 그림">
<rect width="520" height="250" fill="#EEF3EF"/>
<rect x="0" y="206" width="520" height="44" fill="#DDE5DF"/>
<rect x="0" y="224" width="520" height="4" fill="#fff"/>
<g><rect x="62" y="78" width="150" height="128" rx="6" fill="#D6DCE6"/><rect x="62" y="78" width="150" height="30" rx="6" fill="#B33A3A"/><text x="137" y="99" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" font-family="Pretendard Variable,Pretendard,sans-serif">CGV</text>
<g fill="#C3CAD6"><rect x="80" y="124" width="30" height="20" rx="3"/><rect x="122" y="124" width="30" height="20" rx="3"/><rect x="164" y="124" width="30" height="20" rx="3"/><rect x="80" y="158" width="30" height="20" rx="3"/><rect x="164" y="158" width="30" height="20" rx="3"/></g></g>
<g><rect x="250" y="30" width="190" height="176" rx="8" fill="#fff" stroke="#C9D3DE" stroke-width="2"/>
<g fill="#E6ECF3"><rect x="268" y="50" width="154" height="18" rx="3"/><rect x="268" y="102" width="154" height="18" rx="3"/><rect x="268" y="128" width="154" height="18" rx="3"/><rect x="268" y="154" width="154" height="18" rx="3"/></g>
<rect x="268" y="76" width="154" height="18" rx="3" fill="#2457C5"/><text x="345" y="89.5" text-anchor="middle" font-size="12" font-weight="800" fill="#fff" font-family="Pretendard Variable,Pretendard,sans-serif">5층 · 박찬 통합과학 학원</text>
<rect x="326" y="180" width="38" height="26" rx="3" fill="#C9D3DE"/><text x="345" y="22" text-anchor="middle" font-size="14" font-weight="800" fill="#142030" font-family="Pretendard Variable,Pretendard,sans-serif">그루타워</text></g>
<g transform="translate(450 54)"><path d="M14 0a14 14 0 0 1 14 14c0 10-14 26-14 26S0 24 0 14A14 14 0 0 1 14 0z" fill="#D9472B"/><circle cx="14" cy="14" r="5" fill="#fff"/></g>
</svg>'''

page = (HERE / 'tpl.html').read_text(encoding='utf-8')
for k, v in {'{{MID}}': rows('mid'), '{{HIGH}}': rows('high'), '{{TT}}': tt(), '{{WAYS}}': ways(), '{{SCENE}}': SCENE, '{{MAP}}': MAP,
             '{{ANS}}': json.dumps(ANS, ensure_ascii=False)}.items():
    page = page.replace(k, v)
(HERE / 'index.html').write_text(page, encoding='utf-8')
print('ok', len(page))
