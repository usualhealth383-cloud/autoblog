#!/usr/bin/env python3
"""네이버 블로그 글을 읽어 홈페이지용 글(content/posts.json)로 옮긴다.
사용: python3 import_blog.py   (그다음 python3 build.py)
- 올라간 블로그 글이 기준이다(원장님이 블로그에서 직접 고치기도 한다). 글을 고쳤으면 이 스크립트를 다시 돌린다.
- 빼는 것: 표지 그림, 태그 줄, 상담 전화·주소 줄(홈페이지에는 글 아래에 따로 있다), 「예정강의」 줄(공지사항으로 옮김).
- 글 전체를 굵게 쓴 글은 굵기를 푼다. 가운데 정렬로 짧게 끊은 줄은 문장 단위로 다시 잇는다. 내용은 고치지 않는다."""
import html, json, pathlib, re, urllib.request
from bs4 import BeautifulSoup
HERE = pathlib.Path(__file__).resolve().parent
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1'
# 블로그 글 번호 → (홈페이지 글 id, 갈래, 목록에 쓸 한 줄)
POSTS = [
 ('224480298128', 'about', 'about', ''),
 ('224480078542', 'mid', 'class', ''),
 ('224480077519', 'h1p', 'class', ''),
 ('224480078183', 'h3', 'class', ''),
 ('224475134399', 'graph', 'story', '예시 문제 하나로 그래프 읽는 법을 함께 풀어 봅니다.'),
 ('224465727717', 'diff', 'story', '학부모님들이 자주 물으시는 두 가지 질문에 답합니다.'),
]
LINK = {'224480077519': '#post-h1p', '224480078183': '#post-h3', '224480078542': '#post-mid', '224475128386': '#timetable', '224480174881': '#classes'}
# 블로그 본문 그림(저장소 docs/marketing/final-01) → 홈페이지 그림 이름과 설명. 여기에 없는 그림(표지·연락처 카드)은 뺀다.
IMG = {'p19_2': ('diff-1', '같은 주제, 다른 질문 — 중학교 과학과 고등학교 통합과학이 묻는 질문 비교'),
       'p19_3': ('diff-2', '수능 과학이 바뀌는 점 — 과목, 범위, 시간, 배점'),
       'p19_4': ('diff-3', '원리 이해, 자료 해석, 처음 보는 문제에 적용'),
       'p21_2': ('graph-1', '예시 문제 — 딱딱한 바닥과 푹신한 방석에서 달걀이 받는 힘과 시간 그래프'),
       'p21_3': ('graph-2', '풀이 — ㄱ, ㄴ이 옳고 ㄷ은 옳지 않은 까닭'),
       'p27_2': ('h1p-1', '고등학교 과학이 바뀌는 점 — 고1 모두 통합과학, 내신 5등급제, 수능도 통합과학')}
DROP = re.compile(r'^(#|상담 문의|상담 시간|매일 오후|대구 달서구|오시는 길|예정강의)')
END = re.compile(r'[.?!…:)"”’]$|입니다$|니다$')

def fetch(n):
    req = urllib.request.Request(f'https://m.blog.naver.com/PostView.naver?blogId=parkchan3577&logNo={n}', headers={'User-Agent': UA, 'Referer': 'https://m.blog.naver.com/parkchan3577'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')

def inline(p):
    t = ''
    for node in p.find_all(string=True):
        txt = str(node).replace('\u200b', '')
        if not txt: continue
        par, bold, link = node.parent, False, None
        while par is not None and par is not p:
            if par.name in ('b', 'strong'): bold = True
            if par.name == 'a': link = par.get('href')
            par = par.parent
        e = html.escape(txt, quote=False)
        if bold: e = f'<b>{e}</b>'
        if link:
            m = re.search(r'(\d{12})', link); e = f'<a href="{LINK.get(m.group(1), link) if m else link}">{e}</a>'
        t += e
    return t.replace('</b><b>', '').strip()

def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h)).strip()
def unbold(h):
    m = re.fullmatch(r'<b>(.*)</b>', h, flags=re.S)
    return m.group(1) if m and '<b>' not in m.group(1) else h

def parse(n):
    soup = BeautifulSoup(fetch(n), 'html.parser')
    title = soup.select_one('.se-title-text').get_text(' ', strip=True)
    date = soup.select_one('.blog_date').get_text(strip=True)
    raw = []
    for comp in soup.select_one('.se-main-container').find_all('div', class_='se-component', recursive=False):
        cl = comp.get('class')
        if 'se-text' in cl:
            for p in comp.select('p.se-text-paragraph'):
                raw.append({'t': 'p', 'h': inline(p), 'c': 'se-text-paragraph-align-center' in p.get('class', []), 's': bool(p.select('.se-fs-fs13,.se-fs-fs11'))})
        elif 'se-horizontalLine' in cl: raw.append({'t': 'hr'})
        elif 'se-table' in cl:
            raw.append({'t': 'table', 'rows': [[unbold('<br>'.join(inline(p) for p in td.select('p.se-text-paragraph'))) for td in tr.find_all('td')] for tr in comp.find_all('tr')]})
        elif 'se-image' in cl:
            im = comp.find('img'); src = (im.get('data-lazy-src') or im.get('src') or '') if im else ''
            m = re.search(r'/(p\d+_\d+)_', src)
            if m and m.group(1) in IMG: raw.append({'t': 'img', 'src': f'img/{IMG[m.group(1)][0]}.jpg', 'alt': IMG[m.group(1)][1]})
    # 줄 — 글 — 줄 → 소제목
    body, i = [], 0
    while i < len(raw):
        if raw[i]['t'] == 'hr' and i + 2 < len(raw) and raw[i + 1]['t'] == 'p' and raw[i + 2]['t'] == 'hr':
            body.append({'t': 'h', 'h': plain(raw[i + 1]['h'])}); i += 3; continue
        if raw[i]['t'] != 'hr': body.append(raw[i])
        i += 1
    # 빼는 줄, 굵기 풀기, 짧게 끊은 줄 잇기
    out, buf = [], []
    def flush():
        if buf:
            h = buf[0]
            prev = buf[0]
            for nx in buf[1:]:  # 문장이 끝났거나 ①·로 시작하는 줄은 줄을 바꾸고, 아니면 한 문장으로 잇는다
                brk = END.search(plain(prev)) or re.match(r'[①-⑳·]', plain(nx)) or re.match(r'[①-⑳]', plain(prev))
                h += ('<br>' if brk else ' ') + nx; prev = nx
            out.append({'t': 'p', 'h': h}); buf.clear()
    for b in body:
        if b['t'] == 'p':
            if b['s'] or DROP.match(plain(b['h'])): continue
            if not plain(b['h']): flush(); continue
            buf.append(unbold(b['h']))
        else: flush(); out.append(b)
    flush()
    # 상담 줄을 빼고 남은 빈 소제목(「상담 안내」 등)은 그대로 둔다 — 글이 남아 있을 때만
    out = [b for k, b in enumerate(out) if not (b['t'] == 'h' and (k + 1 == len(out) or out[k + 1]['t'] == 'h'))]
    d = re.match(r'(\d{4})\. (\d+)\. (\d+)\.', date)
    for b in out:
        if b['t'] == 'p': b['h'] = b['h'].replace('<b>강의 시간표 안내</b> 글', '<a href="#timetable">강의 시간표</a>').replace("강의 시간표</a>을", "강의 시간표</a>를")
    return {'title': re.sub(r'^\[공지\]\s*', '', title), 'date': f'{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}', 'body': out}

if __name__ == '__main__':
    posts = []
    for n, pid, kind, lead in POSTS:
        p = parse(n); p.update(id=pid, kind=kind, lead=lead, blog=f'https://blog.naver.com/parkchan3577/{n}'); posts.append(p)
        print(pid, p['title'], len(p['body']))
    (HERE / 'content' / 'posts.json').write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding='utf-8')
