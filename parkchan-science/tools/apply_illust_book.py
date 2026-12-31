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
 ('book2/chapter-2101', '4'): (57, [('2101-04-volcano-mass', '고생대 말의 대규모 화산 활동', '대규모 화산 활동으로 기후가 급격히 변하고 바다의 산소가 부족해져, 지질시대에서 가장 큰 규모의 멸종이 일어났다.'), ('2101-04-asteroid', '중생대 말의 소행성 충돌', '소행성 충돌로 먼지가 햇빛을 가려 광합성이 멈추고 먹이 사슬이 무너져, 공룡을 비롯한 많은 생물이 멸종하였다.')],
    '두 번의 대멸종 — 고생대 말에는 대규모 화산 활동이, 중생대 말에는 소행성 충돌이 환경을 급격히 바꾸었다'),
 ('book2/chapter-2102', '2'): (59, [('2102-02-giraffes', '목 길이가 서로 다른 기린 무리', '기린 무리에는 처음부터 목 길이가 서로 다른 변이가 있다. 목이 긴 기린이 높은 곳의 잎을 먹기에 유리하여 더 많이 살아남고 자손을 남긴다. 이 과정이 여러 세대에 걸쳐 되풀이되어 집단이 변한다.')],
    '다윈의 설명으로 본 기린의 목 — 변이가 있는 집단에서 환경에 유리한 개체가 선택되어 집단이 진화한다'),
 ('book2/chapter-2102', '4'): (61, [('2102-01-ladybugs', '유전적 다양성', '같은 종의 무당벌레라도 개체마다 유전자가 달라 색과 무늬가 다양하다.'), ('2201-01-pond', '종 다양성', '한 생태계 안에 여러 종의 생물이 고르게 함께 산다.'), ('2102-04-ecosystems', '생태계 다양성', '숲, 강, 사막, 바다처럼 환경이 서로 다른 여러 생태계가 있다.')],
    "생물다양성의 세 층 — 층마다 '무엇의 다양함'인지가 다르다"),
 ('book2/chapter-2103', '1'): (52, [('2103-01-nails', '철의 산화', '철못이 공기 중의 산소를 얻어 붉게 녹슨다. 물질이 산소를 얻는 반응이 산화이다.'), ('2103-01-furnace', '산화 철의 환원', '용광로에서 산화 철이 산소를 잃고 철이 된다. 물질이 산소를 잃는 반응이 환원이다.')],
    '산소의 이동으로 본 산화와 환원 — 산소를 얻으면 산화, 산소를 잃으면 환원이다'),
 ('book2/chapter-2104', '1'): (52, [('2104-01-acids', '신맛이 나는 것', '신맛이 나는 과일과 식초에는 산이 들어 있다.'), ('2104-01-mg-acid', '금속과 묽은 산', '묽은 산에 마그네슘 같은 금속을 넣으면 수소 기체가 발생한다.')],
    '산의 공통 성질 — 서로 다른 산이 같은 성질을 보이는 것은 모두 수소 이온(H⁺)을 내놓기 때문이다'),
 ('book2/chapter-2201', '2'): (52, [('2201-02-food-chain', '풀밭의 생물', '풀은 양분을 스스로 만드는 생산자이고, 풀을 먹는 메뚜기와 메뚜기를 먹는 개구리는 소비자이다. 버섯은 죽은 생물을 분해하는 분해자이며, 분해된 물질은 생산자가 다시 이용한다.')],
    '생물적 요인의 세 역할 — 생산자, 소비자, 분해자'),
 ('book2/chapter-2202', '4'): (55, [('2202-04-broken-eco', '사람의 활동이 바꾼 생태계', '도로가 숲을 둘로 갈라 서식지가 나뉘고, 공장의 폐수가 강을 오염시키며, 지나친 고기잡이로 물고기가 줄어든다.')],
    '평형을 깨는 인간 활동 — 서식지 파괴, 환경 오염, 남획, 외래종 유입'),
 ('book/chapter-11', '1'): (43, [('1306-01-cell-nucleus', '핵 속에는 DNA가 풀어져 들어 있다'), ('1306-01-chromosome-to-dna', '염색체를 풀면 단백질에 감긴 DNA가 나온다')],
    '설계도의 주소 체계 — 핵 속에 염색체가, 염색체 속에 DNA가, DNA 속에 유전자가 있다'),
 ('book/chapter-11', '5'): (44, [('1306-05-rbc-normal-flow', '정상', '글루탐산이 든 헤모글로빈은 낱개로 흩어져 있고, 둥근 적혈구가 혈관을 매끄럽게 지난다.'),
                                 ('1306-05-rbc-sickle-block', '낫 모양 적혈구 빈혈증', '염기 하나가 바뀌어 글루탐산 자리에 발린이 들어가면, 헤모글로빈이 막대로 엉겨 적혈구가 낫 모양이 되고 혈관을 막는다.')],
    '낫 모양 적혈구 빈혈증 — 염기 하나의 변화가 형질까지 바꾼다'),
}
CSS = '''
  /* 삽화 그림(2026-12-30): 옛 그림과 같은 높이 · 그림 안에 글 없음 · 그림은 제 비율 그대로(흰 띠 없음) */
  figure.ill .irow{ display:flex; gap:5mm; align-items:center; justify-content:center; margin:0 auto; }
  figure.ill .irow.multi{ gap:4mm; align-items:flex-start; }
  figure.ill .ilist{ display:grid; gap:3mm; margin:0 auto; } figure.ill .ilist .irow{ margin:0; justify-content:flex-start; }
  figure.ill img{ width:100%; height:auto; display:block; border-radius:2mm; }
  figure.ill .it{ font-size:8pt; font-weight:700; line-height:1.4; text-align:center; margin-top:1.6mm; word-break:keep-all; }
  figure.ill .icap{ font-size:8.8pt; line-height:1.6; word-break:keep-all; text-align:left; flex:1; } figure.ill .icap b{ display:block; font-size:9.4pt; color:var(--unit); margin-bottom:0.8mm; }
'''
from PIL import Image
def ar(f):
    w, h = Image.open(ROOT / 'content/illust' / f'{f}.webp').size; return w / h
W = 130.0
def block(H, items, cap, no):
    """옛 그림 높이 H 를 넘지 않으면서 가장 꽉 차는 배치를 고른다. 높이를 억지로 맞추지 않는다(남는 높이는 단 끝으로 간다)."""
    n = len(items); rs = [ar(it[0]) for it in items]; img = lambda f, t: f'<img src="../../content/illust/{f}.webp" alt="{html.escape(t)}">'
    if n == 1:
        f, t, s = items[0]; w = min(H * rs[0], 84.0)
        row = f'<div class="irow" style="width:{W:.0f}mm;"><div style="flex:0 0 {w:.1f}mm;">{img(f, t)}</div><div class="icap"><b>{t}</b>{s}</div></div>'
    else:
        ph = min(H - 7.0, (W - 4.0 * (n - 1)) / sum(rs))               # 한 줄로 놓을 때 그림 높이
        hr = (H - 3.0 * (n - 1)) / n                                    # 세로로 쌓을 때 한 줄 높이
        if (ph + 7.0) / H >= 0.8 or len(items[0]) == 2:
            row = '<div class="irow multi">' + ''.join(f'<div style="flex:0 0 {ph * r:.1f}mm;">{img(it[0], it[1])}<div class="it">{it[1]}</div></div>' for it, r in zip(items, rs)) + '</div>'
        else:
            row = f'<div class="ilist" style="width:{W:.0f}mm;">' + ''.join(
                f'<div class="irow"><div style="flex:0 0 {min(hr * r, 62.0):.1f}mm;">{img(it[0], it[1])}</div><div class="icap"><b>{it[1]}</b>{it[2]}</div></div>' for it, r in zip(items, rs)) + '</div>'
    return f'<figure class="ill">\n{row}\n<figcaption>그림 {no} | {cap}</figcaption>\n</figure>'

done = []
for (ch, no), (H, items, cap) in D.items():
    for it in items: assert (ROOT / 'content/illust' / f'{it[0]}.webp').exists(), it[0]
    p = ROOT / ch / 'chapter.html'; s = p.read_text()
    k = s.find('\n  /* 삽화 그림(2026-12-30)'); e = s.index('</style>')
    fit = s.find('\n  /* 빠듯한 쪽 간격 조임'); tail = s[fit:e] if fit >= 0 else ''      # fit_pages.js 가 넣은 규칙은 살린다
    base = s[:min(x for x in (k, fit, e) if x >= 0)].rstrip(); s = base + CSS + tail.lstrip('\n') + s[e:]
    m = None
    for mm in re.finditer(r'<figure[^>]*>(?:(?!</figure>).)*?<figcaption>그림 ' + no + r' \|.*?</figcaption>\s*</figure>', s, re.S): m = mm
    assert m, (ch, no)
    new = block(H, items, cap, no)
    lost = [d for d in re.findall(r'<(marker|linearGradient|radialGradient|clipPath|pattern)\b[^>]*\bid="([^"]+)".*?</\1>', m.group(0), re.S)]
    if m.group(0) != new:                                                 # 빼는 그림이 정의한 화살표를 다른 그림이 쓰면 남겨 둔다
        rest = s[:m.start()] + s[m.end():]; keep = ''
        for tag, i in lost:
            if (f'#{i})' in rest or f'#{i}"' in rest) and f'id="{i}"' not in rest:
                keep += re.search(rf'<{tag}\b[^>]*\bid="{re.escape(i)}".*?</{tag}>', m.group(0), re.S).group(0)
        if keep: new = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{keep}</defs></svg>\n' + new
    if m.group(0) != new: s = s[:m.start()] + new + s[m.end():]; done.append(f'{ch[-4:]}-{no}')
    p.write_text(s)
print('바꾼 그림', len(done), done)
