#!/usr/bin/env python3
"""박찬 통합과학 학원 홈페이지 짓기. 사용: python3 build.py → dist/index.html (+ dist/img)
- 반·시간: 아래 CLASSES(올라간 블로그 글·원장님 확인 값만).   - 공지사항: content/notices.json (맨 위가 최신, pin 은 홈에도 보임)
- 글: content/posts.json (import_blog.py 가 블로그에서 옮김).   - 틀: tpl.html
화면은 모두 미리 그려 넣고(자바스크립트가 꺼져도 글이 보인다) 스크립트는 탭 바꾸기와 학년 고르기만 한다."""
import html, json, pathlib, re, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
e = html.escape
TEL, TELH = '053-213-3577', 'tel:0532133577'
NMAP = 'https://map.naver.com/p/entry/place/1297678376'

CLASSES = {
 'mid': dict(name='중등부 겨울 특강반', who='중1 · 중2', what='기본 개념과 원리를 탄탄히 다지는 반입니다.',
             times=[('목요반', '오후 2시 ~ 5시', ''), ('토요반', '오후 1시 ~ 4시', '')],
             next='겨울방학에 개강합니다. 새 학기에는 중등부 내신반으로 이어집니다.'),
 'h1p': dict(name='고1 예비반', who='중3', what='통합과학을 처음부터 차근차근 공부하는 반입니다.',
             times=[('일요반', '오후 1시 ~ 4시', '처음부터'), ('수요반', '오후 2시 ~ 5시', '겨울방학 · 처음부터'), ('기존 반', '오후 5시 30분', '화요반 · 수요반 · 금요반')],
             next='새 학기에는 고1 통합과학 학교별 내신반이 열립니다.'),
 'h3': dict(name='고3 수능 준비반', who='고2', what='2028학년도 첫 통합과학 수능을 준비하는 반입니다.',
            times=[('토요반', '오후 4시 ~ 7시', ''), ('일요반', '오후 4시 ~ 7시', '')], next=''),
}
GRADES = [('m1', '중1', 'mid'), ('m2', '중2', 'mid'), ('m3', '중3', 'h1p'), ('h2', '고2', 'h3')]
# 한 주 시간표: 요일 → (시간, 반, 덧말)
WEEK = [('월', []), ('화', [('오후 5시 30분', '고1 예비반', '기존 반')]),
        ('수', [('오후 2시 ~ 5시', '고1 예비반', '겨울방학 수요반'), ('오후 5시 30분', '고1 예비반', '기존 반')]),
        ('목', [('오후 2시 ~ 5시', '중등부 겨울 특강반', '')]), ('금', [('오후 5시 30분', '고1 예비반', '기존 반')]),
        ('토', [('오후 1시 ~ 4시', '중등부 겨울 특강반', ''), ('오후 4시 ~ 7시', '고3 수능 준비반', '')]),
        ('일', [('오후 1시 ~ 4시', '고1 예비반', '일요반'), ('오후 4시 ~ 7시', '고3 수능 준비반', '')])]
# 메뉴: (묶음, [(id, 아이콘, 이름, 제목 아래 한 줄)])
MENU = [('', [('home', 'home', '홈', '')]),
        ('수업', [('classes', 'list', '반 안내', '학년별 반과 수업 시간입니다. 반 이름을 누르면 안내 글이 열립니다.'),
                  ('timetable', 'cal', '강의 시간표', '요일별 수업 시간입니다.')]),
        ('소식', [('guide', 'compass', '통합과학 안내', '누가 공부하고, 어느 시험에 쓰이고, 왜 중요한지 정리했습니다.'),
                  ('notice', 'bell', '공지사항', '개강 · 모집 · 휴강 소식을 알려 드립니다.'),
                  ('stories', 'book', '통합과학 이야기', '학부모님들이 자주 물으시는 것을 글로 풀었습니다.')]),
        ('학원', [('about', 'user', '원장 인사말', ''), ('map', 'pin', '오시는 길 · 상담', '')])]
ICON = {'home': '<path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6h-6v6H5a1 1 0 0 1-1-1z"/>',
        'list': '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
        'cal': '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
        'bell': '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
        'book': '<path d="M5 4h10a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10"/>',
        'compass': '<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
        'user': '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c1-4 3.6-6 7-6s6 2 7 6"/>',
        'pin': '<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
        'tel': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
        'back': '<path d="M15 5l-7 7 7 7"/>', 'go': '<path d="M9 5l7 7-7 7"/>'}
def ic(n, cls=''): return f'<svg class="ic {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'

posts = json.loads((HERE / 'content' / 'posts.json').read_text(encoding='utf-8'))
notices = json.loads((HERE / 'content' / 'notices.json').read_text(encoding='utf-8'))
P = {p['id']: p for p in posts}
def dot(d): y, m, dd = d.split('-'); return f'{y}. {int(m)}. {int(dd)}.'
def md(s): return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', e(s, quote=False))
CALL = f'<a class="call" href="{TELH}">{ic("tel")}전화로 상담하기 <span>{TEL}</span></a>'

def times(c): return ''.join(f'<li><b>{e(a)}</b><span>{e(b)}{f"<small>{e(n)}</small>" if n else ""}</span></li>' for a, b, n in c['times'])

def nav():
    out = []
    for g, items in MENU:
        if g: out.append(f'<div class="ng">{g}</div>')
        for vid, icon, label, _ in items:
            out.append(f'<a class="nv{" on" if vid == "home" else ""}" data-v="{vid}" href="#{vid}">{ic(icon)}{label}</a>')
    return ''.join(out)

def vopen(vid, parent=None):
    for _, items in MENU:
        for v, _i, label, sub in items:
            if v == vid: return f'<section class="view" id="v-{vid}" data-nav="{vid}"><h1 class="vh">{label}</h1>' + (f'<p class="vs">{sub}</p>' if sub else '')
    return f'<section class="view" id="v-{vid}" data-nav="{parent}">'

def v_home():
    btn = ''.join(f'<button type="button" data-g="{g}" aria-pressed="false">{lab}</button>' for g, lab, _ in GRADES)
    pins = [n for n in notices if n.get('pin')] or notices[:1]
    nl = ''.join(f'<a class="nrow" href="#notice-{n["id"]}"><span><span class="chip{" hot" if n.get("pin") else ""}">{"중요" if n.get("pin") else e(n.get("tag", "공지"))}</span><b>{e(n["title"])}</b><small>{dot(n["date"])}</small></span>{ic("go")}</a>' for n in (pins + [n for n in notices if n not in pins])[:3])
    return f'''<section class="view on" id="v-home" data-nav="home">
<p class="eyebrow">대구 월성동 · 원장 직강</p>
<h1 class="q">학생이 지금<br>몇 학년인가요?</h1>
<div class="grades" id="grades" role="group" aria-label="학년 고르기">{btn}</div>
<p class="hint" id="hint">학년을 누르면 맞는 반과 수업 시간이 나옵니다. 한 번 더 누르면 닫힙니다.</p>
<div class="answer" id="answer" hidden aria-live="polite"></div>
<a class="jump" href="#classes">모든 반 한눈에 보기{ic("go")}</a>
<a class="why" href="#guide"><span><b>통합과학, 누가 · 언제 · 왜</b><small>2028학년도 수능부터 모든 수험생이 치르는 과목입니다</small></span>{ic("go")}</a>
<div class="blk"><div class="bh"><h2>공지사항</h2><a href="#notice">모두 보기</a></div>{nl}</div>
</section>'''

def v_classes():
    rows = ''.join(f'''<div class="row"><p class="g">{e(c["who"])}</p><div><h2><a href="#post-{k}">{e(c["name"])}</a></h2><p class="what">{e(c["what"])}</p><ul class="tl">{times(c)}</ul>{f'<p class="next">{e(c["next"])}</p>' if c["next"] else ""}<a class="more" href="#post-{k}">안내 글 읽기{ic("go")}</a></div></div>''' for k, c in CLASSES.items())
    return vopen('classes') + f'<div class="list">{rows}</div>{CALL}</section>'

def v_timetable():
    rows = ''
    for d, items in WEEK:
        cell = ''.join(f'<li><b>{e(t)}</b><span>{e(n)}{f"<small>{e(x)}</small>" if x else ""}</span></li>' for t, n, x in items) or '<li class="none">수업 없음</li>'
        rows += f'<div class="day{" off" if not items else ""}"><p class="dn">{d}</p><ul class="tl">{cell}</ul></div>'
    return vopen('timetable') + f'<div class="week">{rows}</div><p class="note">고1 예비반 기존 반(화요반 · 수요반 · 금요반)은 오후 5시 30분에 시작합니다. 새 학기 내신반 시간은 시작 전에 공지사항으로 알려 드립니다.</p>{CALL}</section>'

def nbody(n):
    """공지 한 건의 속 — 한 줄 설명, 「항목 · 내용」 줄, 덧붙임, 이어 볼 곳. (옛 꼴 body 줄 목록도 받는다)"""
    out = f'<p class="nl">{md(n["lead"])}</p>' if n.get('lead') else ''
    if n.get('rows'):
        out += '<dl class="nr">' + ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}{f"<small>{e(c)}</small>" if c else ""}</dd></div>' for a, b, c in n['rows']) + '</dl>'
    out += ''.join(f'<p class="nl">{md(x)}</p>' for x in n.get('body', []))
    if n.get('foot'): out += f'<p class="nf">{md(n["foot"])}</p>'
    if n.get('link'): out += f'<a class="more" href="{n["link"][0]}">{e(n["link"][1])}{ic("go")}</a>'
    return out

def v_notice():
    pins = [n for n in notices if n.get('pin')]
    top = ''.join(f'<article class="feat" id="notice-{n["id"]}"><p class="chips"><span class="chip hot">중요</span><span class="chip">{e(n.get("tag", "공지"))}</span><time>{dot(n["date"])}</time></p><h2>{e(n["title"])}</h2>{nbody(n)}</article>' for n in pins)
    rows = ''.join(f'<details class="ntc" id="notice-{n["id"]}"><summary><span><span class="chip">{e(n.get("tag", "공지"))}</span><b>{e(n["title"])}</b><small>{dot(n["date"])}</small></span><i aria-hidden="true"></i></summary><div class="nb">{nbody(n)}</div></details>' for n in notices if not n.get('pin'))
    return vopen('notice') + top + f'<div class="ntcs">{rows}</div>{CALL}</section>'

# 통합과학 안내 — 사실은 parkchan-science/docs/19(공식 고지 점검)에서 확인된 것만. 숫자를 고치면 SRC 도 같이 본다.
GUIDE_WHO = [('고등학교 1학년', '모든 학생이 배웁니다', '통합과학 1 · 2 는 2022 개정 교육과정의 공통 과목입니다.'),
             ('수능을 보는 학생', '문과 · 이과 구분 없이 모두 치릅니다', '2028학년도 수능부터 선택 과목이 없어지고, 탐구 영역은 통합사회 · 통합과학을 함께 봅니다. 2025년에 고1이 된 학생부터입니다.'),
             ('지금 중학교 3학년', '고1이 되면 바로 만나는 과목입니다', '지금 발표된 기준으로는 이 학생들이 치를 수능도 같은 체제입니다.')]
GUIDE_WHEN = [('고1 내신', '중간고사 · 기말고사', '원점수, 성취도(A ~ E), 석차 5등급이 함께 기록됩니다. 2025년 고1부터 5등급제입니다.'),
              ('전국연합학력평가', '고1 6 · 9 · 10월, 고2 3 · 6 · 9 · 10월', '고2 학력평가에는 2026년 3월에 처음 나왔습니다. 통합과학 1 · 2 전 범위, 25문항 40분입니다.'),
              ('대학수학능력시험', '2028학년도부터 (첫 시험 2027년 11월 18일)', '통합과학 1 · 2 전 범위, 25문항 40분, 배점 1.5 · 2 · 2.5점, 상대평가 9등급입니다.')]
GUIDE_WHY = [('고1 첫 내신의 큰 과목입니다', '통합과학 1 · 2 는 각각 4학점인 공통 과목이고, 석차 등급이 나옵니다.'),
             ('고1에 배운 내용이 그대로 수능 범위입니다', '수능 범위가 통합과학 1 · 2 전부입니다. 고1 때 제대로 공부해 두면 고3 준비가 한결 수월합니다.'),
             ('외워서는 풀기 어렵습니다', '평가원 예시 문항에는 물리, 화학, 생명과학, 지구과학을 엮은 문제와 실험 · 자료를 해석하는 문제가 많습니다.'),
             ('고2 선택 과목의 바탕입니다', '통합과학이 탄탄하면 고2에 배우는 과학 선택 과목도 수월합니다.')]
GUIDE_SRC = [('교육부 2028 대입 개편 확정안 (2023. 12. 27.)', 'https://www.moe.go.kr/boardCnts/viewRenew.do?boardID=294&boardSeq=97380&lev=0&m=020402'),
             ('교육부 · 평가원 2028 수능 시험 체제 발표 (2025. 1. 20.)', 'https://www.korea.kr/news/policyNewsView.do?newsId=148938778'),
             ('평가원 2028학년도 수능 예시 문항 안내 (2025. 4.)', ''), ('2022 개정 과학과 교육과정 (교육부 고시 제2022-33호)', '')]
def v_guide():
    def rows(items): return '<dl class="gd">' + ''.join(f'<div><dt>{e(a)}</dt><dd><b>{e(b)}</b><span>{e(c)}</span></dd></div>' for a, b, c in items) + '</dl>'
    why = '<ol class="pts">' + ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in GUIDE_WHY) + '</ol>'
    src = ''.join(f'<li>{f"""<a href="{u}" target="_blank" rel="noopener">{e(t)}</a>""" if u else e(t)}</li>' for t, u in GUIDE_SRC)
    return (vopen('guide') + '<p class="glead">통합과학은 이제 고1 한 해로 끝나지 않고 <b>고3 수능까지 이어지는 과목</b>입니다.</p>'
            '<div class="nums"><div><b>25<small>문항</small></b><span>수능 문항 수</span></div><div><b>40<small>분</small></b><span>수능 시험 시간</span></div><div><b>50<small>점</small></b><span>만점</span></div></div>'
            f'<h2 class="gh" id="g-who">누가 공부하나요</h2>{rows(GUIDE_WHO)}'
            f'<h2 class="gh" id="g-when">어느 시험에 쓰이나요</h2>{rows(GUIDE_WHEN)}'
            f'<h2 class="gh" id="g-why">왜 중요한가요</h2>{why}'
            f'<details class="srcs"><summary>근거 자료</summary><ul>{src}</ul><p>2026년 12월에 확인한 내용입니다. 수능 시행 기본 계획은 2027년 3월에 다시 공고됩니다.</p></details>'
            f'<div class="btns">{CALL}<a class="ghost" href="#classes">학년별 반 보기</a></div></section>')

def v_stories():
    cards = ''.join(f'<a class="story" href="#post-{p["id"]}"><span><b>{e(p["title"])}</b><em>{e(p["lead"])}</em><small>{dot(p["date"])}</small></span>{ic("go")}</a>' for p in posts if p['kind'] == 'story')
    return vopen('stories') + f'<div class="stories">{cards}</div></section>'

NUM = '①②③④⑤⑥⑦⑧⑨⑩'
def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h)).strip()
def flow(lines):
    """문장마다 줄을 바꾼 글을 문단으로 잇는다. 짧은 인사·물음 줄(16자 아래)과 따옴표 줄은 줄바꿈을 남긴다."""
    out = lines[0]
    for prev, nx in zip(lines, lines[1:]):
        keep = len(plain(prev)) < 16 or len(plain(nx)) < 16 or plain(nx)[:1] in '"“' or plain(prev)[:1] in '"“'
        out += ('<br>' if keep else ' ') + nx
    return out

def body(p, toc=False):
    """글 본문. 첫 문단은 크게, ①②③ 줄은 번호 목록, 「· 낱말 — 설명」 줄은 정리 목록, 맨 끝 인사는 서명으로. 글자는 고치지 않는다."""
    out, ol, hn = [], [], 0
    def close():
        if ol: out.append('<ol class="pts">' + ''.join(ol) + '</ol>'); ol.clear()
    blocks = p['body']
    for k, b in enumerate(blocks):
        if b['t'] == 'p':
            lines = b['h'].split('<br>'); first = plain(lines[0])
            if first[:1] in NUM:
                if all(plain(x)[:1] in NUM for x in lines): items = [(x, '') for x in lines]
                else: items = [(lines[0], ' '.join(lines[1:]))]
                for t, d in items:
                    t = re.sub(r'^\s*[' + NUM + r']\s*', '', t)
                    ol.append(f'<li><b>{t}</b>{f"<span>{d}</span>" if d else ""}</li>')
                continue
            close()
            if all(plain(x).startswith('·') for x in lines):
                li = ''
                for x in lines:
                    x = re.sub(r'^\s*·\s*', '', x); a, sep, c = x.partition(' — ')
                    li += f'<li><b>{a}</b><span>{c}</span></li>' if sep else f'<li><span>{x}</span></li>'
                out.append(f'<ul class="facts">{li}</ul>'); continue
            last = k == len(blocks) - 1
            if last and first.startswith('감사합니다'):
                out.append('<p class="sign">' + '<br>'.join([lines[0]] + [f'<b>{x}</b>' for x in lines[1:]]) + '</p>'); continue
            out.append(f'<p{" class=lead" if k == 0 else ""}>{flow(lines)}</p>')
        else:
            close()
            if b['t'] == 'h': hn += 1; out.append(f'<h2 id="s-{p["id"]}-{hn}">{e(b["h"])}</h2>')
            elif b['t'] == 'img': out.append(f'<img src="{b["src"]}" alt="{e(b["alt"])}" loading="lazy" width="1200" height="{1026 if "h1p" in b["src"] else 1200}">')
            elif b['t'] == 'table': out.append('<table>' + ''.join('<tr>' + ''.join(f'<{"th" if i == 0 else "td"}>{c}</{"th" if i == 0 else "td"}>' for i, c in enumerate(r)) + '</tr>' for r in b['rows']) + '</table>')
    close()
    if toc:  # 첫 문단 바로 아래에 「이 글의 요점」 — 소제목을 번호 줄로, 누르면 그 자리로
        hs = [b['h'] for b in blocks if b['t'] == 'h']
        box = '<div class="toc"><p>이 글의 요점</p>' + ''.join(f'<button type="button" data-go="s-{p["id"]}-{n + 1}"><i>{n + 1}</i><span>{e(h)}</span>{ic("go")}</button>' for n, h in enumerate(hs)) + '</div>'
        out.insert(1, box)
    return ''.join(out)

def v_about():
    p = P['about']
    return vopen('about') + f'<article class="post">{body(p, toc=True)}</article>{CALL}</section>'

def v_post(p):
    back = ('classes', '반 안내') if p['kind'] == 'class' else ('stories', '통합과학 이야기')
    return (vopen(f'post-{p["id"]}', back[0]) + f'<a class="back" href="#{back[0]}">{ic("back")}{back[1]}</a><h1 class="pt">{e(p["title"].split(" · ")[0] if p["kind"] == "class" else p["title"])}</h1><p class="pd">{dot(p["date"])}</p>'
            f'<article class="post">{body(p)}</article>{CALL}<p class="src"><a href="{p["blog"]}" target="_blank" rel="noopener">네이버 블로그에서도 보기</a></p></section>')

def v_map():
    return vopen('map') + f'''<h2 class="mh">월성 CGV 옆 건물 5층</h2>
<div class="photos"><figure><img src="img/building.jpg" alt="그루타워 건물 정면. 5층에 파란 글씨 박찬 통합과학 학원 간판과 주황색 현수막이 걸려 있습니다." width="1200" height="750"><figcaption>건물 정면 · 5층 파란 간판</figcaption></figure>
<figure><img src="img/entrance.jpg" alt="5층 학원 입구. 문 위에 박찬통합과학학원 간판이 있습니다." width="800" height="1000" loading="lazy"><figcaption>5층 입구</figcaption></figure></div>
<dl class="info"><div><dt>주소</dt><dd>대구 달서구 조암로 25 그루타워 501호</dd></div><div><dt>상담 전화</dt><dd><a href="{TELH}">{TEL}</a></dd></div><div><dt>상담 시간</dt><dd>매일 오후 2시 ~ 오후 10시</dd></div></dl>
<div class="btns">{CALL}<a class="ghost" href="{NMAP}" target="_blank" rel="noopener">네이버 지도로 보기</a></div></section>'''

views = v_home() + v_classes() + v_timetable() + v_guide() + v_notice() + v_stories() + v_about() + v_map() + ''.join(v_post(p) for p in posts if p['kind'] != 'about')

# ── 주소 · 검색 정보 ───────────────────────────────────────────────
# 공개 판(dist)은 화면마다 진짜 주소(/classes, /post/mid)를 갖고, 미리보기 판(--hash → dist-preview)은 #이름 을 쓴다.
SITE, NAME = 'https://chanscience.com', '박찬 통합과학 학원'
HASH = '--hash' in sys.argv
def R(vid):
    if HASH: return '#' + vid
    if vid == 'home': return '/'
    m = re.match(r'(post|notice)-(.+)$', vid)
    return f'/{m.group(1)}/{m.group(2)}' if m else '/' + vid
def cut(t, n=110):
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
BASE_DESC = '대구 월성동 박찬 통합과학 학원. 원장이 모든 반을 직접 가르칩니다. 중등부 특강반 · 고1 예비반 · 고3 수능 준비반. 상담 ' + TEL
META = {'home': (f'{NAME} · 대구 월성동 과학학원', BASE_DESC),
        'classes': (f'반 안내 · {NAME}', '학년별 반과 수업 시간. 중등부 겨울 특강반, 고1 예비반(현 중3), 고3 수능 준비반(현 고2).'),
        'timetable': (f'강의 시간표 · {NAME}', '요일별 수업 시간표. 중등부 겨울 특강반, 고1 예비반, 고3 수능 준비반.'),
        'guide': (f'통합과학, 누가 · 언제 · 왜 · {NAME}', '통합과학은 고1 모든 학생이 배우고, 2028학년도 수능부터 문과 · 이과 구분 없이 모두 치르는 과목입니다. 내신 · 학력평가 · 수능에서 어떻게 쓰이는지 정리했습니다.'),
        'notice': (f'공지사항 · {NAME}', '개강 · 모집 · 예정강의 · 교습비 안내.'),
        'stories': (f'통합과학 이야기 · {NAME}', '학부모님들이 자주 물으시는 것을 글로 풀었습니다. 통합과학과 중학교 과학의 차이, 그래프 문제 읽는 법.'),
        'about': (f'원장 인사말 · {NAME}', cut(plain(P['about']['body'][0]['h']) + ' ' + plain(P['about']['body'][2]['h']))),
        'map': (f'오시는 길 · 상담 · {NAME}', f'대구 달서구 조암로 25 그루타워 501호 (월성 CGV 옆 건물 5층). 상담 {TEL}, 매일 오후 2시 ~ 오후 10시.')}
for p in posts:
    if p['kind'] != 'about':
        t = p['title'].split(' · ')[0] if p['kind'] == 'class' else p['title']
        META['post-' + p['id']] = (f'{t} · {NAME}', cut(' '.join(plain(b['h']) for b in p['body'] if b['t'] == 'p')[:400]))
def head(vid, preview=False):
    t, d = META[vid]; url = SITE + (R(vid) if not HASH else '/')
    h = f'<title>{e(t)}</title>\n'
    if preview: h += '<meta name="claude:search" content="박찬 통합과학 학원 홈페이지. 학년을 누르면 맞는 반과 수업 시간이 나오고, 반 안내·강의 시간표·공지사항·통합과학 이야기·원장 인사말·오시는 길이 메뉴로 나뉘어 있습니다. 흰 바탕에 파란 강조색 하나를 쓴 학원 안내 사이트입니다.">\n'
    return h + (f'<meta name="description" content="{e(d)}">\n<link rel="canonical" href="{url}">\n'
                f'<meta property="og:type" content="{"article" if vid.startswith("post-") else "website"}">\n<meta property="og:site_name" content="{NAME}">\n<meta property="og:locale" content="ko_KR">\n'
                f'<meta property="og:title" content="{e(t)}">\n<meta property="og:description" content="{e(d)}">\n<meta property="og:url" content="{url}">\n'
                f'<meta property="og:image" content="{SITE}/og.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n')
LD = {'@context': 'https://schema.org', '@type': 'EducationalOrganization', 'name': NAME, 'url': SITE + '/', 'telephone': '+82-53-213-3577', 'image': SITE + '/og.jpg',
      'address': {'@type': 'PostalAddress', 'addressCountry': 'KR', 'addressRegion': '대구광역시', 'addressLocality': '달서구', 'streetAddress': '조암로 25 그루타워 501호'},
      'openingHoursSpecification': {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens': '14:00', 'closes': '22:00'},
      'sameAs': ['https://blog.naver.com/parkchan3577', NMAP]}

data = {'C': {k: dict(name=c['name'], what=c['what'], times=c['times'], next=c['next']) for k, c in CLASSES.items()}, 'G': {g: [lab, k] for g, lab, k in GRADES}, 'T': {k: v[0] for k, v in META.items()}}
page = (HERE / 'tpl.html').read_text(encoding='utf-8')
for k, v in {'{{NAV}}': nav(), '{{VIEWS}}': views, '{{DATA}}': json.dumps(data, ensure_ascii=False), '{{TEL}}': TEL, '{{TELH}}': TELH, '{{ICTEL}}': ic('tel'), '{{ICGO}}': ICON['go'], '{{ICTELP}}': ICON['tel'],
             '{{HEAD}}': head('home', preview=HASH), '{{LD}}': json.dumps(LD, ensure_ascii=False), '{{PATHMODE}}': 'false' if HASH else 'true', '{{ROOT}}': '' if HASH else '/'}.items():
    page = page.replace(k, v)
assert '{{' not in page, re.findall(r'\{\{\w+\}\}', page)
if not HASH:  # 안쪽 링크와 그림을 진짜 주소로
    page = re.sub(r'href="#([a-z0-9-]+)"', lambda m: f'href="{R(m.group(1))}"', page).replace('src="img/', 'src="/img/')
OUT = HERE / ('dist-preview' if HASH else 'dist'); OUT.mkdir(exist_ok=True)
(OUT / 'index.html').write_text(page, encoding='utf-8')
shutil.copytree(HERE / 'img', OUT / 'img', dirs_exist_ok=True)
for f in ('icon.svg', 'touch.png', 'og.jpg'): shutil.copy(HERE / 'static' / f, OUT / f)
if not HASH:
    routes = {R(k): {'id': k, 'head': head(k)} for k in META}
    for n in notices: routes[R('notice-' + n['id'])] = {'id': 'notice', 'head': head('notice')}
    (OUT / 'routes.json').write_text(json.dumps(routes, ensure_ascii=False), encoding='utf-8')
    today = max([p['date'] for p in posts] + [n['date'] for n in notices])
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{R(k)}</loc><lastmod>{today}</lastmod></url>\n' for k in META) + '</urlset>\n', encoding='utf-8')
print('ok', OUT.name, len(page), '공지', len(notices), '글', len(posts), '주소', len(META))
