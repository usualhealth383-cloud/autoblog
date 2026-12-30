#!/usr/bin/env python3
"""그림을 본책에 넣는 꼴 시안 다섯 가지(발열·흡열 소단원으로 시범). 본책에는 넣지 않는다.
사용: python3 tools/make_scene_variants.py → review/보충-시범/2105-A.html … E.html"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'book2/chapter-2105/chapter.html').read_text()
head = src[:src.index('</style>')]
RED, BLUE, INK = '#D6455D', '#2F6FBF', '#22303A'
DEFS = '<defs>' + ''.join(f'<marker id="a{i}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 10 5 0 10z" fill="{c}"/></marker>' for i, c in (('r', RED), ('b', BLUE))) + '</defs>'

def arrow(x1, y1, x2, y2, k, w=5):
    c = RED if k == 'r' else BLUE
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="{w+6}" stroke-linecap="round"/>'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a{k})"/>')
def label(x, y, t, k=None, fs=20, anchor='middle'):
    c = {'r': RED, 'b': BLUE, None: INK}[k]
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="800" fill="{c}" stroke="#fff" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{t}</text>'
def num(x, y, n, fs=17):
    return f'<circle cx="{x}" cy="{y}" r="{fs*0.8}" fill="{INK}" stroke="#fff" stroke-width="3"/><text x="{x}" y="{y+fs*0.36}" text-anchor="middle" font-size="{fs}" font-weight="800" fill="#fff">{n}</text>'
def fig(name, over, w, vb='0 0 400 300'):
    x, y, vw, vh = map(float, vb.split())
    return (f'<svg viewBox="{vb}" width="{w}mm" height="{w*vh/vw:.1f}mm" xmlns="http://www.w3.org/2000/svg">{DEFS}'
            f'<image href="../../content/illust/{name}.webp" width="400" height="300"/>{over}</svg>')

# 그림별 화살표·이름표 (viewBox 400×300 좌표). fs 는 그림이 작게 실릴수록 키운다.
def OV(fs=20, names=True):
    nm = (lambda *a: label(*a)) if names else (lambda *a: '')
    return {
     'hand': arrow(262, 92, 300, 62, 'r') + arrow(272, 140, 322, 140, 'r') + arrow(262, 190, 300, 222, 'r') + label(346, 147, '열', 'r', fs) + nm(84, 40, '철가루 + 산소', None, fs),
     'lunch': arrow(118, 262, 118, 200, 'r') + arrow(282, 262, 282, 210, 'r') + nm(200, 292, '아래 칸: 산화 칼슘 + 물', None, fs) + label(92, 240, '열', 'r', fs) + label(308, 240, '열', 'r', fs),
     'cold': arrow(292, 232, 232, 200, 'b') + arrow(300, 186, 238, 172, 'b') + label(330, 222, '열', 'b', fs) + nm(300, 60, '질산 암모늄 + 물', None, fs),
     'bread': arrow(88, 152, 128, 152, 'b') + arrow(312, 152, 272, 152, 'b') + nm(200, 268, '탄산수소 나트륨 분해', None, fs) + (label(200, 128, '열 흡수', 'b', fs) if names else label(200, 212, '열', 'b', fs)),
    }
IMG = {'hand': '2103-04-handwarmer', 'lunch': '2105-03-heat-lunch', 'cold': '2105-04-cold-pack', 'bread': '2105-04-bread-oven', 'flask': '2105-02-frozen-flask'}
T = {
 'hand': ('발열', '손난로', '철가루의 산화 → 손',
   '포장을 뜯기 전의 손난로는 차갑다. 비닐 포장이 공기를 막아 철가루가 산소와 만나지 못하기 때문이다. 포장을 뜯으면 부직포의 작은 구멍으로 산소가 들어가 철가루가 <b>산화</b>되기 시작하고, 이때 나오는 열이 손으로 옮겨 간다. 철가루가 모두 산화되면 반응할 철이 남지 않으므로 다시 쓸 수 없다.',
   '왜 뜯어야 따뜻해질까', '산소가 들어가야 철의 산화가 시작되기 때문이다', '철가루가 산소와 결합하며 열을 내놓는다'),
 'lunch': ('발열', '발열 도시락', '산화 칼슘과 물의 반응 → 음식',
   '끈을 당기면 아래 칸의 물주머니가 터져 물이 산화 칼슘에 닿는다. 두 물질이 반응하며 내놓는 열이 위 칸의 음식으로 옮겨 가 음식이 데워지고 김이 오른다. 음식 칸과 반응 칸은 벽으로 나뉘어 있어 반응 물질이 음식에 섞이지 않는다.',
   '불이 없는데 왜 데워질까', '반응이 내놓은 열이 음식으로 이동하기 때문이다', '산화 칼슘이 물과 반응하며 열을 내놓는다'),
 'cold': ('흡열', '순간 냉각 팩', '발목 → 질산 암모늄의 용해',
   '팩이 차가운 기운을 내보내는 것이 아니다. 질산 암모늄이 물에 녹으면서 주위의 열을 <b>흡수</b>하므로, 팩에 닿은 발목의 열이 팩 쪽으로 빠져나가 발목이 차가워진다. 열은 온도가 높은 곳에서 낮은 곳으로 이동한다. 질산 암모늄은 녹을 뿐 새 물질이 되지 않으므로 화학 변화가 아니라 <b>물리 변화(용해)</b>이다.',
   '왜 발목이 차가워질까', '발목의 열이 팩으로 빠져나가기 때문이다', '질산 암모늄이 물에 녹으며 열을 흡수한다(물리 변화)'),
 'bread': ('흡열', '빵 굽기', '오븐 → 탄산수소 나트륨의 열분해',
   '반죽 속 탄산수소 나트륨은 오븐의 열을 흡수하며 분해되어 <b>이산화 탄소</b>를 내놓는다. 이 기체가 반죽 안에 방울로 갇혀 빵이 틀 위로 부풀어 오른다. 오븐을 끄면 흡수할 열이 없어 분해도 멈춘다. 열을 계속 공급해야 진행되는 것이 흡열 반응의 특징이다.',
   '왜 오븐을 끄면 더 부풀지 않을까', '열을 흡수해야 분해가 일어나기 때문이다', '탄산수소 나트륨이 열을 흡수하며 분해된다'),
}
def col(k): return RED if T[k][0] == '발열' else BLUE
def tagk(k): return f'<span class="k" style="background:{col(k)}">{T[k][0]}</span>'

CSS = '''
  .vtag{ background:var(--brand) !important; }
  .k{ color:#fff; font-size:8pt; font-weight:800; padding:0.5mm 2mm; border-radius:1mm; }
  .pic{ margin:0; border-radius:2mm; overflow:hidden; border:0.2mm solid var(--line); line-height:0; background:#fff; }
  p.body{ word-break:keep-all; } .kb{ word-break:keep-all; }
  h3.sh{ font-size:11.5pt; font-weight:800; margin:0 0 1.6mm; display:flex; align-items:center; gap:2mm; flex-wrap:wrap; }
  h3.sh .flow{ font-size:8.6pt; font-weight:700; }
  .box{ background:var(--unit-lt); border-radius:2mm; padding:2.6mm 3.4mm; font-size:8.8pt; line-height:1.6; word-break:keep-all; }
  .box b.h{ display:block; color:var(--unit); font-size:9pt; margin-bottom:0.6mm; }
  .ans{ color:var(--sub); font-size:8pt; }
  .fill{ flex:1; display:flex; flex-direction:column; justify-content:space-between; }
  .hero .steps li{ margin-bottom:3mm; }
  /* A */
  .scene{ display:grid; grid-template-columns:50mm 1fr; gap:4.5mm; align-items:center; padding:1.7mm 0; border-top:0.2mm solid var(--line); }
  .scene p.body{ margin:0 0 1.2mm; line-height:1.55; } .scene .pkey{ margin:0; }
  .two{ display:grid; grid-template-columns:1fr 1fr; gap:4mm; }
  /* B */
  .hero{ display:grid; grid-template-columns:110mm 1fr; gap:5mm; align-items:start; }
  .steps{ list-style:none; font-size:9.2pt; line-height:1.55; word-break:keep-all; } .steps li{ display:grid; grid-template-columns:5.6mm 1fr; gap:1.6mm; margin-bottom:2.2mm; }
  .steps .n{ width:5.2mm; height:5.2mm; border-radius:50%; background:var(--ink); color:#fff; font-size:8pt; font-weight:800; display:flex; align-items:center; justify-content:center; margin-top:0.4mm; }
  .ask{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:3mm; margin-top:4mm; }
  .ask > div{ border:0.3mm solid var(--brand); border-radius:2mm; padding:2.4mm 3mm; font-size:8.8pt; line-height:1.55; word-break:keep-all; }
  .ask .q{ font-weight:800; color:var(--brand); display:block; margin-bottom:1mm; } .ask .lv{ font-size:7.6pt; font-weight:800; color:#fff; background:var(--brand); padding:0.3mm 1.8mm; border-radius:1mm; display:inline-block; margin-bottom:1.2mm; }
  .mini{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:3mm; margin-top:4mm; } .mini .cap{ font-size:8.4pt; line-height:1.5; margin-top:1.4mm; word-break:keep-all; } .mini b{ display:block; font-size:9.4pt; }
  /* C */
  .vs{ display:grid; grid-template-columns:1fr 1fr; gap:5mm; }
  .vs .hd{ color:#fff; font-weight:900; font-size:11pt; padding:1.6mm 3mm; border-radius:1.6mm; margin-bottom:2.4mm; display:flex; justify-content:space-between; align-items:center; } .vs .hd small{ font-size:8.4pt; font-weight:700; }
  .vs .card{ display:grid; grid-template-columns:40mm 1fr; gap:3mm; align-items:center; margin-bottom:4mm; } .vs .card b{ font-size:10pt; display:block; margin-bottom:0.6mm; } .vs .card div{ font-size:8.6pt; line-height:1.5; word-break:keep-all; }
  /* D */
  .qc{ display:grid; grid-template-columns:1fr 1fr; gap:4mm; }
  .qc .card{ border:0.25mm solid var(--line); border-radius:2.4mm; padding:3mm; }
  .qc .qq{ font-size:10.4pt; font-weight:800; margin:2.2mm 0 1.4mm; word-break:keep-all; display:flex; gap:1.6mm; align-items:center; flex-wrap:wrap; }
  .qc .hint{ font-size:8pt; color:var(--sub); margin-bottom:1mm; } .qc .hint span{ border:0.2mm solid var(--line); border-radius:3mm; padding:0.2mm 1.8mm; margin-right:1mm; }
  .wl{ border-bottom:0.2mm solid #B8C4CC; height:6.4mm; }
  /* E */
  .poe{ display:grid; grid-template-columns:1fr 78mm; gap:5mm; align-items:start; }
  .poe .st{ display:grid; grid-template-columns:15mm 1fr; gap:2.4mm; margin-bottom:3mm; font-size:9.2pt; line-height:1.6; word-break:keep-all; }
  .poe .st .t{ font-weight:900; color:#fff; background:var(--brand); border-radius:1.2mm; font-size:8.6pt; text-align:center; padding:0.8mm 0; align-self:start; }
'''
def page(tag, title, inner):
    return f'''{head}{CSS}</style></head><body>
<div class="page plus">
<div class="runhead"><span class="unit-tag">I. 변화와 다양성</span><span class="lesson-tag">05. 물질 변화와 에너지 출입</span></div>
<div class="plus-h"><span class="tag vtag">{tag}</span><span class="tt">{title}</span></div>
{inner}
<div class="folio"><span>I. 변화와 다양성</span><span class="num">시안</span></div>
</div></body></html>'''

O = OV(20)
# ── A. 장면 네 줄 ──
rows = ''.join(f'''<section class="scene"><figure class="pic">{fig(IMG[k], O[k], 50)}</figure><div>
<h3 class="sh">{tagk(k)}{T[k][1]}<span class="flow" style="color:{col(k)}">열의 방향: {T[k][2]}</span></h3>
<p class="body">{T[k][3]}</p><div class="pkey">{T[k][4]} — {T[k][5]}</div></div></section>''' for k in ('hand', 'lunch', 'cold', 'bread'))
A = page('장면으로 이해하기', '열은 어디에서 어디로 가는가', f'''<p class="body" style="margin-bottom:2.6mm;">앞에서 배운 네 가지 도구를 <b>열이 가는 방향</b> 하나만 보고 다시 읽어 보자. 화살표가 변화에서 주위로 나가면 발열, 주위에서 변화 쪽으로 들어가면 흡열이다.</p>
{rows}
<div class="two" style="margin-top:3mm;"><div class="box"><b class="h">한눈에 정리</b>열을 내놓는 변화: 손난로, 발열 도시락<br>열을 흡수하는 변화: 순간 냉각 팩, 빵 굽기<br>이 가운데 물리 변화는 순간 냉각 팩(용해) 하나이다.</div>
<div class="box"><b class="h">스스로 설명해 보기</b>1. 다 쓴 손난로는 흔들어도 따뜻해지지 않는다. 까닭은?<br>2. 냉각 팩을 댄 발목에서 열은 어디에서 어디로 이동하는가?<br><span class="ans">길잡이 1 산화될 철이 남아 있지 않다. 2 발목에서 팩으로.</span></div></div>''')

# ── B. 큰 그림 한 장 + 수업 질문 ──
ovB = (arrow(118, 262, 118, 200, 'r', 4) + arrow(282, 262, 282, 210, 'r', 4) + num(200, 232, 1, 13) + num(200, 268, 2, 13) + num(92, 232, 3, 13) + num(150, 120, 4, 13))
O2 = OV(26, False)
B = page('그림 한 장으로 수업하기', '불 없이 데우는 도시락', f'''<div class="hero"><figure class="pic">{fig(IMG["lunch"], ovB, 110)}</figure>
<div><h3 class="sh">{tagk('lunch')}그림을 번호대로 읽는다</h3><ol class="steps">
<li><span class="n">1</span><span>끈을 당기면 아래 칸의 <b>물주머니가 터진다</b>.</span></li>
<li><span class="n">2</span><span>물이 <b>산화 칼슘</b>에 닿아 반응이 시작된다. 새 물질(수산화 칼슘)이 생기는 화학 변화이다.</span></li>
<li><span class="n">3</span><span>반응이 내놓은 <b>열</b>이 벽을 지나 위 칸의 음식으로 옮겨 간다.</span></li>
<li><span class="n">4</span><span>음식이 데워져 <b>김</b>이 오른다. 불도 전기도 쓰지 않았다.</span></li></ol>
<div class="pkey" style="margin:0;">주위(음식)의 온도가 올라갔으므로 발열 반응이다</div></div></div>
<div class="ask">
<div><span class="lv">여는 질문</span><span class="q">불이 없는데 왜 뜨거워질까?</span>열은 불에서만 나오지 않는다. 물질이 변할 때 열이 함께 드나든다.</div>
<div><span class="lv">핵심 질문</span><span class="q">열은 어디에서 어디로 갔을까?</span>반응(아래 칸)에서 주위(위 칸의 음식)로 갔다. 주위가 뜨거워지면 발열이다.</div>
<div><span class="lv">넓히는 질문</span><span class="q">손난로와 무엇이 같고 다를까?</span>둘 다 발열 반응이다. 손난로는 철의 산화라 천천히 오래, 도시락은 한꺼번에 많은 열을 낸다.</div></div>
<h3 class="sh" style="margin-top:5mm;">같은 눈으로 세 장면 더 보기</h3>
<div class="mini">''' + ''.join(f'<div><figure class="pic">{fig(IMG[k], O2[k], 58)}</figure><div class="cap"><b>{T[k][1]} · {T[k][0]}</b>{T[k][6]}.</div></div>' for k in ('hand', 'cold', 'bread')) + '''</div>
<div class="box" style="margin-top:4mm;"><b class="h">판서 한 줄</b>변화에서 주위로 열이 나가면 발열(주위 온도가 올라감), 주위에서 변화 쪽으로 열이 들어가면 흡열(주위 온도가 내려감).</div>''')

# ── C. 발열과 흡열 나란히 ──
O3 = OV(30, False)
def ccard(k): return f'<div class="card"><figure class="pic">{fig(IMG[k], O3[k], 40)}</figure><div><b>{T[k][1]}</b>{T[k][6]}.<br><span style="color:{col(k)}; font-weight:700;">{T[k][4]}? {T[k][5].replace("기 때문이다", "서")}.</span></div></div>'
C = page('나란히 비교하기', '발열과 흡열, 열의 방향이 반대다', f'''<p class="body" style="margin-bottom:3mm;">왼쪽과 오른쪽을 같은 줄끼리 견주어 읽는다. 붉은 화살표는 변화에서 주위로 나가는 열, 푸른 화살표는 주위에서 변화 쪽으로 들어가는 열이다.</p>
<div class="vs" style="margin-bottom:1mm;"><div><div class="hd" style="background:{RED}">발열 <small>열이 주위로 나간다</small></div>{ccard('hand')}{ccard('lunch')}</div>
<div><div class="hd" style="background:{BLUE}">흡열 <small>열이 주위에서 들어온다</small></div>{ccard('cold')}{ccard('bread')}</div></div>
<table class="ctab" style="margin-top:2mm;"><tr><th style="width:20%;">견줄 것</th><th>발열</th><th>흡열</th></tr>
<tr><td>열의 방향</td><td>변화 → 주위</td><td>주위 → 변화</td></tr>
<tr><td>주위의 온도</td><td>올라간다</td><td>내려간다</td></tr>
<tr><td>화학 변화의 예</td><td>연소, 중화 반응, 금속과 산의 반응, 철의 산화, 세포 호흡</td><td>광합성, 탄산수소 나트륨의 열분해, 수산화 바륨과 염화 암모늄의 반응</td></tr>
<tr><td>물리 변화의 예</td><td>응고, 액화(응결), 염화 칼슘의 용해</td><td>융해, 기화, 승화, 질산 암모늄의 용해</td></tr>
<tr><td>자주 틀리는 것</td><td>세포 호흡을 흡열로 착각한다</td><td>냉각 팩을 화학 반응으로 착각한다(용해이다)</td></tr></table>
<div class="box" style="margin-top:3mm;"><b class="h">한 문장으로</b>판정은 변화 자신이 아니라 <b>주위의 온도</b>로 한다. 주위가 따뜻해지면 발열, 차가워지면 흡열이다.</div>''')

# ── D. 질문 카드(써 보는 쪽) ──
HINT = {'hand': ('비닐 포장', '산소', '산화'), 'lunch': ('산화 칼슘', '물', '열의 이동'), 'cold': ('용해', '열 흡수', '발목 → 팩'), 'bread': ('열분해', '이산화 탄소', '열 공급')}
OD = OV(22, False)
D = page('묻고 답하며 이해하기', '그림을 보고 까닭을 써 보자', '<p class="body" style="margin-bottom:3mm;">그림의 화살표는 열이 가는 방향이다. 아래 낱말을 써서 까닭을 한두 문장으로 적는다. 다 쓴 뒤 맨 아래 길잡이와 견주어 본다.</p><div class="qc">'
 + ''.join(f'''<div class="card"><figure class="pic">{fig(IMG[k], OD[k], 81, '0 40 400 220')}</figure>
<div class="qq">{tagk(k)}{T[k][4]}?</div><div class="hint">쓸 낱말 {''.join(f"<span>{h}</span>" for h in HINT[k])}</div><div class="wl"></div><div class="wl"></div></div>''' for k in ('hand', 'lunch', 'cold', 'bread'))
 + '</div><div class="box" style="margin-top:3.4mm;"><b class="h">길잡이</b>' + ' '.join(f'<b>{T[k][1]}</b> {T[k][5]}.' for k in ('hand', 'lunch', 'cold', 'bread')) + '</div>')

# ── E. 실험 한 장면: 예상 · 관찰 · 설명 ──
ovE = arrow(330, 215, 282, 205, 'b') + arrow(70, 215, 120, 205, 'b') + label(350, 240, '열', 'b', 22) + label(52, 240, '열', 'b', 22) + label(200, 290, '나무판이 함께 들린다', None, 20)
graph = f'''<svg viewBox="0 0 300 170" width="78mm" height="44.2mm" xmlns="http://www.w3.org/2000/svg" font-family="PC Sans">
<line x1="40" y1="16" x2="40" y2="140" stroke="{INK}" stroke-width="1.4"/><line x1="40" y1="140" x2="285" y2="140" stroke="{INK}" stroke-width="1.4"/>
<line x1="40" y1="40" x2="285" y2="40" stroke="#8A98A3" stroke-width="1" stroke-dasharray="4 3"/><line x1="40" y1="100" x2="285" y2="100" stroke="#8A98A3" stroke-width="1" stroke-dasharray="4 3"/>
<text x="34" y="44" text-anchor="end" font-size="13" fill="{INK}">처음</text><text x="34" y="104" text-anchor="end" font-size="13" fill="{INK}">0 ℃</text>
<path d="M40 40 L78 40 C100 42 118 118 165 124 C205 128 240 126 285 122" fill="none" stroke="{BLUE}" stroke-width="3"/>
<line x1="78" y1="28" x2="78" y2="140" stroke="{INK}" stroke-width="0.8" stroke-dasharray="2 3"/><text x="82" y="26" font-size="13" font-weight="700" fill="{INK}">섞기 시작</text>
<text x="210" y="116" text-anchor="middle" font-size="13" font-weight="800" fill="{BLUE}">물이 어는 구간</text>
<text x="162" y="160" text-anchor="middle" font-size="13" fill="{INK}">시간</text><text x="40" y="9" font-size="13" fill="{INK}" text-anchor="middle">온도</text></svg>'''
E_ = page('실험으로 확인하기', '플라스크에 얼어붙는 나무판', f'''<div class="poe"><div>
<div class="st"><span class="t">준비</span><span>나무판에 물을 몇 방울 떨어뜨리고, 그 위에 삼각 플라스크를 올린다. 플라스크에 <b>수산화 바륨</b>과 <b>염화 암모늄</b>을 넣고 유리 막대로 섞는다.</span></div>
<div class="st"><span class="t">예상</span><span>플라스크를 들어 올리면 나무판은 어떻게 될까? 먼저 자기 생각을 적는다.<div class="wl"></div></span></div>
<div class="st"><span class="t">관찰</span><span>플라스크 겉에 성에가 끼고, 들어 올리면 <b>나무판이 붙어서 함께 올라온다</b>. 나무판과 플라스크 사이의 물이 얼었다.</span></div>
<div class="st"><span class="t">설명</span><span>두 물질이 반응하면서 <b>주위의 열을 흡수</b>했다. 플라스크 바닥에 닿아 있던 물이 열을 빼앗겨 0 ℃ 아래로 내려가 얼음이 된 것이다. 주위의 온도가 내려갔으므로 <b>흡열 반응</b>이다.</span></div>
</div><div><figure class="pic">{fig(IMG['flask'], ovE, 78)}</figure><div style="margin-top:3mm;">{graph}</div>
<p style="font-size:8pt; color:var(--sub); text-align:center; margin-top:1mm;">플라스크 바닥 쪽 온도의 변화(모양만 나타낸 그림)</p></div></div>
<div class="pkey">주의 — 이 반응에서는 자극성 기체(암모니아)가 나오므로 환기가 되는 곳에서 선생님과 함께 한다</div>
<h3 class="sh" style="margin-top:4mm;">생활에서는 이렇게 쓴다</h3>
<div class="two">''' + ''.join(f'<div class="vs"><div style="grid-column:1/3;" class="card"><figure class="pic">{fig(IMG[k], O3[k], 40)}</figure><div><b>{T[k][1]}</b>{T[k][6]}.<br><span style="color:{BLUE}; font-weight:700;">{T[k][5]}.</span></div></div></div>' for k in ('cold', 'bread')) + '''</div>
<div class="box" style="margin-top:3mm;"><b class="h">빈칸으로 정리</b>수산화 바륨과 염화 암모늄의 반응은 주위의 열을 (　　　)하므로 주위의 온도가 (　　　)간다. 이런 반응을 (　　　) 반응이라고 한다.<br><span class="ans">정답 흡수, 내려, 흡열</span></div>''')


# ── F. B + E 섞기: 위는 큰 그림과 수업 질문, 아래는 실험(예상·관찰·설명). 소단원마다 한 쪽만 ──
ovF = arrow(330, 215, 282, 205, 'b') + arrow(70, 215, 120, 205, 'b') + label(350, 240, '열', 'b', 26) + label(52, 240, '열', 'b', 26)
F = page('그림으로 수업하기', '열은 어디에서 어디로 가는가', f"""<div class="fill"><div class="hero" style="grid-template-columns:88mm 1fr; align-items:center;"><figure class="pic">{fig(IMG['lunch'], ovB, 88, '0 18 400 272')}</figure>
<div><h3 class="sh">{tagk('lunch')}발열 도시락 — 번호 순서대로 보자</h3><ol class="steps">
<li><span class="n">1</span><span>끈을 당기면 아래 칸의 <b>물주머니가 터진다</b>.</span></li>
<li><span class="n">2</span><span>물이 흰 가루인 <b>산화 칼슘</b>에 닿으면 새 물질이 생기는 <b>화학 변화</b>가 일어난다.</span></li>
<li><span class="n">3</span><span>이 반응이 <b>방출</b>한(내보낸) 열이 위 칸의 음식으로 옮겨 간다.</span></li>
<li><span class="n">4</span><span>음식이 뜨거워져 <b>김</b>이 난다. 불도 전기도 쓰지 않았다.</span></li></ol>
<div class="pkey" style="margin:0;">주위(음식)의 온도가 올라갔다 → 열을 방출하는 발열 반응</div></div></div>
<div class="ask" style="margin-top:0;">
<div><span class="lv">여는 질문</span><span class="q">불이 없는데 왜 뜨거워질까?</span>열은 불에서만 나오는 것이 아니다. 물질이 다른 물질로 바뀌는 화학 변화에서도 열이 드나든다.</div>
<div><span class="lv">핵심 질문</span><span class="q">열은 어디에서 어디로 갔을까?</span>반응이 일어난 아래 칸에서 <b>주위</b>(둘레에 있는 음식)로 갔다. 주위의 온도를 높이면 발열 반응이다.</div>
<div><span class="lv">더 생각하기</span><span class="q">손난로와 무엇이 같고 다를까?</span>둘 다 발열 반응이다. 손난로는 철이 산소와 결합하는 <b>산화</b>(녹스는 것과 같은 반응)가 천천히 일어나 오래 따뜻하다.</div></div>
<div style="border-top:0.2mm solid var(--line); height:0;"></div><div><h3 class="sh" style="margin:0 0 3mm;"><span class="k" style="background:{BLUE}">흡열</span>교과서 실험 읽기 — 플라스크에 얼어붙는 나무판</h3>
<div class="poe" style="grid-template-columns:1fr 64mm; align-items:center;"><div>
<div class="st"><span class="t">과정</span><span>나무판에 물을 몇 방울 떨어뜨리고 그 위에 삼각 플라스크를 올린다. 플라스크에 두 가지 가루(<b>수산화 바륨</b>, <b>염화 암모늄</b>)를 넣고 섞는다.</span></div>
<div class="st"><span class="t">결과</span><span>플라스크 겉이 하얗게 얼고, 플라스크를 들면 <b>나무판이 붙어서 같이 들린다</b>.</span></div>
<div class="st"><span class="t">해석</span><span>두 가루가 반응하면서 <b>주위의 열을 흡수</b>했다(빨아들였다). 플라스크 밑의 물이 열을 빼앗겨 얼어붙은 것이다. 주위의 온도를 낮추는 이런 반응이 <b>흡열 반응</b>이다.</span></div>
<div class="st" style="margin-bottom:0;"><span class="t" style="background:var(--point)">시험</span><span>「나무판이 얼어붙은 까닭」을 묻는다. <b>반응이 주위의 열을 흡수</b>하여 <b>주위의 온도가 내려갔다</b>는 두 가지를 모두 써야 한다. 「반응이 열을 방출했다」로 바꾼 선지는 틀린 것이다.</span></div>
</div><div><figure class="pic">{fig(IMG['flask'], ovF, 64, '0 10 400 270')}</figure>
<p style="font-size:8pt; color:var(--sub); margin-top:1.4mm; line-height:1.45; word-break:keep-all; text-align:center;">교과서에 실린 시범 실험의 한 장면</p></div></div></div>
<div class="two"><div class="box"><b class="h">판서 한 줄</b>열을 방출하면 발열, 열을 흡수하면 흡열. <b>주위의 온도</b>가 올라갔는지 내려갔는지로 판정한다.</div>
<div class="box"><b class="h">빈칸으로 정리</b>발열 도시락은 열을 (　　　)하는 발열 반응이고, 나무판 실험은 열을 (　　　)하는 흡열 반응이다.<br><span class="ans">정답 방출, 흡수</span></div></div></div>""")

out = ROOT / 'review/보충-시범'
for n, h in zip('ABCDEF', (A, B, C, D, E_, F)):
    (out / f'2105-{n}.html').write_text(h)
print('ok')
