import sys,html,json
SIGN=open('/tmp/claude-0/s/203369868117/scratchpad/home/sign.b64').read().strip()
B='https://blog.naver.com/parkchan3577/'
CLASSES=[
 dict(g='중등부',name='중등부 겨울 특강반',who='중학생',tag='겨울방학 모집',main=True,line='외우는 과학이 아니라 「왜 그런지」가 보이는 과학. 기본 개념과 원리부터 차근차근 다집니다.',
      times=[('목요반','오후 2시 ~ 5시'),('토요반','오후 1시 ~ 4시')],note='겨울방학 개강',
      pts=['기본 개념과 원리 중심 강의','그래프 · 실험 · 자료를 스스로 설명할 때까지','꼼꼼한 학생 관리'],link=B+'224480078542'),
 dict(g='중등부',name='중등부 내신반',who='중학생',tag='새 학기',main=False,line='겨울 특강에서 다진 개념으로 학교 시험과 수행평가를 준비합니다.',
      times=[('시간','새 학기 시작 전에 안내해 드립니다')],note='',pts=['학교 교과서 · 시험 범위에 맞춘 정리','수행평가 · 탐구 보고서 쓰는 법'],link=None),
 dict(g='고등부',name='고1 예비반',who='현 중3',tag='겨울방학 모집',main=True,line='고1 내신부터 고3 수능까지 이어지는 통합과학을 처음부터 차근차근 공부합니다.',
      times=[('일요반','오후 1시 ~ 4시 · 처음부터'),('기존 반 (화 · 수 · 금)','오후 5시 30분 · 물질과 규칙성부터 이어서'),('수요반 (겨울방학)','오후 2시 ~ 5시 · 처음부터')],note='',
      pts=['개념 위주의 이해 중심 강의','사고력 · 응용력을 키우는 문제 풀이','EBS 강의실 같은 집중 수업'],link=B+'224480077519'),
 dict(g='고등부',name='고1 내신반',who='현 고1 · 새 고1',tag='새 학기',main=False,line='학교별 시험 범위에 맞춰 통합과학 내신을 준비합니다.',
      times=[('시간','새 학기 시작 전에 안내해 드립니다')],note='',pts=['학교 교과서 · 기출 중심 정리','시험 전 범위 다시 보기'],link=None),
 dict(g='고등부',name='고3 수능 준비반',who='현 고2',tag='',main=False,line='2028학년도 첫 통합과학 수능. 이론 정리부터 EBS 연계 교재까지 계획대로 갑니다.',
      times=[('토요반','오후 4시 ~ 7시'),('일요반','오후 4시 ~ 7시')],note='',pts=['12월 ~ 2월 통합과학 이론 정리','3월 ~ 5월 EBS 수능특강 · 수능완성','6월 모의평가 이후 다음 계획'],link=B+'224480078183'),
]
# 주간 시간표 블록: (요일 index 0=월, 시작시, 끝시 or None, 반, 색)
WK=[(6,13,16,'고1 예비 · 일요반','b'),(1,17.5,None,'고1 예비 · 기존','b'),(2,17.5,None,'고1 예비 · 기존','b'),(4,17.5,None,'고1 예비 · 기존','b'),
    (2,14,17,'고1 예비 · 겨울 수요반','b2'),(3,14,17,'중등부 특강','g'),(5,13,16,'중등부 특강','g'),(5,16,19,'고3 수능 준비','n'),(6,16,19,'고3 수능 준비','n')]
DAYS=['월','화','수','목','금','토','일']
H0,H1=13,20
def e(s): return html.escape(s)
def blocks():
    out=[]
    for d,s,t,n,c in WK:
        top=(s-H0)/(H1-H0)*100
        if t: h=(t-s)/(H1-H0)*100; cls=c
        else: h=1.6/(H1-H0)*100; cls=c+' open'
        lab=f'{int(s) if s==int(s) else str(int(s))+":30"}시'
        out.append(f'<div class="blk {cls}" style="grid-column:{d+2};top:{top:.2f}%;height:{h:.2f}%"><b>{e(n)}</b><span>{ "오후 5시 30분 시작" if not t else f"오후 {int(s)-12}시 ~ {int(t)-12}시"}</span></div>')
    return ''.join(out)
def tt():
    cols=''.join(f'<div class="day" style="grid-column:{i+2}">{d}</div>' for i,d in enumerate(DAYS))
    hrs=''.join(f'<div class="hr" style="top:{(h-H0)/(H1-H0)*100:.2f}%"><span>{h-12}시</span></div>' for h in range(H0,H1+1))
    lanes=''.join(f'<div class="lane" style="grid-column:{i+2}">'+''.join(f'<div class="blk {c}{"" if t else " open"}" style="top:{(s-H0)/(H1-H0)*100:.2f}%;height:{((t or s+1.6)-s)/(H1-H0)*100:.2f}%"><b class="f">{e(n)}</b><b class="s">{e(n.split(" ")[0].replace("중등부","중등"))}</b><span>{"5시 30분 ~" if not t else f"{int(s)-12} ~ {int(t)-12}시"}</span></div>' for d,s,t,n,c in WK if d==i)+'</div>' for i in range(7))
    return f'<div class="tt"><div class="ttgrid">{cols}<div class="hours">{hrs}</div>{lanes}</div></div>'
def rows(g):
    r=[]
    for i,c in enumerate([x for x in CLASSES if x['g']==g]):
        idx=CLASSES.index(c)
        tag=f'<em class="{"hot" if c["tag"]=="겨울방학 모집" else ""}">{e(c["tag"])}</em>' if c['tag'] else '<span></span>'
        tms=''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a,b in c['times'])
        pts=''.join(f'<li>{e(p)}</li>' for p in c['pts'])
        more=f'<a class="more" href="{c["link"]}">블로그에서 자세히 보기</a>' if c['link'] else ''
        r.append(f'''<details class="cls{' main' if c['main'] else ''}" id="c{idx}"{' open' if idx==0 else ''}>
<summary><span class="nm"><b>{e(c['name'])}</b><small>{e(c['who'])}</small></span>{tag}<i aria-hidden="true"></i></summary>
<div class="in"><p class="ln">{e(c['line'])}</p><div class="two"><div><h4>수업 시간{(' · '+e(c['note'])) if c['note'] else ''}</h4><ul class="tm">{tms}</ul></div><div><h4>이렇게 가르칩니다</h4><ul class="pt">{pts}</ul></div></div>
<div class="acts"><a class="btn" href="tel:0532133577">이 반 상담하기</a>{more}</div></div></details>''')
    return ''.join(r)
page=open('tpl.html',encoding='utf-8').read().replace('{{MID}}',rows('중등부')).replace('{{HIGH}}',rows('고등부')).replace('{{TT}}',tt()).replace('{{SIGN}}',SIGN)
open('index.html','w',encoding='utf-8').write(page);print('ok',len(page))
