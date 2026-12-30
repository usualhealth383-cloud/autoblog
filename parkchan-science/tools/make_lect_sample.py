#!/usr/bin/env python3
"""강의용 판본에 받은 삽화와 수업 질문을 넣는 꼴 시안(2105 개념 03 두 쪽). 원본은 건드리지 않는다.
사용: python3 tools/make_lect_sample.py → review/보충-시범/L-2105-시안.html (앞 두 쪽 = 지금, 뒤 두 쪽 = 고친 꼴)"""
import re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bs4 import BeautifulSoup
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'book2/lecture-edition/L-2105.html').read_text()
head = src[:src.index('</head>')].replace('href="lecture.css"', 'href="../../book2/lecture-edition/lecture.css"') + '<style>'
body_open = src[src.index('<body'):src.index('<div class="page')]
pages = [str(p) for p in BeautifulSoup(src, 'html.parser').select('.page')]
L, R = pages[4], pages[5]
RED, INK = '#D6455D', '#22303A'
DEFS = f'<defs><marker id="ar" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 10 5 0 10z" fill="{RED}"/></marker></defs>'
def arrow(x1, y1, x2, y2): return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="11" stroke-linecap="round"/>'
                                    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{RED}" stroke-width="5" marker-end="url(#ar)"/>')
def label(x, y, t, c=INK, fs=22): return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="800" fill="{c}" stroke="#fff" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{t}</text>'
def fig(name, over, vb): return f'<svg viewBox="{vb}" style="width:100%; height:auto; display:block;" xmlns="http://www.w3.org/2000/svg">{DEFS}<image href="../../content/illust/{name}.webp" width="400" height="300"/>{over}</svg>'
hand = fig('2103-04-handwarmer', arrow(262, 92, 300, 62) + arrow(272, 140, 322, 140) + arrow(262, 190, 300, 222) + label(350, 148, '열', RED) + label(96, 44, '철가루 + 산소'), '0 10 400 250')
lunch = fig('2105-03-heat-lunch', arrow(118, 262, 118, 200) + arrow(282, 262, 282, 210) + label(200, 290, '아래 칸: 산화 칼슘 + 물') + label(90, 240, '열', RED) + label(310, 240, '열', RED), '0 46 400 250')
newfig = f'''<div class="a-fig"><div style="display:grid; grid-template-columns:1fr 1fr; gap:4mm;">
<div><div class="ipic">{hand}</div><div class="icap"><b>손난로</b> 철 + 산소 → 산화, 열 방출 → 손이 따뜻하다</div></div>
<div><div class="ipic">{lunch}</div><div class="icap"><b>발열 도시락</b> 산화 칼슘 + 물 → 열 방출 → 음식이 데워진다</div></div></div>
<figcaption>그림 3 | 발열 반응의 이용 — 붉은 화살표는 반응이 방출한 열이 가는 방향이다</figcaption></div>'''
ask = '''<div class="ask">
<div><span class="lv">여는 질문</span><span class="q">불이 없는데 왜 뜨거워질까?</span>열은 불에서만 나오는 것이 아니다. 화학 변화에서도 열이 드나든다.</div>
<div><span class="lv">핵심 질문</span><span class="q">열은 어디에서 어디로 갔을까?</span>반응에서 <b>주위</b>(손, 음식)로 갔다. 주위의 온도를 높이면 발열 반응이다.</div>
<div><span class="lv">더 생각하기</span><span class="q">손난로는 왜 흔들까?</span>철가루가 산소와 닿는 면적이 넓어져 <b>산화</b>가 빨라지기 때문이다.</div></div>'''
L2 = re.sub(r'<div class="a-fig">.*?</div>\s*(?=<div class="a-script">)', newfig, L, flags=re.S)
i = L2.rindex('<div class="folio">'); L2 = L2[:i] + ask + L2[i:]
note = '''<div class="pan"><b>판서 한 줄</b>발열 반응의 이용 = 반응이 <b>방출</b>한 열을 필요한 곳(손, 음식, 방)으로 보내 쓰는 것. 손난로는 철의 <b>산화</b>, 발열 도시락은 산화 칼슘과 물의 반응이다.</div>
<div class="memo"><span>수업 필기</span><i></i><i></i><i></i></div>'''
i = R.rindex('<div class="folio">'); R2 = R[:i] + note + R[i:]
CSS = '''
  .ipic{ border-radius:2mm; overflow:hidden; background:#fff; line-height:0; border:0.2mm solid #E7D6CC; }
  .icap{ font-size:8.6pt; line-height:1.5; margin-top:1.6mm; word-break:keep-all; text-align:center; } .icap b{ display:block; font-size:9.6pt; }
  .ask{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:3mm; margin-top:6mm; }
  .ask > div{ border:0.3mm solid var(--brand, #0E5A6B); border-radius:2mm; padding:2.4mm 3mm; font-size:8.8pt; line-height:1.55; word-break:keep-all; }
  .ask .q{ font-weight:800; color:var(--brand, #0E5A6B); display:block; margin-bottom:1mm; } .ask .lv{ font-size:7.6pt; font-weight:800; color:#fff; background:var(--brand, #0E5A6B); padding:0.3mm 1.8mm; border-radius:1mm; display:inline-block; margin-bottom:1.2mm; }
  .pan{ margin-top:6mm; border:0.3mm solid var(--brand, #0E5A6B); border-radius:2mm; padding:2.6mm 3.4mm; font-size:9pt; line-height:1.6; word-break:keep-all; } .pan > b:first-child{ display:block; color:var(--brand, #0E5A6B); font-size:9pt; margin-bottom:0.6mm; }
  .memo{ margin-top:6mm; } .memo span{ font-size:8pt; font-weight:800; color:#8A98A3; } .memo i{ display:block; border-bottom:0.2mm solid #C9D3DA; height:8mm; }
'''
(ROOT / 'review/보충-시범/L-2105-시안.html').write_text(f'{head}{CSS}</style></head>{body_open}{L}{R}{L2}{R2}</body></html>')
print('ok')
