#!/usr/bin/env python3
"""약지도 앱 빌드 — content/*.json 을 app-shell.html 에 심어 docs/yakjido/index.html 로 낸다.

사용:  python3 yakjido/tools/build.py
- content/ 의 모든 JSON 을 하나의 DATA 객체로 합친다(파일명 = 키).
- public/ 에 공공데이터(e약은요·낱알식별) 추출본이 있으면 함께 심는다.
- 배포본은 GitHub Pages(docs/yakjido/) 로 나간다. manifest·sw 는 같은 폴더에 둔다.
"""
import json, pathlib, re, datetime, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
shell = (ROOT / 'app-shell.html').read_text(encoding='utf-8')
data = {}
for p in sorted((ROOT / 'content').glob('*.json')):
    if p.name.startswith('_'): continue
    key = p.stem.split('.')[0]          # drugs.part2.json → drugs 에 합침
    v = json.loads(p.read_text(encoding='utf-8'))
    if key in data and isinstance(v, list): data[key].extend(v)
    elif key in data and isinstance(v, dict): data[key].update(v)
    else: data[key] = v
# 임신과 수유를 나눈다(2026-10-19, 3차 외부 검수 #16) — 예전엔 「임신·수유 중」 한 칸이라 수유 중인 분께도 「임신 20주 이후」 금기가 걸려 이부프로펜이 빠졌다.
#  ① 「임신」 표시 문장 중 수유·젖을 말하는 것만 수유(nursing)에도 건다  ② 약마다 정리된 수유 근거(lact — 설명서·LactMed)로 수유 주의 한 줄
#  ③ 수유 근거가 없는데 임신 경고가 있는 약은 「자료가 부족해요 — 상의」. 수유 줄은 모두 «주의»(전처럼) — 금기 단정은 설명서 문장에만.
for _d in data.get('drugs', []):
    _has = False
    for _k in ('avoid', 'caution'):
        for _e in _d.get(_k) or []:
            if isinstance(_e, dict) and 'pregnant' in (_e.get('flags') or []) and re.search(r'수유|젖', _e.get('text', '')):
                if 'nursing' not in _e['flags']: _e['flags'] = _e['flags'] + ['nursing']
                _has = True
    if _has: continue
    _l = _d.get('lact') or {}
    if _l.get('lv') in ('avoid', 'caution') and _l.get('t'): _t = '수유 중이시면 — ' + _l['t']
    elif _l.get('lv') == 'none' or (not _l and any('pregnant' in (e.get('flags') or []) for k in ('avoid', 'caution') for e in (_d.get(k) or []) if isinstance(e, dict))):
        _t = '수유 중 자료가 부족해요 — 드시기 전에 약사·의사와 상의하세요'
    else: continue
    _d.setdefault('caution', []).append({'flags': ['nursing'], 'text': _t})
pub = ROOT.parent / 'docs' / 'yakjido' / 'data'   # 공공데이터는 import_public_data.py 가 여기에 직접 쓴다
if (pub / 'meta.json').exists():
    data['public'] = json.loads((pub / 'meta.json').read_text(encoding='utf-8'))  # 건수·출처만 인라인, 본문은 data/ 로 지연 로드
# 「제품 이름으로 찾기」가 제품 사전 357개만 세던 것 — 실제로는 e약은요·낱알식별의 약국 약과 처방약까지 이름으로 찾는다(2026-10-13 현욱님 「엄청 많을건데」).
# 처방약 낱알 자료(5 MB)는 무거워 이름·품목코드·회사만 뽑은 names-rx.json 을 검색 때 받는다. 건수는 같은 품목기준코드를 한 번만 센다.
if (pub / 'pills-rx.json').exists() and (pub / 'pills.json').exists() and (pub / 'easy-index.json').exists():
    import re as _r0
    _nm = lambda t: _r0.sub(r'\(.*?\)|[\s\-·.]', '', str(t or '')).lower()
    _rx = json.loads((pub / 'pills-rx.json').read_text(encoding='utf-8'))
    _ot = json.loads((pub / 'pills.json').read_text(encoding='utf-8'))
    _ez = json.loads((pub / 'easy-index.json').read_text(encoding='utf-8'))
    _seen, _rxl = set(), []
    for _x in _rx:
        if _x.get('seq') and _x['seq'] not in _seen: _seen.add(_x['seq']); _rxl.append([_x['n'], _x['seq'], _x.get('m', '')])
    _oseq = {x['seq'] for x in _ot if x.get('seq')} | {x['seq'] for x in _ez if x.get('seq')}
    _onm = {_nm(x['n']) for x in _ot} | {_nm(x['n']) for x in _ez if x.get('seq')}
    _otc = len(_oseq) + len({_nm(x['n']) for x in _ez if not x.get('seq') and _nm(x['n']) not in _onm})
    # 식약처 허가 목록(tools/fetch_mfds.py → tools/permits.json, 시럽·연고·주사까지 모든 허가 제품)이 있으면 그 이름도 — 처방약은 [이름, 코드, 회사], 낱알·e약은요에 없는 약국 약은 끝에 0
    _pm = ROOT / 'tools' / 'permits.json'
    if _pm.exists():
        for _s, _n, _m, _r, _i in json.loads(_pm.read_text(encoding='utf-8')):
            if not _s or _s in _seen or _s in _oseq: continue
            if _r == 1: _seen.add(_s); _rxl.append([_n, _s, _m])
            elif _nm(_n) not in _onm: _oseq.add(_s); _onm.add(_nm(_n)); _otc += 1; _rxl.append([_n, _s, _m, 0])
    # 검색 때 받는 파일이라 가볍게(압축 576 → 약 400 KB, 10-14): 병원에서만 쓰는 주사·수액·검사 키트는 빼고(집에서 쓰는 펜형 주사는 남김),
    _hosp = _r0.compile(r'주사(?!기)|주[0-9][0-9.]*\s*(?:밀리|그램|마이크로|단위|mg|g|mL|IU)|주\(|수액|키트|조영|투석액|관류액|흡입마취')
    _keep = _r0.compile(r'펜|프리필드')
    _rxl = [x for x in _rxl if not (_hosp.search(x[0]) and not _keep.search(x[0]))]
    _rxl = [[x[0], x[1], ''] + x[3:] for x in _rxl]   # 회사 이름은 뺀다(같은 이름은 함량이 이름에 있어 구별된다) — 약 화면에서 낱알 자료로 보인다
    (pub / 'names-rx.json').write_text(json.dumps(_rxl, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    data['public'].update({'prod_otc': _otc, 'prod_rx': sum(1 for x in _rxl if len(x) == 3)})
# ⛔ 약학정보원 자료 끔(2026-10-21, 현욱님 「저작권에 위배되는 사항이 없는지 잘 확인」) — 약학정보원 「법적 책임의 한계」(https://www.health.kr/notice/legal):
#   「제공하는 모든 정보…의 저작권은 법인에 있습니다. 허락 없이 사용할 경우 법적 제재」, 이용약관(/notice/terms): 「얻은 정보를 가공, 판매하는 행위 등… 상업적으로 사용할 수 없습니다」.
#   약지도는 유료 앱이라 복약정보(1만 9천 건)·상자 사진(common.health.kr)·그림 표시를 싣지 않는다. 「약학정보원에서 보기」 링크는 남긴다(링크는 복제가 아님).
#   정식 이용 허락(약학정보원 광고/제휴 문의)을 받으면 True. 모으던 스크립트(kpic_*.py — 휴대폰 브라우저 위장·토큰 추출, 약관 32조②11·14호 위험)는 지웠다:
#   허락을 받으면 약학정보원이 정한 방식(제공 파일·API)으로 받는다. 옛 스크립트는 git 기록(2026-10-21 이전)에만 있다.
KPIC_USE = False
if not KPIC_USE:
    data['productImages'] = {k: v for k, v in (data.get('productImages') or {}).items() if 'health.kr' not in str(v.get('img', ''))}
    if isinstance(data.get('meta'), dict): data['meta']['kpic'] = False
# 낱알 사진은 식약처 서버 주소를 그대로 쓴다(저장 안 함). docs/yakjido/img/ 에 파일이 있을 때만 그것을 우선.
imgdir = ROOT.parent / 'docs' / 'yakjido' / 'img'
for v in (data.get('productImages') or {}).values():
    iid = v['img'].rstrip('/').split('/')[-1]
    for ext in ('.webp', '.jpg'):
        if (imgdir / (iid + ext)).exists(): v['img'] = 'img/' + iid + ext; break
# 약학정보원 복약정보(tools/kpic_detail.py) — 제품 화면이 그 제품 조각만 받게 16개로 나눈다(2026-09-30)
kg = pub / 'kpic-guide.json'
if not KPIC_USE:
    import shutil; shutil.rmtree(pub / 'kg', ignore_errors=True); (pub / 'kpic.json').write_text('{}', encoding='utf-8')
elif kg.exists():
    _g = json.loads(kg.read_text(encoding='utf-8')); _kd = pub / 'kg'; _kd.mkdir(exist_ok=True)
    if (pub / 'kpic-extra.json').exists():   # 약 사전 대표 제품(tools/kpic_rep.py) — 수집 파일과 따로 받은 것
        for _s, _v in json.loads((pub / 'kpic-extra.json').read_text(encoding='utf-8')).items():
            if _v and not _g.get(_s): _g[_s] = _v
    # 128조각 — 처방약까지 1만 9천 개가 되자 16조각이면 한 조각이 1.3 MB 였다(제품 하나 보려고 휴대폰이 1.3 MB를 받는다).
    # 조각 번호는 앱의 kgShard 와 똑같이 «품목코드 % KG_N».
    KG_N = 128
    _sh = [{} for _ in range(KG_N)]
    for _seq, _v in _g.items():
        if _v: _sh[(int(str(_seq)) if str(_seq).isdigit() else 0) % KG_N][_seq] = _v
    for _old in _kd.glob('*.json'): _old.unlink()
    for _i, _d in enumerate(_sh): (_kd / f'{_i}.json').write_text(json.dumps(_d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
if not (pub / 'kpic.json').exists(): (pub / 'kpic.json').write_text('{}', encoding='utf-8')   # 없으면 앱이 404 를 낸다
# ── 삽화(art/) ────────────────────────────────────────────────────────────
# yakjido/art/ 에 PNG 를 넣어 두기만 하면 배포본으로 복사되고, 앱은 있는 그림만 그린다.
# 파일이 없으면 D.art 목록에 안 들어가서 화면에 빈 자리도 안 생긴다.
ART_NAMES = ['hero-home', 'guide-1-where', 'guide-2-pharmacy', 'guide-3-take', 'photo-guide',
             'pill-search', 'schedule', 'supp-label', 'kids-dose', 'easy-mode',
             'me-safety', 'tips', 'empty-search',
             'empty-bag', 'done-today']   # 10-28 현욱님이 그려 주실 두 장(빈 화면 · 다 드신 순간) — 넣으면 바로 뜬다
artsrc = ROOT / 'art'
artdst = ROOT.parent / 'docs' / 'yakjido' / 'art'
MAXW = {'easy-mode': 300}                  # 88px 원형이라 작게, 나머지는 900px 이면 2배 화면까지 충분
found = []
if artsrc.exists():
    for name in ART_NAMES:
        f = next((artsrc / (name + e) for e in ('.webp', '.png', '.jpg') if (artsrc / (name + e)).exists()), None)
        if not f: continue
        artdst.mkdir(parents=True, exist_ok=True)
        try:
            from PIL import Image
            im = Image.open(f).convert('RGB'); cap = MAXW.get(name, 900); long = max(im.size)
            if long > cap:
                r = cap / long; im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
            im.save(artdst / (name + '.webp'), 'WEBP', quality=82, method=6)
        except Exception as e:
            (artdst / (name + f.suffix)).write_bytes(f.read_bytes()); print('그림 변환 실패, 원본 복사:', name, e)
        found.append(name)
for stale in (artdst.glob('*') if artdst.exists() else []):      # 지운 그림은 배포본에서도 지운다
    if stale.stem not in found: stale.unlink()
data['art'] = found

# ── 첫 화면 자료와 나머지를 나눈다 ────────────────────────────────────────
# 첫 화면(어디가 불편하세요 · 증상 타일 · 검색)에 필요한 것은 «이름·갈래·아이콘·
# 한 줄 설명»뿐이다. 나머지 본문(계획·복용법·출처 …)은 data/core.json 으로 빼서
# 화면이 뜬 뒤에 받는다. 받아 오면 같은 객체에 그대로 덧씌우므로(Object.assign)
# 화면 함수는 하나도 바꾸지 않아도 된다.
SLIM = {
    'symptoms':    ['id', 'group', 'icon', 'name', 'short', 'tags', 'reviewed'],
    'drugs':       ['id', 'name', 'class', 'rx'],   # simple(한 줄 먹는 법)도 본문으로 — 첫 화면(홈·처음 안내)은 본문이 오면 다시 그리고(mergeCore → redraw) 알림도 다시 건다(2026-10-14 외부 검수 2차 반영으로 첫 화면 232 KB, 압축 약 3 KB 줄임)   # for(쓰임)도 본문으로 — 약 사전·검색은 본문이 오면 다시 그린다(10-14 화면 개편으로 첫 화면 226 KB)   # tagline 도 본문으로(증상·약 화면은 본문을 받은 뒤 그려진다, 10-14 첫 화면 예산)   # en(영어 이름)은 본문으로 — 첫 화면 목록엔 안 보인다(10-14 많이 찾는 약 타일로 224 KB 넘침)
    'supplements': ['id', 'name', 'tags', 'brands', 'evidence'],   # en(영어 이름)은 본문으로 — 화면에 안 보이고(외부 검수 2차 #59) 검색만 씀(10-14 첫 화면 228 KB)
    'classes':     ['id', 'name', 'short', 'icon'],
    'tips':        ['id', 'group', 'icon', 'title'],
    'askdoc':      ['id', 'icon', 'q'],               # 홈은 개수·검색은 질문만 — 대답은 본문과 함께(2026-10-13 검수 반영으로 첫 화면 220 KB)   # 홈은 제목만 쓴다 — 본문은 팁 화면(본문 받은 뒤)에서(2026-10-06 첫 화면 220 KB)
}
CORE_KEYS = ['sources', 'ingredients', 'interactions', 'kids', 'productImages', 'suppRules', 'suppGoals', 'suppStages', 'myths', 'recalls', 'drugRep']   # drugRep: 약 화면(본문 받은 뒤)에서만 씀 — 첫 화면 220 KB 예산
# 약 화면에서만 쓰는 칸(자주 묻는 질문·부작용 빈도)은 data/detail.json 으로 한 번 더 뺀다.
# 본문과 «동시에» 받기 시작하고, 약 화면만 이것까지 기다린다 — core.json 400 KB 예산(2026-10-04)
DETAIL = {'drugs': ['faq', 'sideFreq', 'lact', 'tips', 'interactions', 'riskNote', 'sideEffects', 'stop', 'lead', 'onset', 'duration'],   # lead·onset·duration: 자세한 약 화면(vDrug)에서만 — 10-14 외부 검수 2차 반영(제품 용법·메타 본문 이동)으로 core 401 KB   # sideEffects·stop: 약 화면(읽어 주기 포함)에서만 — 10-14 투석·출처 보강으로 core 401 KB   # tips·interactions: 약 화면에서만(2026-10-13 검수 반영으로 core 400 KB) · riskNote: 약 화면 「부담 정도」 막대 아래 설명만(10-13 아이 나이 칸·병용 규칙 추가로 core 400 KB)
          'supplements': ['foods', 'need', 'faq', 'evidenceNote', 'priceTip'],
          'classes': ['table', 'notes', 'verdict']}   # 계열 비교 화면에서만 — 10-14 쉬운 말·알아두면 좋은 것 보강으로 core 402 KB
detail = {k: [{'id': o['id'], **{f: o[f] for f in fs if f in o}} for o in data[k] if any(f in o for f in fs)] for k, fs in DETAIL.items()}
for k, fs in DETAIL.items():
    data[k] = [{f: v for f, v in o.items() if f not in fs} for o in data[k]]
# 출처의 _memo(내부 검수 메모)는 앱에 싣지 않는다 — 원본에만 남김(2026-10-13 자체 검수 4-01)
if isinstance(data.get('sources'), dict):
    data['sources'] = {k: ({f: x for f, x in v.items() if not f.startswith('_')} if isinstance(v, dict) else v) for k, v in data['sources'].items()}
inline, core = {}, {}
for k, v in data.items():
    if k in SLIM:
        fs = SLIM[k]
        inline[k] = [{f: o[f] for f in fs if f in o} for o in v]
        rest = [{f: o[f] for f in o if f not in fs or f == 'id'} for o in v]
        core[k] = [o for o in rest if len(o) > 1]
    elif k in CORE_KEYS:
        core[k] = v
    else:
        inline[k] = v                       # meta · art · public · tips 는 작아서 그대로 둔다
# 11-19 생활 상식(tips.life.json · 갈래 '생활 상식')은 첫 화면 예산 밖 — 본문(core)으로 보내고 mergeCore 가 D.tips 에 더한다
if isinstance(inline.get('tips'), list):
    _life = [t for t in data['tips'] if t.get('group') == '생활 상식']; _lid = {t['id'] for t in _life}
    inline['tips'] = [t for t in inline['tips'] if t['id'] not in _lid]
    core['tips'] = [t for t in core.get('tips', []) if t.get('id') not in _lid] + _life
# meta 의 「이 앱에 대해(about)·이렇게 만들었어요(method)」는 설정 화면(본문을 받은 뒤에만 그려짐)에서만 쓴다 — 본문에는 meta 전체를 싣고
# (mergeCore 가 D.meta 를 본문 것으로 바꾼다) 첫 화면에서는 뺀다(2026-10-14 외부 검수 2차 반영으로 첫 화면 예산, 압축 약 0.9 KB)
if isinstance(inline.get('meta'), dict):
    core['meta'] = inline['meta']; inline['meta'] = {k: v for k, v in inline['meta'].items() if k not in ('about', 'method', 'oss')}

# 처방약 길잡이(혈압·당뇨·콜레스테롤·갑상선·잠과 마음, 10-22) — #/rx 를 열 때만 받는 따로 파일(첫 화면·본문 예산 밖)
(ROOT.parent / 'docs' / 'yakjido' / 'data' / 'tomak.json').write_text(json.dumps(json.loads((ROOT / 'tomak.json').read_text(encoding='utf-8')), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')   # 12-07 지식 토막(yozm-health 토막_묶기.py --앱 약지도 결과 · 손대지 않음)
_rx = json.loads((ROOT / 'rxguide.json').read_text(encoding='utf-8')); _rx.pop('_about', None)
(ROOT.parent / 'docs' / 'yakjido' / 'data' / 'rxguide.json').write_text(json.dumps(_rx, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
# 11-17 Main — 겹침 규칙을 다른 앱(ClinicScore 등)과 나눠 쓰는 꼴: 규칙 + 그 규칙이 쓰는 성분→계열 표 + 규칙이 다는 출처만 한 파일로.
#   정본은 그대로 content/interactions.json · ingredients.json · sources*.json — 이 파일은 짓기 산출물(손으로 고치지 않음).
try:
    import glob as _gl
    _ix = json.loads((ROOT / 'content' / 'interactions.json').read_text(encoding='utf-8'))
    _ing = json.loads((ROOT / 'content' / 'ingredients.json').read_text(encoding='utf-8'))
    _src = {}
    for _f in sorted(_gl.glob(str(ROOT / 'content' / 'sources*.json'))): _src.update(json.loads(open(_f, encoding='utf-8').read()))
    _use = sorted({k for r in _ix['rules'] for k in r.get('src', [])})
    _share = {'_about': '약지도 겹침 규칙 공유판 — 짓기 산출물(정본: yakjido/content). need: [[조건 묶음…], …] 각 묶음은 계열(cls) 또는 「k:성분열쇠」 중 하나라도 · count: 같은 계열 n개 · flags: 내 몸 조건 · lv: stop/warn/info · src: 출처 열쇠',
              'built': datetime.date.today().isoformat(), 'rules': _ix['rules'],
              'ingredients': [{'k': e['k'], 'n': e.get('n'), 'aka': e.get('aka', []), 'cls': e.get('cls', [])} for e in _ing['ing']],
              'quick': [{'id': x['id'], 'n': x.get('n'), 'cls': x.get('cls', []), 'k': x.get('k')} for g in _ing['quick'] for x in g['subs']],
              'sources': {k: _src[k] for k in _use if k in _src}}
    (ROOT.parent / 'docs' / 'yakjido' / 'data' / 'ix-shared.json').write_text(json.dumps(_share, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('겹침 규칙 공유판:', len(_share['rules']), '규칙 ·', len(_share['ingredients']), '성분 ·', len(_share['sources']), '출처')
except Exception as _e: print('겹침 규칙 공유판 실패:', _e)
# 11-25 2층 겹침(약손에서 옮김 · 출처 확인 중) — 약통 겹침을 볼 때만 받는 따로 파일
_l2p = ROOT / 'content' / 'interactions.layer2.json'
if _l2p.exists():
    _l2 = json.loads(_l2p.read_text(encoding='utf-8'))
    (ROOT.parent / 'docs' / 'yakjido' / 'data' / 'ix2.json').write_text(json.dumps({'pairs': _l2['pairs'], 'groups': _l2['groups'], 'dups': _l2.get('dups', [])}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
# 메디나눔 통합 찾기 목록(10-26 Main) — 다른 네 앱이 약지도 글을 찾을 때 받는 작은 목록. 본문은 빼고 제목·한 줄·찾는 말·길만(100 KB 안쪽)
def _mnx():
    import glob as _g
    S, Dg = [], []
    for f in sorted(_g.glob(str(ROOT / 'content' / 'symptoms*.json'))):
        d = json.loads(open(f, encoding='utf-8').read()); S += d if isinstance(d, list) else d.get('symptoms', [])
    for f in sorted(_g.glob(str(ROOT / 'content' / 'drugs*.json'))):
        d = json.loads(open(f, encoding='utf-8').read()); Dg += d if isinstance(d, list) else d.get('drugs', [])
    def one(t): return re.sub(r'\*\*', '', str(t or '')).split('\n')[0][:70]
    H = []
    for s_ in S:
        H.append({'id': 's:' + s_['id'], 't': s_['name'], 's': one(s_.get('short') or s_.get('lead')), 'k': (s_.get('tags') or [])[:8], 'u': '#/symptom/' + s_['id']})
    for d_ in Dg:
        k_ = list(d_.get('for') or [])[:6] + [p_.get('name', '').split(' ')[0] for p_ in (d_.get('products') or [])[:4] if isinstance(p_, dict)]
        H.append({'id': 'd:' + d_['id'], 't': d_.get('name') or d_['id'], 's': one(d_.get('tagline')), 'k': [x for x in k_ if x][:10], 'u': '#/drug/' + d_['id']})
    for gid, g_ in _rx.get('guides', {}).items():
        H.append({'id': 'rx:' + gid, 't': g_.get('title', ''), 's': one(g_.get('short')), 'k': ['처방약', '복용법'], 'u': '#/rx/' + gid})
    o = json.dumps({'앱': 'yakjido', '판': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d'), '항목': H}, ensure_ascii=False, separators=(',', ':'))
    (ROOT.parent / 'docs' / 'yakjido' / 'medinanum-search.json').write_text(o, encoding='utf-8')
    print(f'통합 찾기 목록 {len(H)}개 · {len(o.encode()) // 1024} KB')
_mnx()
# 다섯 언어 사전(10-27) — yakjido/i18n/<lang>.json → docs/yakjido/data/i18n/<lang>.json (한국어·한국이면 받지 않음)
_i18 = ROOT.parent / 'docs' / 'yakjido' / 'data' / 'i18n'; _i18.mkdir(parents=True, exist_ok=True)
for _f in sorted((ROOT / 'i18n').glob('[a-z][a-z].json')) if (ROOT / 'i18n').exists() else []:
    _d = json.loads(_f.read_text(encoding='utf-8'))
    # 안 보이는 찾는 말(seo.json · 10-27 Main) — 그 언어로 검색할 때만 쓰는 숨은 태그(번역 이름이 「発熱」「发烧」 같은 말과 달라도 찾게)
    _sp = ROOT / 'seo.json'
    if _sp.exists():
        for _k, _v in json.loads(_sp.read_text(encoding='utf-8')).items():
            _kind, _id = _k.split(':', 1); _w = (_v.get('찾는말') or {}).get(_f.stem)
            if _w and _kind == 'sym': _d.setdefault('sym', {}).setdefault(_id, {})['find'] = _w
    (_i18 / _f.name).write_text(json.dumps(_d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
# 11-12 core.json 나누기 1단계 — 출처(압축 약 90 KB)는 data/src.json. 출처 칩만 쓰므로 본문과 동시에 받되 화면은 기다리지 않는다(칩은 도착하면 그 자리에서 바뀐다)
src = core.pop('sources', {})
js_src = json.dumps(src, ensure_ascii=False, separators=(',', ':'))
jc = json.dumps(core, ensure_ascii=False, separators=(',', ':'))
j = json.dumps(inline, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
# 10-21 검수자가 판을 구분하도록 한국 시각 날짜·시:분(컨테이너는 UTC 라 하루 늦게 찍혔다)
_kst = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
stamp = _kst.strftime('%Y-%m-%d %H:%M')
# 낱알식별(pills.json) 중 성분 칸이 빈 일반약을 «같은 품목기준코드(seq)»의 e약은요 성분으로 채운다 — 이름 짐작 없이 코드가 같을 때만.
# 사진으로 담은 약의 겹침 판정(같은 성분 두 번)이 성분을 몰라 초록으로 나오던 것(2026-10-13 자체 검수 3-03). 다시 돌려도 같은 결과.
_pd = ROOT.parent / 'docs' / 'yakjido' / 'data'
if (_pd / 'pills.json').exists() and (_pd / 'easy-index.json').exists():
    _seq = {x['seq']: x['i'] for x in json.loads((_pd / 'easy-index.json').read_text(encoding='utf-8')) if x.get('seq') and x.get('i')}
    _pl = json.loads((_pd / 'pills.json').read_text(encoding='utf-8')); _n = 0
    for _x in _pl:
        if not _x.get('ingr') and _x.get('seq') in _seq: _x['ingr'] = '|'.join(_seq[_x['seq']]); _n += 1
    # 그래도 빈 것은 식약처 의약품 상세 «원료약품 및 분량»을 품목기준코드별로 받아 둔 tools/pill-ingr.json 으로(2026-10-13 실사용 검수 2차 A3 —
    # 판콜에이캡슐·펜잘나이트·게보린쿨다운이 성분 없이 담겨 타이레놀과의 겹침을 놓치던 것). 받는 도구: tools/pill_ingr_scrape.py
    _pi = ROOT / 'tools' / 'pill-ingr.json'
    _pi = json.loads(_pi.read_text(encoding='utf-8')) if _pi.exists() else {}
    for _x in _pl:
        if not _x.get('ingr') and _pi.get(_x.get('seq')): _x['ingr'] = '|'.join(_pi[_x['seq']]); _n += 1
    import re as _rb; _r0b = _rb.compile('[가-힣]')
    _pm = ROOT / 'tools' / 'permits.json'   # 식약처 허가 목록의 주성분(품목기준코드가 같을 때만)
    if _pm.exists():
        _pmi = {x[0]: x[4] for x in json.loads(_pm.read_text(encoding='utf-8')) if x[4] and _r0b.search(x[4])}   # 한글 성분만 — 허가 목록 칸은 영어라 성분 사전과 안 맞는다(10-14)
        for _x in _pl:
            # 허가 목록의 한글 주성분이 있으면 그것이 원본이다 — 이름 끝 괄호는 맛 이름일 때가 있다(「트로앤텍트로키(페퍼민트)」가 페퍼민트 캡슐로 읽히던 것, 10-14)
            if _pmi.get(_x.get('seq')) and _x.get('ingr') != _pmi[_x['seq']]: _x['ingr'] = _pmi[_x['seq']]; _n += 1
    if _n:
        (_pd / 'pills.json').write_text(json.dumps(_pl, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        print(f'낱알 성분 채움 {_n}건(같은 품목기준코드 · 식약처 상세)')
    if _pm.exists() and (_pd / 'pills-rx.json').exists():   # 처방약 낱알도 허가 목록의 한글 주성분으로(이름 괄호에 없는 복합 성분까지)
        _pr = json.loads((_pd / 'pills-rx.json').read_text(encoding='utf-8')); _m = 0
        for _x in _pr:
            if _pmi.get(_x.get('seq')) and _x.get('ingr') != _pmi[_x['seq']]: _x['ingr'] = _pmi[_x['seq']]; _m += 1
        if _m: (_pd / 'pills-rx.json').write_text(json.dumps(_pr, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print(f'처방약 낱알 성분 {_m}건 허가 목록대로')
jd = json.dumps(detail, ensure_ascii=False, separators=(',', ':'))
# 본문 판(DATAV)은 core·detail·지연 로드 자료 내용의 해시 — 같은 날 두 번 빌드해도 내용이 바뀌면 휴대폰이 새 본문을 받는다(2026-10-13 자체 검수 5-02)
_lazy = b''.join(f.read_bytes() for f in sorted((ROOT.parent / 'docs' / 'yakjido' / 'data').rglob('*.json')) if f.name not in ('core.json', 'detail.json', 'src.json') or f.parent.name != 'data')   # 지연 로드 자료도 바뀌면 판이 바뀐다(5-02)
datav = hashlib.sha1((jc + jd + js_src).encode('utf-8') + _lazy).hexdigest()[:10]
out = shell.replace('<!--DATA-->', j).replace('__BUILD__', stamp).replace('__DATAV__', datav)
# 2026-10-13 상용화 점검 — 배포본에서는 «줄 전체가 주석»인 /* … */ 덩어리를 뺀다(원본은 그대로). 휴대폰마다 개발 메모 수백 개를 내려받던 것 —
# 첫 화면 압축 225 → 192 KB. 줄 중간·코드 뒤의 주석은 건드리지 않는다(문자열 안일 수 있어서).
import re as _re
out = _re.sub(r'(?m)^[ \t]*/\*(?:(?!\*/).)*?\*/[ \t]*\n', '', out, flags=_re.S)
# 줄 앞 들여쓰기도 뺀다(압축 약 2 KB) — 화면 글은 HTML 이 빈칸을 접고, 줄바꿈을 살리는 칸(pre-line)도 줄 앞 빈칸은 버린다.
# 들여쓰기가 뜻을 갖는 글(pre·pre-wrap)은 셸에 없다(2026-10-13, 제품 이름 검색 확대로 첫 화면 225 KB → 예산 224 KB)
out = _re.sub(r'(?m)^[ \t]+', '', out)
pages = ROOT.parent / 'docs' / 'yakjido'
pages.mkdir(parents=True, exist_ok=True)
(pages / 'index.html').write_text(out, encoding='utf-8')
(pages / 'data').mkdir(parents=True, exist_ok=True)
(pages / 'data' / 'core.json').write_text(jc, encoding='utf-8')
(pages / 'data' / 'detail.json').write_text(jd, encoding='utf-8')
(pages / 'data' / 'src.json').write_text(js_src, encoding='utf-8')
print(f'첫 화면 {len(out)/1024:.0f} KB · 본문 data/core.json {len(jc)/1024:.0f} KB')
# 기내 모드(10-27) — 받아 둘 파일 목록·크기(설정 「기내에서 쓰기」가 읽는다)
_dd = ROOT.parent / 'docs' / 'yakjido' / 'data'
_off = [{'n': f.name, 'b': f.stat().st_size} for f in sorted(_dd.glob('*.json')) if f.name != 'offline.json']
_off_i = [{'n': f.name, 'b': f.stat().st_size} for f in sorted((_dd / 'i18n').glob('*.json'))] if (_dd / 'i18n').exists() else []
_off_x = [{'n': str(f.relative_to(ROOT)), 'b': f.stat().st_size} for _d in ('fonts', 'vendor') if (ROOT / _d).exists() for f in sorted((ROOT / _d).rglob('*')) if f.is_file() and 'ocr' not in f.parts and 'pdf' not in f.parts]   # 11-18 사진 글자 읽기 도구(약 12 MB)는 기내 받기에 넣지 않고 처음 쓸 때만
(_dd / 'offline.json').write_text(json.dumps({'data': _off, 'i18n': _off_i, 'ext': _off_x}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
# 찾아오기(10-27 Main · 요청서 20261027_찾아오기_중국) — medinanum.com 짧은 판 재료. 화면엔 안 보임. seo.json(검색제목·검색설명·찾는말 다섯 언어) + 글 첫 단락·할 일·이럴 땐 바로·주소·출처
def _seo():
    import re as _re
    sp = ROOT / 'seo.json'   # content/ 밖 — content/*.json 은 첫 화면에 실린다
    if not sp.exists(): return
    seo = json.loads(sp.read_text(encoding='utf-8'))
    plain = lambda t: _re.sub(r'\s+', ' ', _re.sub(r'\*\*|<[^>]+>', '', str(t or ''))).strip()
    def cut(t, n):   # 문장 끝에서 자른다(한 문장이 넘치면 비움 — 말을 중간에 끊지 않는다)
        t = plain(t); out = ''
        for m in _re.finditer(r'[^.!?。？！]+(?:[.!?。？！]["”’」)]*)?', t):
            if len(out + m.group(0)) > n: break
            out += m.group(0)
        return out.strip()
    act = lambda t: bool(_re.search(r'(세요|마세요|두세요|하세요)[.!]?$', t))   # 할일 = 이용자가 지금 할 행동(동사로 끝남) — 설명 문장(「도움이 돼요」)은 넣지 않는다(10-27 Main)
    first = lambda t: (_re.match(r'[^.!?。？！]+(?:[.!?。？！]["”’」)]*)?', plain(t)) or [''])[0].strip()
    srcs = {}
    for f in sorted((ROOT / 'content').glob('sources*.json')): srcs.update(json.loads(f.read_text(encoding='utf-8')))
    def src1(ids):
        ids = [x for x in (ids or []) if x in srcs]
        g = [x for x in ids if '지침' in srcs[x].get('type', '')] or ids
        return _re.sub(r'\s*\(.*?\)\s*$', '', srcs[g[0]]['label']).strip() if g else ''
    syms = {}
    for f in sorted((ROOT / 'content').glob('symptoms*.json')):
        v = json.loads(f.read_text(encoding='utf-8')); v = v if isinstance(v, list) else v.get('symptoms', [])
        for x in v: syms.setdefault(x['id'], {}).update(x)
    rx = json.loads((ROOT / 'rxguide.json').read_text(encoding='utf-8')).get('guides', {})
    dicts = {L: json.loads((ROOT / 'i18n' / f'{L}.json').read_text(encoding='utf-8')) for L in ('en', 'es', 'ja', 'zh') if (ROOT / 'i18n' / f'{L}.json').exists()}
    for L in ('ko', 'en', 'es', 'ja', 'zh'):
        out = {}
        for key, v in seo.items():
            kind, gid = key.split(':', 1)
            if L not in v.get('검색제목', {}): continue
            e = {'검색제목': v['검색제목'][L], '검색설명': v['검색설명'][L], '찾는말': v.get('찾는말', {}).get(L, [])[:10]}
            T = dicts.get(L, {})
            if kind == 'sym' and gid in syms:
                s0 = syms[gid]; t = T.get('sym', {}).get(gid, {})
                e['첫단락'] = cut(s0.get('lead'), 200) if L == 'ko' else cut(t.get('short', ''), 200)
                # 증상의 먹는 법 줄은 뒤 문장이 조건·예외(「설명서는 함께 먹지 말라고 해요」)라 첫 문장만 떼면 위험 — 한 줄 전체가 40자 안인 것만
                # 먹는 법(how) 다음 스스로 돌보기(selfcare) — 한 줄 전체가 행동 문장인 것만(조건 문장이 잘리지 않게)
                e['할일'] = list(dict.fromkeys(plain(h) for h in (s0.get('how') or []) + (s0.get('selfcare') or []) if 0 < len(plain(h)) <= 40 and act(plain(h))))[:3] if L == 'ko' else []
                er = (s0.get('care') or {}).get('er') or []
                e['바로'] = plain(er[0]) if L == 'ko' and er else plain((t.get('er') or [''])[0])
                if L == 'ko' and e['바로'] and '119' not in e['바로']: e['바로'] += ' → 바로 119'
                e['주소'] = '#/symptom/' + gid; e['출처'] = src1(s0.get('sources'))
            elif kind == 'rx' and gid in rx:
                g = rx[gid]; t = T.get('rx', {}).get(gid, {})
                e['첫단락'] = cut(g.get('lead'), 200) if L == 'ko' else cut(t.get('lead', ''), 200)
                ko_do = [first(o.get('t')) for o in g.get('do', [])]; ok_i = [i for i, h in enumerate(ko_do) if 0 < len(h) <= 40 and act(h)][:3]   # 다른 언어는 한국어에서 고른 같은 줄만
                tr_do = t.get('do') or []
                e['할일'] = [ko_do[i] for i in ok_i] if L == 'ko' else [first(tr_do[i]) for i in ok_i if i < len(tr_do) and first(tr_do[i])]
                if L == 'ko' and len(e['할일']) < 2:   # 하나뿐이면 같은 줄들의 뒷문장에서 스스로 선 행동 문장을 더 찾는다(10-27 Main) — 없으면 그대로
                    for o in g.get('do', []):
                        for m in list(_re.finditer(r'[^.!?。？！]+(?:[.!?。？！]["”’」)]*)?', plain(o.get('t'))))[1:]:
                            h = m.group(0).strip()
                            if 0 < len(h) <= 40 and act(h) and h not in e['할일'] and len(e['할일']) < 3: e['할일'].append(h)
                ers = [o.get('t') for o in g.get('er', [])] if L == 'ko' else (t.get('er') or [])
                e['바로'] = plain(ers[0]) if ers else ''
                e['주소'] = '#/rx/' + gid; e['출처'] = src1(g.get('src'))
            else: continue
            e['할일'] = [h for h in e['할일'] if h not in e.get('첫단락', '') and h not in e.get('바로', '')]   # 첫단락·바로와 겹치지 않게
            out[key] = e
        if out: (pages / f'medinanum-seo.{L}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('찾아오기 medinanum-seo:', len(seo), '편')
_seo()
# 서비스워커 캐시 이름 = 배포 파일 내용의 해시 — 내용이 같으면 같은 이름(파이썬 hash() 는 실행마다 달라 매번 바뀌던 것, 2026-10-13)
_srvjs = (ROOT / 'srv.js').read_text(encoding='utf-8') if (ROOT / 'srv.js').exists() else ''
_srvjs += (ROOT / 'find.js').read_text(encoding='utf-8') if (ROOT / 'find.js').exists() else ''
_srvjs += (ROOT / 'ink.css').read_text(encoding='utf-8') if (ROOT / 'ink.css').exists() else ''   # 11-17 잉크 판도 바뀌면 캐시 이름이 바뀌게   # 찾기 부품도 바뀌면 캐시 이름이 바뀌게(10-14)
_srvjs += ''.join((ROOT / f).read_text(encoding='utf-8') for f in ('terms.html', 'privacy.html') if (ROOT / f).exists())   # 앱 안에서 읽는 약관·방침도(오프라인 캐시, 10-14)
cache_id = hashlib.sha1((out + jc + jd + _srvjs).encode('utf-8')).hexdigest()[:8]
sw = ROOT / 'sw.js'
if sw.exists():
    s = re.sub(r"const CACHE = '[^']*'", f"const CACHE = 'yakjido-{stamp.replace(' ', 'T')}-{cache_id}'", sw.read_text(encoding='utf-8'))
    (pages / 'sw.js').write_text(s, encoding='utf-8')
# 바깥 파일 0(10-27 · 중국·인터넷 막힌 곳) — 글꼴(Pretendard 부분 글꼴 92조각, SIL OFL)·로그인 프로그램(supabase-js)을 배포 묶음 안에
import shutil as _sh
for _d in ('fonts', 'vendor'):
    if (ROOT / _d).exists(): _sh.copytree(ROOT / _d, pages / _d, dirs_exist_ok=True)
for name in ('_headers', 'manifest.webmanifest', 'privacy.html', 'terms.html', 'delete-account.html', 'srv.js', 'find.js', 'photoread.js', 'sangdam.js', 'maltong.js', 'tomakdaehwa.js', 'i18n.js', 'ink.css'):   # terms.html = 약지도 이용약관(첫 동의 화면·설정에서 앱 안으로 읽음, 10-14)   # find.js = 공용 찾기 부품 + 약지도 쪽(검색을 처음 쓸 때 받음, Z8)
    # delete-account.html = 스토어 「계정 삭제 URL」(메디나눔 안내 2026-10-13)   # srv.js = 계정·기록 이어 두기(따로 받는 파일)   # privacy.html = 스토어에 적는 개인정보처리방침 주소
    src = ROOT / name
    if src.exists():
        (pages / name).write_text(src.read_text(encoding='utf-8'), encoding='utf-8')
# 메디나눔 공통 이름(privacy-<앱>.html · delete-account-<앱>.html)으로도 같은 쪽을 둔다 — 옛 주소(privacy.html)는 스토어에 이미 적혀 있어 그대로 둔다
for name, alias in (('privacy.html', 'privacy-yakjido.html'), ('terms.html', 'terms-yakjido.html'), ('delete-account.html', 'delete-account-yakjido.html')):
    if (pages / name).exists(): (pages / alias).write_text((pages / name).read_text(encoding='utf-8'), encoding='utf-8')
# 11-18 스토어(TWA) — https://yakjido.medinanum.com/.well-known/assetlinks.json 자리(지문은 서명 뒤 well-known/assetlinks.json 에 넣는다)
if (ROOT / 'well-known' / 'assetlinks.json').exists():
    (pages / '.well-known').mkdir(exist_ok=True); (pages / '.well-known' / 'assetlinks.json').write_text((ROOT / 'well-known' / 'assetlinks.json').read_text(encoding='utf-8'), encoding='utf-8')
for ic in (ROOT / 'icons').glob('*'):
    (pages / ic.name).write_bytes(ic.read_bytes())

# ── 앱 아이콘 ──────────────────────────────────────────────────────────────
# 정본은 **현욱님이 주신 art/icon-1024.png** 다. 빌드는 이 파일을 «읽기만» 한다.
#
# 2026-09-21 사고: 예전 빌드는 art/icon.svg 로 art/icon-1024.png 를 «덮어썼다».
# 현욱님이 원본 파일을 올려 주셔도 빌드 한 번이면 지워지는 구조였다.
# → 이제 art/ 안에는 아무것도 쓰지 않는다. 내보내는 곳은 docs/ 뿐이다.
#
# icon.svg 는 «같은 그림을 벡터로 옮긴 보조본»이다. 작은 크기에서 더 선명해서
# docs/ 아이콘을 구울 때만 쓰고, 래스터 원본과 어긋나면 래스터가 이긴다.
src_icon = None
for ext in ('.png', '.webp', '.jpg'):
    f = ROOT / 'art' / ('icon-1024' + ext)
    if f.exists(): src_icon = f; break
svg_icon = ROOT / 'art' / 'icon.svg'
mask_svg = ROOT / 'art' / 'icon-maskable.svg'
SIZES = ((1024, 'icon-1024.png'), (512, 'icon-512.png'), (192, 'icon-192.png'), (180, 'icon-180.png'))
if src_icon:
    try:
        from PIL import Image
        before = src_icon.read_bytes()              # 빌드가 원본을 건드렸는지 끝에서 확인한다
        im = Image.open(src_icon).convert('RGBA')
        if im.width != im.height:
            side = min(im.width, im.height); im = im.crop((0, 0, side, side))
        bg = Image.new('RGBA', im.size, (250, 248, 243, 255))
        bg.alpha_composite(im); im = bg.convert('RGB')
        baked = False
        if svg_icon.exists():
            try:                                     # 벡터가 있으면 크기마다 다시 그린다(가장자리가 산다)
                import cairosvg
                for size, name in SIZES:
                    cairosvg.svg2png(url=str(svg_icon), write_to=str(pages / name), output_width=size, output_height=size)
                cairosvg.svg2png(url=str(mask_svg if mask_svg.exists() else svg_icon),
                                 write_to=str(pages / 'icon-maskable-512.png'), output_width=512, output_height=512)
                baked = True
            except Exception as e:
                print('아이콘 벡터 굽기 건너뜀(래스터로 대신):', e)
        if not baked:
            for size, name in SIZES:
                im.resize((size, size), Image.LANCZOS).save(pages / name, 'PNG')
            # ── 안드로이드용 maskable 아이콘 ────────────────────────────────
            # 런처가 아이콘을 동그라미·네모·물방울로 잘라낸다. 규칙은 둘이다.
            #   ① 바탕색이 네 변 끝까지 차 있어야 한다 (안 그러면 원 밖에 흰 테가 생긴다)
            #   ② 그림은 «가운데 지름 80% 원» 안에 들어와야 한다 (밖은 잘려 나간다)
            # 예전 코드는 80% 로 줄여 (6,6) 픽셀 색으로 채웠는데, 그 자리가 크림색 여백이라
            # 정확히 ①을 어겼다. 지금은 파란 바탕의 그라데이션을 좌표 1차식으로 맞춰 새로 깔고,
            # 그림만 떼어 안전원에 맞게 줄여 얹는다.
            try:
                import numpy as _np
                _sq = im.crop((int(im.width * .1), int(im.height * .1),
                               int(im.width * .9), int(im.height * .9))).resize((512, 512), Image.LANCZOS)
                _a = _np.array(_sq).astype(float)
                _alpha = _np.clip((_a.sum(axis=2) - 430) / 130.0, 0, 1)      # 흰·연파랑 그림만 1 에 가깝다
                _yy, _xx = _np.mgrid[0:512, 0:512]
                _ok = _alpha < 0.05
                _A = _np.stack([_xx[_ok], _yy[_ok], _np.ones(_ok.sum())], axis=1)
                _bg = _np.zeros((512, 512, 3))
                for _c in range(3):
                    _k, *_ = _np.linalg.lstsq(_A, _a[:, :, _c][_ok], rcond=None)
                    _bg[:, :, _c] = _k[0] * _xx + _k[1] * _yy + _k[2]
                _ys, _xs = _np.where(_alpha > 0.5)
                _r = _np.sqrt((_xs - 256.) ** 2 + (_ys - 256.) ** 2).max()
                _s = max(64, int(512 * (200.0 / _r)))                        # 안전원 반지름 205 보다 조금 안쪽
                _art = Image.fromarray(_np.dstack([_a, _alpha * 255]).astype('uint8'), 'RGBA').resize((_s, _s), Image.LANCZOS)
                _out = Image.fromarray(_np.clip(_bg, 0, 255).astype('uint8'), 'RGB').convert('RGBA')
                _out.alpha_composite(_art, ((512 - _s) // 2, (512 - _s) // 2))
                _out.convert('RGB').save(pages / 'icon-maskable-512.png', 'PNG')
            except Exception as _e:
                print('maskable 아이콘은 단순 확대로 대신합니다:', _e)
                im.resize((640, 640), Image.LANCZOS).crop((64, 64, 576, 576)).save(pages / 'icon-maskable-512.png', 'PNG')
        assert src_icon.read_bytes() == before, 'ERROR: 빌드가 art/ 의 아이콘 원본을 고쳤습니다'
        print(f'앱 아이콘 ← art/{src_icon.name}' + (' + icon.svg' if baked else '') + ' (원본은 읽기만 합니다)')
    except Exception as e:
        print('아이콘 재생성 건너뜀:', e)

# 11-17 현욱님 새 로고(흰 바탕 + 물색 알약 잉크 얼굴 · yozm-health med/_아이콘/약지도_*.png) — 주신 파일을 그대로 쓴다.
# 위에서 art/icon-1024.png 로 구운 것(옛 파란 바탕용 maskable 계산 포함)을 icons/ 의 주신 크기로 덮는다. 옛 아이콘은 yakjido/_옛아이콘/
for ic in (ROOT / 'icons').glob('icon-*.png'):
    (pages / ic.name).write_bytes(ic.read_bytes())
counts = {k: (len(v) if isinstance(v, (list, dict)) else 1) for k, v in data.items()}
print(f'배포본 → {pages}/index.html · {len(out)//1024} KB · {counts}')
print('삽화:', ', '.join(found) if found else '없음 (yakjido/art/ 에 PNG 를 넣으면 자동 반영)')
