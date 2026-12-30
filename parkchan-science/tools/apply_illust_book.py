#!/usr/bin/env python3
"""본책(chapter.html)의 개념 그림을 받은 삽화로 바꾼다. 쪽이 꽉 차 있으므로 새 그림은 옛 그림과 같은 높이로 넣는다(쪽 배치 그대로).
규칙은 apply_illust_figs.py 와 같다: 그림 안에 글 없음 · 설명은 온전한 문장 · 화살표 토막글 금지.
사용: python3 tools/apply_illust_book.py   (여러 번 돌려도 같다)"""
import re, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
# (장 폴더, 그림 번호): (옛 그림 높이 mm, [(삽화, 제목)] 또는 [(삽화, 제목, 설명 문장)] 한 장, 그림 설명)
D = {
 ('book2/chapter-2105', '1'): (52, [('2104-01-mg-acid', '묽은 산에 넣은 금속', '금속과 산이 반응하면서 열을 방출하여 용액과 시험관이 따뜻해진다. 반응이 주위의 온도를 높이므로 발열 반응이다.')],
    '발열 반응 — 반응이 열을 방출하여 주위의 온도가 올라간다'),
 ('book2/chapter-2105', '2'): (52, [('2105-02-frozen-flask', '플라스크에 얼어붙은 나무판', '수산화 바륨과 염화 암모늄이 반응하면서 주위의 열을 흡수하여, 나무판 위의 물이 얼었다. 반응이 주위의 온도를 낮추므로 흡열 반응이다.')],
    '흡열 반응 — 반응이 주위의 열을 흡수하여 주위의 온도가 내려간다'),
 ('book2/chapter-2105', '3'): (43, [('2103-04-handwarmer', '손난로는 철가루가 산화되며 열을 낸다'), ('2105-03-heat-lunch', '발열 도시락은 산화 칼슘과 물이 반응하며 열을 낸다')],
    '발열의 기술 — 손난로와 발열 도시락은 모두 열을 방출하는 반응을 이용한다'),
 ('book2/chapter-2105', '4'): (43, [('2105-04-cold-pack', '냉각 팩은 질산 암모늄이 녹으며 열을 흡수한다'), ('2105-04-bread-oven', '빵 반죽 속 탄산수소 나트륨이 열을 흡수하며 분해된다')],
    '흡열의 기술 — 냉각 팩(용해)과 빵 굽기(열분해)는 모두 열을 흡수하는 변화를 이용한다'),
}
CSS = '''
  /* 삽화 그림(2026-12-30): 옛 그림과 같은 높이 · 그림 안에 글 없음 */
  figure.ill .irow{ display:grid; gap:4mm; width:130mm; margin:0 auto; align-items:center; }
  figure.ill .ipic{ background:#fff; border-radius:2mm; overflow:hidden; line-height:0; border:0.2mm solid var(--line); }
  figure.ill .ipic img{ width:100%; height:100%; object-fit:contain; display:block; }
  figure.ill .it{ font-size:8pt; font-weight:700; line-height:1.4; text-align:center; margin-top:1.2mm; word-break:keep-all; height:5.6mm; overflow:visible; }
  figure.ill .icap{ font-size:8.8pt; line-height:1.6; word-break:keep-all; text-align:left; } figure.ill .icap b{ display:block; font-size:9.4pt; color:var(--unit); margin-bottom:0.8mm; }
'''
def block(H, items, cap, no):
    if len(items[0]) == 3:
        f, t, s = items[0]
        row = f'<div class="irow" style="grid-template-columns:{H*4/3:.0f}mm 1fr; height:{H}mm;"><div class="ipic" style="height:{H}mm;"><img src="../../content/illust/{f}.webp" alt="{html.escape(t)}"></div><div class="icap"><b>{t}</b>{s}</div></div>'
    else:
        n = len(items); ph = H - 6.8
        row = f'<div class="irow" style="grid-template-columns:repeat({n},1fr); height:{H}mm; align-items:start;">' + ''.join(
            f'<div><div class="ipic" style="height:{ph:.1f}mm;"><img src="../../content/illust/{f}.webp" alt="{html.escape(t)}"></div><div class="it">{t}</div></div>' for f, t in items) + '</div>'
    return f'<figure class="ill">\n{row}\n<figcaption>그림 {no} | {cap}</figcaption>\n</figure>'

done = []
for (ch, no), (H, items, cap) in D.items():
    for it in items: assert (ROOT / 'content/illust' / f'{it[0]}.webp').exists(), it[0]
    p = ROOT / ch / 'chapter.html'; s = p.read_text()
    if 'figure.ill' not in s: i = s.index('</style>'); s = s[:i] + CSS + s[i:]
    m = None
    for mm in re.finditer(r'<figure[^>]*>(?:(?!</figure>).)*?<figcaption>그림 ' + no + r' \|.*?</figcaption>\s*</figure>', s, re.S): m = mm
    assert m, (ch, no)
    new = block(H, items, cap, no)
    if m.group(0) != new: s = s[:m.start()] + new + s[m.end():]; done.append(f'{ch[-4:]}-{no}')
    p.write_text(s)
print('바꾼 그림', len(done), done)
