#!/usr/bin/env python3
"""「장면으로 이해하기」 시범 쪽 — 받은 삽화에 화살표·이름표를 코드로 얹고 「왜」 설명을 붙인다.
본책 chapter.html 의 <style> 을 그대로 빌려 한 쪽만 따로 짓는다(본책에는 아직 넣지 않음).
사용: python3 tools/make_scene_sample.py  → review/보충-시범/2105.html"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'book2/chapter-2105/chapter.html').read_text()
head = src[:src.index('</style>')]
RED, BLUE = '#D6455D', '#2F6FBF'
DEFS = ''.join(f'<marker id="a{i}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 10 5 0 10z" fill="{c}"/></marker>' for i, c in (('r', RED), ('b', BLUE)))

def arrow(x1, y1, x2, y2, k):
    c = RED if k == 'r' else BLUE
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="11" stroke-linecap="round"/>'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="5" marker-end="url(#a{k})"/>')

def label(x, y, t, k=None, anchor='middle'):
    c = {'r': RED, 'b': BLUE, None: '#22303A'}[k]
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="20" font-weight="800" fill="{c}" '
            f'stroke="#fff" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{t}</text>')

def fig(name, over):
    return (f'<svg viewBox="0 0 400 300" width="50mm" height="37.5mm" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{DEFS}</defs><image href="../../content/illust/{name}.webp" width="400" height="300"/>{over}</svg>')

S = [
 ('발열', '손난로', '철가루의 산화 → 손', '2103-04-handwarmer',
  arrow(262, 92, 300, 62, 'r') + arrow(272, 140, 322, 140, 'r') + arrow(262, 190, 300, 222, 'r') + label(346, 147, '열', 'r') + label(84, 40, '철가루 + 산소'),
  '포장을 뜯기 전의 손난로는 차갑다. 비닐 포장이 공기를 막아 철가루가 산소와 만나지 못하기 때문이다. 포장을 뜯으면 부직포의 작은 구멍으로 산소가 들어가 철가루가 <b>산화</b>되기 시작하고, 이때 나오는 열이 손으로 옮겨 간다. 철가루가 모두 산화되면 반응할 철이 남지 않으므로 다시 쓸 수 없다.',
  '왜 뜯어야 따뜻해질까 — 산소가 들어가야 철의 산화가 시작되기 때문이다'),
 ('발열', '발열 도시락', '산화 칼슘과 물의 반응 → 음식', '2105-03-heat-lunch',
  arrow(118, 262, 118, 200, 'r') + arrow(282, 262, 282, 210, 'r') + label(200, 292, '아래 칸: 산화 칼슘 + 물') + label(92, 240, '열', 'r') + label(308, 240, '열', 'r'),
  '끈을 당기면 아래 칸의 물주머니가 터져 물이 산화 칼슘에 닿는다. 두 물질이 반응하며 내놓는 열이 위 칸의 음식으로 옮겨 가 음식이 데워지고 김이 오른다. 음식 칸과 반응 칸은 벽으로 나뉘어 있어 반응 물질이 음식에 섞이지 않는다.',
  '불이 없는데 왜 데워질까 — 반응이 내놓은 열이 음식으로 이동하기 때문이다'),
 ('흡열', '순간 냉각 팩', '발목 → 질산 암모늄의 용해', '2105-04-cold-pack',
  arrow(292, 232, 232, 200, 'b') + arrow(300, 186, 238, 172, 'b') + label(330, 222, '열', 'b') + label(300, 60, '질산 암모늄 + 물'),
  '팩이 차가운 기운을 내보내는 것이 아니다. 질산 암모늄이 물에 녹으면서 주위의 열을 <b>흡수</b>하므로, 팩에 닿은 발목의 열이 팩 쪽으로 빠져나가 발목이 차가워진다. 열은 온도가 높은 곳에서 낮은 곳으로 이동한다. 질산 암모늄은 녹을 뿐 새 물질이 되지 않으므로 화학 변화가 아니라 <b>물리 변화(용해)</b>이다.',
  '왜 발목이 차가워질까 — 발목의 열이 팩으로 빠져나가기 때문이다'),
 ('흡열', '빵 굽기', '오븐 → 탄산수소 나트륨의 열분해', '2105-04-bread-oven',
  arrow(88, 152, 128, 152, 'b') + arrow(312, 152, 272, 152, 'b') + label(200, 268, '탄산수소 나트륨 분해') + label(200, 128, '열 흡수', 'b'),
  '반죽 속 탄산수소 나트륨은 오븐의 열을 흡수하며 분해되어 <b>이산화 탄소</b>를 내놓는다. 이 기체가 반죽 안에 방울로 갇혀 빵이 틀 위로 부풀어 오른다. 오븐을 끄면 흡수할 열이 없어 분해도 멈춘다. 열을 계속 공급해야 진행되는 것이 흡열 반응의 특징이다.',
  '왜 오븐을 끄면 더 부풀지 않을까 — 열을 흡수해야 분해가 일어나기 때문이다'),
]
rows = ''
for i, (kind, t, flow, img, over, body, key) in enumerate(S, 1):
    c = RED if kind == '발열' else BLUE
    rows += f'''<section class="scene">
<figure>{fig(img, over)}</figure>
<div class="st">
<h3><span class="k" style="background:{c}">{kind}</span>{t}<span class="flow" style="color:{c}">열의 방향: {flow}</span></h3>
<p class="body">{body}</p>
<div class="pkey">{key}</div>
</div>
</section>
'''
CSS = '''
  .scene{ display:grid; grid-template-columns:50mm 1fr; gap:4.5mm; align-items:center; padding:1.7mm 0; border-top:0.2mm solid var(--line); }
  .scene figure{ margin:0; border-radius:2mm; overflow:hidden; border:0.2mm solid var(--line); line-height:0; }
  .scene h3{ font-size:11.5pt; font-weight:800; margin:0 0 1.6mm; display:flex; align-items:center; gap:2mm; flex-wrap:wrap; }
  .scene h3 .k{ color:#fff; font-size:8pt; font-weight:800; padding:0.5mm 2mm; border-radius:1mm; }
  .scene h3 .flow{ font-size:8.6pt; font-weight:700; margin-left:1mm; }
  .scene p.body{ margin:0 0 1.2mm; line-height:1.55; word-break:keep-all; }
  .scene .pkey{ margin:0; }
  .sum{ margin-top:3mm; display:grid; grid-template-columns:1fr 1fr; gap:4mm; }
  .sum > div{ background:var(--unit-lt); border-radius:2mm; padding:2.6mm 3.4mm; font-size:8.8pt; line-height:1.6; word-break:keep-all; }
  .sum b.h{ display:block; color:var(--unit); font-size:9pt; margin-bottom:0.6mm; }
  .sum .ans{ color:var(--sub); font-size:8pt; }
'''
page = f'''{head}{CSS}</style></head><body>
<div class="page plus">
<div class="runhead"><span class="unit-tag">I. 변화와 다양성</span><span class="lesson-tag">05. 물질 변화와 에너지 출입</span></div>
<div class="plus-h"><span class="tag" style="background:var(--brand)">장면으로 이해하기</span><span class="tt">열은 어디에서 어디로 가는가</span></div>
<p class="body" style="margin-bottom:2.6mm;">앞에서 배운 네 가지 도구를 <b>열이 가는 방향</b> 하나만 보고 다시 읽어 보자. 화살표가 변화에서 주위로 나가면 발열, 주위에서 변화 쪽으로 들어가면 흡열이다.</p>
{rows}
<div class="sum">
<div><b class="h">한눈에 정리</b>열을 내놓는 변화: 손난로, 발열 도시락<br>열을 흡수하는 변화: 순간 냉각 팩, 빵 굽기<br>이 가운데 물리 변화는 순간 냉각 팩(용해) 하나이다.</div>
<div><b class="h">스스로 설명해 보기</b>1. 다 쓴 손난로는 흔들어도 따뜻해지지 않는다. 까닭은?<br>2. 냉각 팩을 댄 발목에서 열은 어디에서 어디로 이동하는가?<br><span class="ans">길잡이 1 산화될 철이 남아 있지 않다. 2 발목에서 팩으로.</span></div>
</div>
<div class="folio"><span>I. 변화와 다양성</span><span class="num">시범</span></div>
</div></body></html>'''
out = ROOT / 'review/보충-시범/2105.html'; out.write_text(page); print(out, len(page))
