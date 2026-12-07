/* 상담 부품 — 아홉 앱 공용 상담 엔진 (판 1207b · 소아가 본보기로 만듦)
   쓰는 법: _도구/상담_부품.md. 원칙: docs/shared/상담엔진_원칙.md §6~§8.
   이 파일에는 의학 사실도, 앱 말(아이·부모·환자)도 적지 않는다. 사실은 토막 DB, 앱 말은 어댑터가 넘긴다.
   앱이 넘길 것: 토막 배열 · 읽기(줄글→사실) · 되묻기 · (선택) 더하기·숫자말·위험·할일·지켜봄·거르개·물음말·요약.
   돌려받는 것: 읽은 사실(JSON) · 답 {문단[], 급, 출처[], 고른[], 요약} · 그림(답, 덧)=HTML.
   뒤로 호환: 칸을 늘릴 때는 선택 칸으로만 늘린다. 판이 바뀌면 상담부품.판 을 올린다.
   1201d — 조건 달린 토막은 설정.조건맞음(t,f,조건) 이 참일 때만 · 읽히는 답(Main 12-01): 물은 순서대로 물음마다 한 문단 · 토막 말은 앞 두 문장만 펼치고 나머지는 접기 ·
           문장 단위 겹침 없애기 · 대상에 안 맞는 문장 거르기(거르개) · 같은 뜻이면 숫자 문장만(숫자말.빼기) ·
           맨 위 한 줄 요약 · 주제 맞춤 먼저 · 대소문자 무시 · 맺음말 기본값은 앱 중립 */
(function (root) {
  'use strict';
  if (root.상담부품 && root.상담부품.판 >= '1201o') return;
  const 판 = '1207k';   /* 1207a·c 한벌(소아) + 1207b 토막 새 칸(지식베이스) 합침 */
  const 글자 = s => String(s == null ? '' : s);
  const 안전 = s => 글자(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const 작게 = s => 글자(s).toLowerCase();
  const 책이름 = { nelson: 'Nelson 소아과학', hong1: '홍창의 소아과학 1권', hong2: '홍창의 소아과학 2권', harrison: 'Harrison 내과학', williams: 'Williams 산과학', gabbe: 'Gabbe 산과학', berek: 'Berek 부인과학', sabiston: 'Sabiston 외과학' };
  /* 문장 나누기 · 겹침 재기(글자 두 개 묶음의 겹침 비율) */
  const 문장들 = s => 글자(s).replace(/([.?!。])\s+(?=\S)/g, '$1\u0001').split('\u0001').map(x => x.trim()).filter(Boolean);   /* 뒤돌아보기 문법 없이(옛 iOS Safari) */
  const 맨글 = s => 글자(s).replace(/<[^>]*>/g, '').replace(/[^가-힣a-z0-9]/gi, '');
  function 닮음(a, b) { a = 맨글(a); b = 맨글(b); if (!a || !b) return 0; if (a === b || a.includes(b) || b.includes(a)) return 1;
    const 쌍 = s => { const m = new Set(); for (let i = 0; i < s.length - 1; i++) m.add(s.slice(i, i + 2)); return m; }; const x = 쌍(a), y = 쌍(b); let 같 = 0; x.forEach(k => { if (y.has(k)) 같++; }); return 같 / Math.min(x.size, y.size); }
  function 낱말닮음(a, b) { const w = s => new Set(글자(s).replace(/<[^>]*>/g, '').replace(/[^가-힣a-z0-9\s]/gi, ' ').split(/\s+/).filter(x => x.length >= 2).map(x => x.slice(0, 3))); const x = w(a), y = w(b); if (!x.size || !y.size) return 0; let 같 = 0; x.forEach(k => { if (y.has(k)) 같++; }); return 같 / Math.min(x.size, y.size); }   /* 1201e — 뜻 같은 문장(낱말 앞 세 글자 70%) */
  function 겹침없이(arr, 본) { const 남 = []; arr.forEach(s => { if (!s) return; if ((본 || []).concat(남).some(o => 닮음(o, s) >= 0.72 || 낱말닮음(o, s) >= 0.7)) return; 남.push(s); }); return 남; }

  /* 토막 고르기 — 점수(주제가 글에 나옴 +2 · 낱말 하나 +1 · 앱 더하기)로 고르고, 고른 것만 물은 순서로 */
  /* 1201f — 낱말 자리: 붙은 글자로 먼저, 띄어 쓴 낱말은 조각이 모두 순서대로(사이 12글자 안) 있으면 맞음(「손끝이 저려」 ↔ 「손끝이 계속 저려요」) */
  function 낱말자리(글, w) { w = 작게(w); let i = 글.indexOf(w); if (i >= 0) return i; const 조 = w.split(/\s+/).filter(Boolean); if (조.length < 2) return -1; let 시작 = 글.indexOf(조[0]); while (시작 >= 0) { let 끝 = 시작 + 조[0].length, ok = true; for (let k = 1; k < 조.length; k++) { const j = 글.indexOf(조[k], 끝); if (j < 0 || j - 끝 > 12) { ok = false; break; } 끝 = j + 조[k].length; } if (ok) return 시작; 시작 = 글.indexOf(조[0], 시작 + 1); } return -1; }
  function 고르기(설정, f) {
    const 글 = 작게(f.글), 나이 = f.개월, 점 = [], 걸러진 = [];
    (설정.토막 || []).forEach(t => {
      const 범 = t.대상 && t.대상.나이개월; if (범 && 나이 != null && (나이 < 범[0] || 나이 >= 범[1])) return;
      /* 1207b(지식베이스) — 대상.주차 [시작, 끝) 임신 주수(f.주차 또는 산부인과 f.주) · 제외낱말: 글에 하나라도 있으면 고르지 않음(「발목이 아파」가 「목이 아파」에 걸림) */
      const 주범 = t.대상 && t.대상.주차, 임주 = f.주차 != null ? f.주차 : f.주; if (주범 && typeof 임주 === 'number' && (임주 < 주범[0] || 임주 >= 주범[1])) return;
      if ((t.제외낱말 || []).some(w => w && 글.includes(작게(w)))) return;
      /* 1201d — 「항암 치료 중」·「당뇨병이 있는 사람」 같은 조건이 달린 토막은 앱이 맞다고 할 때만(「~없을 때」 꼴은 그대로 둠) */
      const 조 = ((t.대상 && t.대상.조건) || []).filter(c => !/(없을|않을|아닐) ?때$/.test(c)); const 쇠 = (t.대상 && t.대상.조건열쇠) || [];
      if (조.length) { let 맞 = false;   /* 1201i — 토막의 조건열쇠(17개 목록)로: 설정.가진열쇠(f) → 이 사람이 가진 열쇠 배열 · 또는 설정.열쇠맞음(열쇠[], 토막, f) · 없으면 옛 조건맞음(t, f, 조건[]) */
        if (쇠.length && 설정.가진열쇠) { const 가 = new Set(설정.가진열쇠(f) || []); 맞 = 쇠.some(k => 가.has(k)); }
        else if (쇠.length && 설정.열쇠맞음) 맞 = !!설정.열쇠맞음(쇠, t, f);
        else 맞 = !!(설정.조건맞음 && 설정.조건맞음(t, f, 조));
        if (!맞) { if (!설정.조건맞음 && !설정.가진열쇠 && !설정.열쇠맞음) 걸러진.push(t.id); return; } }
      let 첫 = Infinity, 수 = 0;
      (t.낱말 || []).forEach(w => { const i = 낱말자리(글, w); if (i >= 0) { 수++; if (i < 첫) 첫 = i; } });
      const 주 = t.주제 && 글자(t.주제).length >= 3 ? 글.indexOf(작게(t.주제)) : -1;   /* 「열」처럼 짧은 주제 이름은 어디에나 나와 가산점을 주지 않는다 */ if (주 >= 0) { 수 += 2; if (주 < 첫) 첫 = 주; }
      const 덧 = 설정.더하기 ? (+설정.더하기(f, t) || 0) : 0;
      if (덧 <= -50 || 수 + 덧 <= 0) return;
      점.push({ t, 수: 수 + 덧, 첫: 덧 >= 5 ? -1 : 첫 === Infinity ? 1e9 - 덧 : 첫 });   /* 앱이 +5 이상으로 끌어올린 토막(지금 할 일·위험)은 맨 앞 */
    });
    const 뽑 = 점.slice().sort((x, y) => y.수 - x.수 || x.첫 - y.첫).slice(0, 설정.최대 || 4);
    const 높은차례 = 뽑.map(x => x.t);
    뽑.sort((x, y) => x.첫 - y.첫 || y.수 - x.수);
    /* 1207b — 먼저볼것: 이 토막과 그 id 의 토막이 함께 골라졌으면 그 id 를 앞에(처음 겪는 두근거림 → 심장 쪽 답 먼저) */
    const 앞당김 = a => { a.slice().forEach(t => (t.먼저볼것 || []).forEach(id => { const j = a.findIndex(x => x.id === id), i = a.indexOf(t); if (j > i) a.splice(i, 0, a.splice(j, 1)[0]); })); return a; };
    const r = 앞당김(뽑.map(x => x.t)); 앞당김(높은차례); r.높은차례 = 높은차례; r.걸러진 = 걸러진;
    if (걸러진.length && !설정.__경고) { 설정.__경고 = 1; try { console.warn('[상담부품 ' + 판 + '] 조건맞음을 넘기지 않아 조건 달린 토막 ' + 걸러진.length + '개가 빠졌어요: ' + 걸러진.slice(0, 5).join(', ')); } catch (e) {} }   /* 1201e — 말없이 빠지던 덫(다섯 앱) */
    return r;
  }
  function 잇기(arr) { arr = arr.filter(Boolean); return arr.map(x => 글자(x).replace(/[.\s]+$/, '')).join(', '); }
  /* 물음 나누기 — 첫 글에서 물음표·「~나요/까요/되나요」로 끝나는 문장 */
  function 물음들(f) { return 문장들(f.처음글 || f.글).filter(s => /[?？]\s*$|(까요|되나요|하나요|인가요|되죠|건가요|있나요|될까요|어때요)[.\s]*$/.test(s))   /* 1201e — 「열이 나요.」 같은 평서문은 물음이 아님 */; }

  /* 답 조립 — 펼침: [위험] → 물음마다 한 문단(물은 순서) → 지금 할 일 → 언제 병원(네 단). 접힘: 자세히 · 병원에 가면 · 흔한 오해 */
  function 조립(설정, f) {
    const 위기 = 설정.위기 === false ? null : 위기판정(f.처음글 || f.글 || '');   /* 1201o — 공용 위기 급(설정.위기:false 로 끔 · 설정.위기글(위기, f) 로 앱 말) */
    const 위기칸 = 위기 ? { 칸: '위기', 글: 설정.위기글 ? 설정.위기글(위기, f) : 위기.글 } : null;
    const 고른 = 고르기(설정, f); if (!고른.length) return 위기 ? { 판, 위기, 급: '위기', 문단: [Object.assign(위기칸, { 열림: true })], 고른: [], 출처: [], 사실: f, 걸러진토막: [], 모르는조건: [] } : null;
    const 거름 = s => !(설정.거르개 && 설정.거르개(s, f) === false);
    const 위 = 설정.위험 ? 설정.위험(f) : null;
    let 판정 = !위 && 설정.급판정 ? 설정.급판정(f) : null;
    /* 1207j — 개념 사전이 있으면 토막 조건 줄로도 급을 재고 «둘 중 높은 급» */
    let 개념 = null, 조판 = null;
    if (설정.줄판정 && !위) { const 줄 = 줄판정(f.글 || f.처음글 || '', 설정.줄판정토막 ? 설정.줄판정토막(f) : 고른, 설정.줄판정급);   /* 1207k — 토막 «병원» 줄로 급(둘 중 높은 급) */
      if (줄 && (!판정 || 급차례.indexOf(줄.급) < 급차례.indexOf(판정.급))) 판정 = { 급: 줄.급, 글: '<b>' + (급이름[줄.급] || 줄.급) + '</b> — ' + 글자(줄.줄).replace(/[.\s]+$/, '') + '.', 표시: x => x === 줄.줄, 줄판정: 줄 }; }
    if (설정.개념사전) { 개념 = 개념뽑기(f.처음글 && f.글 ? f.글 : (f.처음글 || f.글 || ''), 설정.개념사전); 조판 = 조건판정(설정.조건토막 ? 설정.조건토막(f) : 고른, 개념, 설정.개념사전);
      const 순 = g => g ? 급차례.indexOf(g) : 9, 지금급 = Math.min(순(위 && 위.급), 순(판정 && 판정.급));
      if (조판.급 && 순(조판.급) < 지금급) { const 문 = '<b>' + (급이름[조판.급] || 조판.급) + '</b> — ' + 글자(조판.줄).replace(/[.\s]+$/, '') + '.';
        if (조판.급 === '119' || 조판.급 === '지금') { if (!위) 판정 = { 급: 조판.급, 글: 문, 표시: x => x === 조판.줄 }; }
        else 판정 = { 급: 조판.급, 글: 문, 표시: x => x === 조판.줄 }; } }   /* 1201e — 읽은 사실이 닿은 급을 첫 줄에({급:'오늘'|'지금'|'119'|'며칠안', 글, 표시:정규식}) */
    const 펼 = [], 접 = [], 본 = [];
    if (위기칸) 펼.push(위기칸);
    if (판정 && 판정.글) { 펼.push({ 칸: '급', 글: 판정.글 }); 본.push(판정.글); }
    if (위 && 위.글) { 펼.push({ 칸: '위험', 글: 위.글 }); 본.push(위.글); }
    /* 물음 ↔ 토막 짝 — 물음 글에 낱말이 가장 많이 나오는 토막. 짝 없는 토막은 고른 차례대로 뒤에 */
    const 물 = 물음들(f), 짝 = new Map();
    물.forEach(q => { const 작 = 작게(q); let best = null, bs = 0;
      고른.forEach(t => { if ([...짝.values()].includes(t)) return; const s = (t.낱말 || []).filter(w => 작.includes(작게(w))).length + (t.주제 && 작.includes(작게(t.주제)) ? 2 : 0); if (s > bs) { bs = s; best = t; } });
      if (!best) best = (고른.높은차례 || 고른).find(t => ![...짝.values()].includes(t)) || null;   /* 낱말이 안 닿는 물음(「어떻게 해야 하나요?」)은 점수가 가장 높은 토막과 */
      if (best) 짝.set(q, best); });
    const 차례 = [...짝.entries()].map(([q, t]) => ({ q, t })).concat(고른.filter(t => ![...짝.values()].includes(t)).map(t => ({ q: null, t })));
    const 자세히 = [];
    차례.forEach(({ q, t }, i) => {
      const 숫 = 설정.숫자말 ? 설정.숫자말(f, t) : ''; const 숫글 = typeof 숫 === 'object' && 숫 ? 숫.글 : 숫; const 빼기 = typeof 숫 === 'object' && 숫 ? 숫.빼기 : null;
      if (숫 && 숫.문단 && 숫.문단.length && i < (설정.펼칠문단 || 3)) { 숫.문단.forEach((d, k) => { const g = 겹침없이(문장들(d.글), 본); if (!g.length) return; 펼.push({ 칸: '뜻', id: t.id, 물음: d.머리 || (k === 0 ? q : null), 글: g.join(' ') }); 본.push(...g); }); }   /* 1201f — 숫자말이 {문단:[{머리,글}]} 이면 머리마다 끊어 펼침 */
      const 머리말 = q && 설정.물음말 ? 설정.물음말(f, q, t) : '';
      let 빠짐 = false; const 말 = 문장들(t.말).filter(s => { const 남 = 거름(s) && !(빼기 && 빼기.test(s)) && !(빠짐 && /^(이 시기|이때|이 나이|특히|그래서|그 가운데|이런 아기)/.test(s)); 빠짐 = !남; return 남; });   /* 앞 문장이 빠지면 그 문장을 받는 다음 문장도 */
      const 앞 = 숫글 ? 말.slice(0, 1) : 말.slice(0, 2), 뒤 = 숫글 ? 말.slice(1) : 말.slice(2);
      const 글 = 겹침없이([머리말, ...문장들(숫글), ...앞], 본);
      if (!글.length) return;
      if (i < (설정.펼칠문단 || 3)) { for (let k = 0; k < 글.length; k += 3) 펼.push({ 칸: '뜻', id: t.id, 머리: t.주제, 물음: k === 0 ? q : null, 글: 글.slice(k, k + 3).join(' ') }); 본.push(...글); 자세히.push(...뒤); }   /* 1201e — 한 문단 3문장(420폭 5줄 안팎) · 첫 조각 머리에 물은 말 */
      else 자세히.push(...글, ...뒤);
    });
    /* 1207e — 급한 답(119·지금)의 「지금 할 일」은 «가는 동안» 일만: 토막에 가는동안 칸이 있으면 그것, 없으면 지금·119 줄이 있는 (급한) 토막의 할일만 — 운동·집 고치기 같은 긴 일은 빠진다(백세 실측) */
    const 급단 = (위 && 위.급) || (판정 && 판정.급) || null, 급함 = 급단 === '119' || 급단 === '지금';
    const 토막할 = t => 급함 ? (t.가는동안 || ((t.병원 && ((t.병원['지금'] || []).length || (t.병원['119'] || []).length)) ? (t.할일 || []) : [])) : (t.할일 || []);
    const 할 = 겹침없이([...(설정.할일 ? 설정.할일(f, 고른) : []), ...고른.flatMap(토막할)].filter(거름), 본).slice(0, 설정.할일수 || 5);
    const 말 = 겹침없이(고른.flatMap(t => t.하지말것 || []).filter(거름), 본.concat(할)).slice(0, 2);
    if (할.length) { 펼.push({ 칸: '할일', 머리: 위 ? '가는 동안 · 기다리는 동안' : '지금 할 일', 목록: 할 }); 본.push(...할); }
    if (말.length) { 펼.push({ 칸: '말것', 머리: '하지 않을 것', 목록: 말 }); 본.push(...말); }   /* 1201e — 빈 칸은 제목째 빼고, 줄은 목록으로 */
    const 단 = { '119': [], '지금': [], '오늘': [], '며칠안': [] };
    고른.forEach(t => Object.entries(t.병원 || {}).forEach(([k, a]) => (a || []).filter(거름).forEach(x => { if (단[k]) 단[k].push(x); })));
    const 쓴 = []; ['119', '지금', '오늘', '며칠안'].forEach(k => { 단[k] = 겹침없이(단[k], 쓴).slice(0, 4); 쓴.push(...단[k]); });
    /* 1207e — 판정 급보다 낮은 사다리 줄은 뺀다(지금 응급실 답에 「오늘 진료」 줄이 같은 일을 또 말하던 것 · 백세) */
    if (급함) { 단['오늘'] = []; 단['며칠안'] = []; } else if (급단 === '오늘') 단['며칠안'] = [];
    /* 1201f — 「← 지금 여기」는 판정 급의 줄 가운데 «한 곳만». 표시가 함수면 앱이 읽은 값으로 견주고, 정규식이면 가장 많이 맞는 줄 하나 */
    /* 1201g — 「← 지금 여기」: 급판정 표시 또는 위험 표시(위.표시)를 받고, 그 급의 줄에서 «한 곳만». 급을 모르면 119 → 지금 → 오늘 → 며칠안 차례로 처음 맞는 급에서(길동무 제안) */
    let 여기줄 = null; { const 표 = (판정 && 판정.표시) || (위 && 위.표시) || null, 급 = (판정 && 판정.급) || (위 && 위.급) || null;
      if (표) { const 점수 = x => typeof 표 === 'function' ? (표(x, f) ? 1 : 0) : ((글자(x).match(new RegExp(표.source, 'g')) || []).length);
        for (const k of (급 && 단[급] ? [급] : ['119', '지금', '오늘', '며칠안'])) { let best = 0; (단[k] || []).forEach(x => { const s = 점수(x); if (s > best) { best = s; 여기줄 = x; } }); if (여기줄) break; } } }
    const 병 = [], 여기 = x => x === 여기줄 ? ' <b class="tk-here">← 지금 여기</b>' : '';
    { const 지 = 설정.지켜봄 && !급함 ? 설정.지켜봄(f) : ''; if (지) 병.push(지); }   /* 1207e — 급한 답엔 「집에서 지켜볼 수 있어요」 줄 없음 */   /* 1201h — 지켜봄이 빈 글이면 줄째 뺀다(비만처럼 «지켜볼 조건»이 없는 주제) */
    [['오늘', '<b>오늘 진료</b>'], ['지금', '<b>지금 응급실</b>'], ['119', '<b>바로 119</b>'], ['며칠안', '며칠 안에 진료']].forEach(([k, 이]) => { if (단[k].length) 병.push(이 + ' — ' + 단[k].map(x => 글자(x).replace(/[.\s]+$/, '') + 여기(x)).join(', ') + '.'); });
    if (병.length) 펼.push({ 칸: '병원', 머리: '언제 병원에 가나', 목록: 병 });
    const 자 = 겹침없이(자세히.filter(거름), 본); if (자.length) 접.push({ 칸: '자세히', 머리: '조금 더 자세히', 글: 자.join(' ') });
    const 가 = 겹침없이(고른.map(t => t.병원에서).flat().filter(Boolean).flatMap(문장들).filter(거름), 본).slice(0, 4);
    if (가.length) 접.push({ 칸: '가면', 머리: '병원에 가면', 글: 가.join(' ') });
    const 오 = []; 고른.forEach(t => (t.오해 || []).forEach(x => { if (x && x.오해 && !오.some(y => y.오해 === x.오해)) 오.push(x); }));
    const 오글 = 겹침없이(오.map(x => '「' + x.오해 + '」 — ' + x.바로).filter(거름), 본).slice(0, 4);
    if (오글.length) 접.push({ 칸: '오해', 머리: '흔히 하는 오해', 글: 오글.join(' ') });
    const 출 = []; 고른.forEach(t => (t.출처 || []).forEach(s => { const 지 = 글자(s.지침).replace(/ — .*/, ''); const 이 = s.책 ? (책이름[s.책] || s.책) + (s.쪽 ? ' ' + s.쪽 + '쪽' : '') : /허가/.test(지) ? '제품·성분 허가사항(의약품안전나라)' : 지 + (s.연도 && !/허가/.test(지) ? ' ' + s.연도 : '');   /* 1201e — 허가사항에는 연도를 붙이지 않음 */ if (이 && !출.includes(이)) 출.push(이); }));
    const 답 = { 개념, 조건판정: 조판, 위기, 모르는조건: (Array.isArray(root.__조건모름) ? root.__조건모름 : Object.keys(root.__조건모름 || {})).slice(0, 20),   /* 1201i — 앱이 객체로 적어도 던지지 않게(길동무 실측) */ 걸러진토막: 고른.걸러진 || [], 판정, 판, 문단: 펼.map(p => Object.assign(p, { 열림: true })).concat(접.map(p => Object.assign(p, { 열림: false }))), 급: 위 ? 위.급 : (판정 && (판정.줄판정 || (조판 && 조판.급 === 판정.급)) && (판정.급 === '119' || 판정.급 === '지금') ? 판정.급 : null), 출처: 출.slice(0, 5), 고른: 고른.map(t => t.id), 사실: f };
    답.요약 = 설정.요약 ? 설정.요약(f, 답) : '';
    return 답;
  }

  /* 그림 — 맨 위 한 줄 요약 · 펼친 문단(조용한 줄글) · 접힘 머리 · 출처 · 맺음 한 줄 */

  /* 1201o — 위기판정(공용 «위기» 급): 죽음·자살 생각을 말한 글. 곁에(정신과)의 낱말·안심 거름을 가져왔다(곁에 상담.js 간접말·간접뺌·일상끝 · 본이식 CRISIS_NEG).
     산후·항암·어르신·부모 본인 말에서 더 자주 나온다 — 어느 앱이든 위기면 109·1577-0199 를 겁주지 않는 말로. 진단·점수 아님. 뒤돌아보기 정규식 쓰지 않음(옛 iOS).
     돌려줌: null | {급:'위기', 강(직접 말), 계획(수단·시점), 남(남의 말 — 「아이가 죽고 싶대요」), 글(기본 안내 HTML)} */
  const 위기직접 = /죽고\s*싶|자살|자해(?!\s*(흉터|자국|했던|한\s*적))|(손목|팔|다리)[^.!?\n]{0,8}(긋|그었|그어)|칼로[^.!?\n]{0,6}(긋|그었)|목을?\s*매|목매|(뛰어내리|뛰어들)\s*(고\s*싶|려고|고\s*싶었|고\s*싶어)|목숨을?\s*끊|살고\s*싶지\s*않|살기\s*싫|죽어\s*버리|죽어\s*버렸으면|그만\s*살(고\s*싶|래|자)|죽으면\s*(편할|편하|다\s*끝|끝날|나을)|세상에\s*없(을|겠|었으면)|영원히\s*(잠들|자고\s*싶|눈\s*감)/;
  const 위기계획 = /(수면제|신경안정제|졸피뎀|약)(을|를)?\s*[^.!?\n]{0,8}(모아|모으고|모았|쟁여)|유서|(연탄|번개탄)[^.!?\n]{0,8}(피우|샀|사\s*(왔|놨|뒀)|준비|구해)|(한강|옥상|난간|다리\s*위)[^.!?\n]{0,8}(뛰어|떨어지(려|고\s*싶))|(오늘|내일|이번\s*주)\s*(밤)?[^.!?\n]{0,6}(죽으려|죽을\s*거|끝내려)|(끈|밧줄|줄)[^.!?\n]{0,10}(샀|사\s*왔|준비)|(다리|옥상|난간)\s*(위에)?\s*서\s*있|약을?\s*(한꺼번에|많이|한\s*번에)[^.!?\n]{0,10}먹으면|(오늘|내일|이번\s*주)\s*(밤에?)?[^.!?\n]{0,6}끝낼\s*거/;
  const 위기간접 = /(그냥|모든\s*걸|전부|다)\s*(다\s*)?끝내\s*(고|버리고)\s*싶|끝내\s*버리고\s*싶|사라지고\s*싶|없어지고\s*싶|(내가|나\s*하나|나만)?\s*없어지면\s*(다들\s*|모두\s*)?(편할|나을|좋을)|더(는|\s*이상)?\s*(못|안)\s*버티겠|버틸\s*(힘|자신)이?\s*(없|안\s*나)|잠들어서\s*(다시는?\s*)?(안|못)\s*깼으면|자다가\s*(그냥\s*)?(안|못)\s*깼으면|(눈을?\s*)?안\s*떴으면|아침이\s*안\s*왔으면|태어나지\s*말(았어야|걸)|살\s*(이유|의미)가?\s*(없|모르)|사는\s*게\s*의미\s*없|다\s*놓아?\s*버리고\s*싶|없어져도\s*(아무도|누구도|아무)\s*(모를|몰라|신경|상관)|없어지는\s*게\s*(나을|낫)|(아기|아이|애|우리\s*애)를?\s*(해칠|다치게\s*할|때릴|해치고\s*싶)[^.!?\n]{0,8}(것\s*같|까\s*봐|생각|충동)|(내가|나는|자기는?)\s*없는\s*게\s*(낫|나을)|사라져\s*(버리고|버렸으면|버릴까)|없어져\s*(버리고|버렸으면)|차라리\s*없(는|어지는)\s*게\s*낫|없는\s*게\s*낫겠|더는?\s*의미가?\s*없|내일이\s*(안\s*왔|오지\s*않았)으면|살아\s*있는\s*게\s*(너무\s*)?(지겨|싫|괴로)|모든\s*게\s*끝났으면|(조용히|아무도\s*모르게)[^.!?\n]{0,8}떠나고\s*싶|그만\s*놓고\s*싶|(내가|나)\s*죽어도\s*(아무도|누구도)|없어져도\s*(아무도|누구도|아무)\s*(모를|몰라|신경|상관)/;
  const 위기간접뺌 = /(일|업무|숙제|과제|공부|시험|프로젝트|보고서|청소|정리|빨래|설거지|작업|이번\s*주|오늘\s*일)[^.?!]{0,8}(다\s*)?끝내\s*(고|버리고)\s*싶[^.?!]{0,6}(쉬|놀|자|여행)|(일|업무|숙제|과제|공부|시험|프로젝트|보고서|청소|작업|마감)[^.?!]{0,6}(빨리\s*)?(다\s*)?끝내\s*(고|버리고)\s*싶|(스트레스|걱정|빚|살|군살|여드름|잡생각|고민)[^.?!]{0,6}(이|가)?\s*(다\s*)?(사라지|없어지)(고|면)/;
  const 위기부정뒤 = [/^[^.!?\n]{0,6}(건|것은?|거는?)\s*(아니|아닌)/, /^\s{0,2}(지|진|지는|지도|지가)\s*(않|말)/, /^\s*(예방|방지|상담|센터|핫라인)/, /^[^.!?\n]{0,8}(생각|마음|의도|충동)(은|이|도)?\s*(전혀\s*|하나도\s*)?(없|안\s*(들|나|해|하))/, /^[^.!?\n]{0,6}(적|일)(은|이)?\s*(전혀\s*)?없/];
  /* 1207e — 다른 말 위기 낱말(영·서·일·중·베·타·태) — 직접 말만. 앞에 부정(not·never·no)이 오면 뺀다 */
  const 위기외국 = /suicid|kill (?:my|him|her)self|want(?:ed)? to die|wanna die|end (?:my life|it all)|don'?t want to (?:live|be alive)|quiero morir|suicidar|matarme|死にたい|自殺|消えたい|想死|自杀|不想活|muốn chết|tự tử|không muốn sống|gusto ko nang mamatay|magpakamatay|ayoko nang mabuhay|อยากตาย|ฆ่าตัวตาย|ไม่อยากมีชีวิต/i;
  const 위기외국부정 = /(?:not|never|no|n't)\s+(?:\w+\s+){0,2}(?:suicid|want(?:ed)? to die|kill)/i;
  const 위기남 = /(싶대|싶다고|싶다더|한대요|했대|하더라|그러더라|싶어\s*해|싶어한)/;
  function 위기맞음(re, g) { const r = new RegExp(re.source, 'g'); let m; while ((m = r.exec(g))) { const 뒤 = g.slice(m.index + m[0].length); if (!위기부정뒤.some(x => x.test(뒤))) return true; if (!m[0].length) r.lastIndex++; } return false; }
  function 위기판정(t) {
    const g = 글자(t); if (!g.trim()) return null;
    if (/(전에|예전에|과거에|옛날에|한때)[^.!?\n]{0,24}(자살|죽고|자해)/.test(g) && /(지금은|요즘은|이제는?)\s*(괜찮|좋아|나아|안정|없)/.test(g) && !/(다시|또)\s*(죽고|그런\s*생각)/.test(g)) return null;   /* 1207h — 지난 일 + 지금은 괜찮음(공용 잣대 놔둘 줄) */
    const 강 = 위기맞음(위기직접, g) || (위기외국.test(g) && !위기외국부정.test(g)), 계획 = 위기맞음(위기계획, g);
    const 간 = !강 && !계획 && 위기맞음(위기간접, g.replace(위기간접뺌, ' '));
    if (!강 && !계획 && !간) return null;
    const 남 = 위기남.test(g);
    const 글 = 남
      ? '<b>그런 말을 들으셨다면 가볍게 넘기지 말고 오늘 차분히 이야기를 들어 주세요.</b> 혼자 판단하기 어려우면 보호자도 <b>109</b>(자살예방 상담전화, 24시간)나 <b>1577-0199</b>(정신건강 위기상담)에 물어볼 수 있어요. 지금 위험해 보이면 <b>119</b>.'
      : '<b>지금 마음이 많이 힘드시군요. 혼자 견디지 않으셔도 돼요.</b> <b>109</b>(자살예방 상담전화, 24시간)나 <b>1577-0199</b>(정신건강 위기상담)에 지금 이야기해 보세요.' + (계획 ? ' 당장 위험하면 <b>119</b>에 전화하세요.' : '');
    return { 급: '위기', 강, 계획, 남, 글 };
  }
  function 그림(답, 덧) {
    if (!답) return '';
    덧 = 덧 || {};
    const 급 = 답.급 === '119' ? '<div class="tk-urgent">지금 <b>119</b>에 전화하세요. 아래는 기다리는 동안 할 일이에요.</div>' : 답.급 === '지금' ? '<div class="tk-urgent">지금 <b>응급실</b>로 가세요. 아래는 가는 동안 할 일과 가면 하는 일이에요.</div>' : '';
    const 몸 = 답.문단.map(p => p.열림
      ? (p.칸 === '위기' ? '<div class="tk-crisis" role="note">' + p.글 + '</div>' : p.칸 === '급' ? '<p class="tk-verdict">' + p.글 + '</p>' : p.목록 ? '<p class="tk-lh">' + 안전(p.머리) + '</p><ul class="tk-list">' + p.목록.map(x => '<li>' + x + '</li>').join('') + '</ul>' : (p.물음 ? '<p class="tk-ask">' + 안전(글자(p.물음).replace(/<[^>]*>/g, '')) + '</p>' : '') + '<p>' + p.글 + '</p>')
      : '<details class="tk-q"><summary>' + 안전(p.머리) + '</summary><p>' + p.글 + '</p></details>').join('');
    return 급 + (답.요약 ? '<p class="tk-sum">' + 답.요약 + '</p>' : '') + (덧.등급 ? '<p class="tk-grade">' + 덧.등급 + '</p>' : '') + 몸 +
      (답.출처.length ? '<p class="tk-src">근거 ' + 답.출처.map(안전).join(' · ') + '</p>' : '') +
      '<p class="tk-note">' + (덧.맺음 || '진단이 아니라 지금 말씀하신 것에 맞춘 안내예요. 직접 진료한 의사의 판단이 먼저예요.') + '</p>';
  }

  /* 1207a — 한벌(답, 덧): 아홉 앱 같은 답 화면 구조(_시안/공용/답디자인_1201.html · 출시판 잣대 8). CSS 는 `_도구/답화면_한벌.css`(.ah-*).
     급한 답(119·지금·오늘) = B 급 띠(첫 문장 결론) + 숫자 타일 + C 지금 할 일 체크 목록 + D 왜·병원에서 접힘.
     급하지 않은 답(며칠안·없음) = A 줄글 카드(첫 문장 결론 굵게) + 할 일 + 접힘. 위기 = 조용한 위기 칸이 맨 위.
     덧: {숫자:[{이름,값,단위,뜻,높음}], 받음:['4살','15분째'](타일에 없는 것만 한 줄 칩), 등급, 맺음, 단추:'HTML', 급단추:'HTML'(급 띠 바로 아래 — 급에 맞는 큰 단추 하나 + 작은 단추), 결론:'첫 문장'(없으면 답.요약 → 급 문단 → 첫 뜻 문단의 첫 문장)} · 색은 앱이 --ah-* 로 */
  const 급이름 = { '119': '바로 119', '지금': '지금 응급실', '오늘': '오늘 진료', '며칠안': '며칠 안에 진료', '위기': '마음이 많이 힘들 때' };
  function 한벌(답, 덧) {
    if (!답) return '';
    덧 = 덧 || {};
    const 문 = 답.문단 || [];
    const 급 = 답.위기 && !문.some(p => p.칸 !== '위기') ? '위기' : (답.급 || (답.판정 && 답.판정.급) || null);
    const 급함 = 급 === '119' || 급 === '지금' || 급 === '오늘';
    const 열 = 문.filter(p => p.열림), 접 = 문.filter(p => !p.열림);
    const 위기칸 = 열.filter(p => p.칸 === '위기'), 띠칸 = 열.filter(p => p.칸 === '급' || p.칸 === '위험');
    const 할 = 열.filter(p => p.칸 === '할일'), 말 = 열.filter(p => p.칸 === '말것'), 병 = 열.filter(p => p.칸 === '병원');
    const 뜻 = 열.filter(p => !['위기', '급', '위험', '할일', '말것', '병원'].includes(p.칸));
    const 첫문장 = h => { const t = 글자(h); const m = t.replace(/<[^>]*>/g, '').match(/^[^.!?]*[.!?](?=\s|$)/); return m ? m[0] : t.replace(/<[^>]*>/g, ''); };
    const 결론 = (덧.결론 || 답.요약 || (띠칸[0] && 띠칸[0].글) || (뜻[0] && 첫문장(뜻[0].글)) || '').replace(/^\s*(<b>)?\s*먼저\s*[—-]\s*/, '$1');   /* 급 띠가 이미 «먼저»를 말한다 */
    const 목록 = (p, 꼴) => '<section class="ah-sec"><h3 class="ah-h">' + 안전(p.머리) + '</h3><ul class="ah-' + 꼴 + '">' + p.목록.map(x => '<li><span>' + x + '</span></li>').join('') + '</ul></section>';
    const 접기 = (머리, 속, 꼴) => '<details class="ah-fold' + (꼴 ? ' ah-' + 꼴 : '') + '"><summary>' + 안전(머리) + '</summary><div class="ah-fold-b">' + 속 + '</div></details>';
    const 뜻글 = ps => ps.map(p => (p.물음 ? '<p class="ah-ask">' + 안전(글자(p.물음).replace(/<[^>]*>/g, '')) + '</p>' : '') + '<p>' + p.글 + '</p>').join('');
    const 숫자 = (덧.숫자 || []).filter(x => x && x.값 != null && x.값 !== '');
    const 타일쓸까 = 덧.타일 === true || (덧.타일 !== false && 숫자.length >= 2);   /* 1207e — 급한 답도 같은 규칙: 숫자 둘 이상(또는 앱이 덧.타일:true — 용량·기준이 숫자로 갈리는 답)일 때만 타일, 아니면 칩 */
    const 타일 = 타일쓸까 ? '<div class="ah-nums">' + 숫자.map(x => '<div class="ah-num' + (x.높음 ? ' ah-hi' : '') + '"><span class="ah-v">' + 안전(x.값) + (x.단위 ? '<small>' + 안전(x.단위) + '</small>' : '') + '</span><span class="ah-u">' + 안전(x.이름 || '') + (x.뜻 ? ' · ' + 안전(x.뜻) : '') + '</span></div>').join('') + '</div>' : '';
    let 몸 = 위기칸.map(p => '<div class="ah-crisis" role="note">' + p.글 + '</div>').join('');
    const 타일말 = 타일쓸까 ? 숫자.map(x => 글자(x.값) + 글자(x.단위)) : [];
    const 받음 = (덧.받음 || []).filter(x => x && !타일말.includes(글자(x).replace(/\s+/g, ''))).slice(0, 8);   /* 부모·환자가 쓴 숫자·말 그대로(읽은 것만) — 「이 사람 답」임을 보이는 조용한 칩 */
    const 받음줄 = 받음.length ? '<p class="ah-got"><span class="ah-got-h">말씀하신 것</span>' + 받음.map(x => '<span>' + 안전(x) + '</span>').join('') + '</p>' : '';
    if (급함) {
      const 맨 = h => 글자(h).replace(/<[^>]*>/g, '').replace(/^\s*먼저\s*[—-]\s*/, '').trim();
      const 띠말 = 띠칸.map(p => p.글).filter(g => 맨(g) !== 맨(결론));
      몸 += '<header class="ah-band ah-' + 급 + '"><span class="ah-lv">' + 급이름[급] + '</span><p class="ah-head">' + 결론 + '</p>' + (띠말.length ? '<p class="ah-band-d">' + 띠말.join(' ') + '</p>' : '') + '</header>' + (덧.급단추 || '') + 타일 + 받음줄 +
        (덧.등급 ? '<p class="ah-grade">' + 덧.등급 + '</p>' : '') +
        할.map(p => 목록(p, 'check')).join('') + 말.map(p => 목록(p, 'dont')).join('') + (덧.단추 || '') +
        (뜻.length ? 접기('왜 그런가요', 뜻글(뜻), 'why') : '') + 병.map(p => 접기(p.머리, '<ul class="ah-ladder">' + p.목록.map(x => '<li><span>' + x + '</span></li>').join('') + '</ul>', 'when')).join('');
    } else if (급 !== '위기' || 뜻.length || 할.length) {
      const 첫 = 뜻[0];
      const 남은첫 = 첫 && 첫문장(첫.글) === 글자(결론).replace(/<[^>]*>/g, '') ? 글자(첫.글).replace(/^[^.!?]*[.!?]\s*/, '') : 첫 ? 첫.글 : '';
      몸 += '<div class="ah-card">' + (결론 ? '<p class="ah-lead">' + 결론 + '</p>' : '') + 받음줄 + (덧.등급 ? '<p class="ah-grade">' + 덧.등급 + '</p>' : '') + 타일 +
        (첫 ? (첫.물음 ? '<p class="ah-ask">' + 안전(글자(첫.물음).replace(/<[^>]*>/g, '')) + '</p>' : '') + (남은첫.trim() ? '<p>' + 남은첫 + '</p>' : '') : '') + 뜻글(뜻.slice(1)) +
        할.map(p => 목록(p, 'check')).join('') + 말.map(p => 목록(p, 'dont')).join('') + 병.map(p => 목록(p, 'ladder')).join('') + (덧.단추 || '') + '</div>';
    }
    몸 += 접.map(p => 접기(p.머리, '<p>' + p.글 + '</p>', p.칸 === '가면' ? 'hosp' : '')).join('');
    return '<article class="ah ah-' + (급함 ? 'B' : 'A') + '" data-ah="' + (급 || '없음') + '">' + 몸 +
      (답.출처 && 답.출처.length ? '<p class="ah-src">' + 답.출처.map(x => '<span>' + 안전(x) + '</span>').join('') + '</p>' : '') +
      '<p class="ah-note">' + (덧.맺음 || '진단이 아니라 지금 말씀하신 것에 맞춘 안내예요. 직접 진료한 의사의 판단이 먼저예요.') + '</p></article>';
  }

  /* 1207j — 말 알아듣기(docs/shared/말알아듣기_1207.md): 개념 사전으로 글의 «뜻»을 뽑고, 토막 «언제 병원» 줄의 조건(개념 묶음)으로 급을 정한다.
     사전 {개념:{갈래, 꼴:[줄기…], 물음}} · 토막.조건 = 병원과 같은 모양 {급:[ [[개념|개념],[개념]] | null ]} (줄 = 묶음들의 AND, 묶음 안 OR).
     띄어쓰기 무시 · 4글자 넘는 꼴은 한 글자 오타 허용 · 바로 뒤 부정(없·않·아니·안 했…)이면 «부정», 앞뒤에 지난 일 말이면 «지난». 서버·AI 호출 없음. */
  const 붙임 = t => 글자(t).replace(/\s+/g, '');
  function 꼴찾기(C, s) {   /* C·s 는 띄어쓰기 뺀 글 · 돌려줌: 끝 자리(C 기준) 목록 */
    const r = []; if (!s) return r; let i = C.indexOf(s); while (i >= 0) { r.push([i, i + s.length]); i = C.indexOf(s, i + 1); }
    if (!r.length && 꼴찾기.조각 && 꼴찾기.조각.length > 1) { const re = new RegExp(꼴찾기.조각.map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('.{0,6}?'), 'g'); let m; while ((m = re.exec(C))) { r.push([m.index, m.index + m[0].length]); if (!m[0].length) re.lastIndex++; } }   /* 꼴 사이에 낀 말(「숟가락을 자꾸 떨어뜨려요」) */
    if (!r.length && s.length > 4) for (let k = 0; k + s.length <= C.length; k++) { let d = 0; for (let j = 0; j < s.length && d < 2; j++) if (C[k + j] !== s[j]) d++; if (d === 1 && C[k] === s[0]) r.push([k, k + s.length]); }
    return r; }
  const 개념부정뒤 = /^(은|는|이|가|도|을|를)?([가-힣]{0,2}?(지|진|지는|지도|하지))?(전혀|별로|하나도|아예)?(없|않|아니|아닌|안했|안해|안하|안나|안보|안아프|안아파|안차|안부|음성)/;
  const 개념지난앞 = /(전에|예전에|지난번|작년|어릴때|옛날에|한때)$/, 개념지난뒤 = /^.{0,6}(었었|았었|했었|나았|괜찮아졌|좋아졌|지금은괜찮|이제는괜찮)/;
  function 개념뽑기(t, 사전) {
    const 표 = (사전 && (사전.개념 || 사전)) || {}; const C = 붙임(t); const 있음 = {}, 부정 = [], 지난 = [];
    Object.keys(표).forEach(k => { const 원꼴 = {}; (표[k].꼴 || []).forEach(x => { 원꼴[붙임(x)] = 글자(x).trim().split(/\s+/); }); const 꼴 = Object.keys(원꼴).filter(Boolean).sort((a, b) => b.length - a.length);
      let 맞 = null, 부 = false, 지 = false;
      for (const s of 꼴) { 꼴찾기.조각 = 원꼴[s]; const 자리 = 꼴찾기(C, s); if (!자리.length) continue; for (const [a, b] of 자리) { const 뒤 = C.slice(b, b + 10), 앞 = C.slice(Math.max(0, a - 8), a);
          const 끊 = 뒤.search(/요|다|죠/); const 뒤한문장 = 끊 >= 0 ? 뒤.slice(0, 끊 + 1) : 뒤;
          const 부정임 = !/(못|안|없|않)/.test(s) && 개념부정뒤.test(뒤한문장); const 지난임 = 개념지난앞.test(앞) || 개념지난뒤.test(뒤);
          if (!맞 || (부 && !부정임)) { 맞 = s; 부 = 부정임; 지 = 지난임; } if (!부정임 && !지난임) break; } if (맞 && !부) break; }
      if (!맞) return; if (부) 부정.push(k); else if (지) 지난.push(k); else 있음[k] = 맞; });
    return { 있음, 부정, 지난, 숫자: 숫자읽기(t) }; }
  const 급차례 = ['119', '지금', '오늘', '며칠안'];
  function 조건판정(토막들, 뽑힘, 사전) {
    const 있 = k => !!(뽑힘 && 뽑힘.있음 && 뽑힘.있음[k]); const 표 = (사전 && (사전.개념 || 사전)) || {};
    let 찬 = null, 모자람 = null;
    (토막들 || []).forEach(t => { const 조 = t.조건 || {}; 급차례.forEach(g => (조[g] || []).forEach((묶, i) => { if (!Array.isArray(묶) || !묶.length) return;
      const 빈 = 묶.filter(m => !(Array.isArray(m) ? m : [m]).some(있)); const 줄 = ((t.병원 || {})[g] || [])[i] || '';
      if (!빈.length) { if (!찬 || 급차례.indexOf(g) < 급차례.indexOf(찬.급)) 찬 = { 급: g, 줄, 토막: t.id, 조건: 묶 }; }
      else if (빈.length === 1 && 묶.length > 1 && (!모자람 || 급차례.indexOf(g) < 급차례.indexOf(모자람.급))) { const ms = Array.isArray(빈[0]) ? 빈[0] : [빈[0]];
        모자람 = { 급: g, 줄, 토막: t.id, 개념들: ms, 물음: (ms.map(m => 표[m] && 표[m].물음).find(Boolean)) || null }; } })); });
    if (찬 && 모자람 && 급차례.indexOf(모자람.급) >= 급차례.indexOf(찬.급)) 모자람 = null;   /* 이미 같거나 높은 급이 찼으면 되묻지 않는다 */
    return { 급: 찬 ? 찬.급 : null, 줄: 찬 ? 찬.줄 : null, 토막: 찬 ? 찬.토막 : null, 되묻기: 모자람 }; }

  /* 1207j — 달라진것(답, 이전답): 두 번째 답에서 이미 보인 문단·줄을 빼고 «달라진 것»만 남긴다(같은 답 되풀이 금지). 위기·급 칸은 늘 남긴다. */
  function 달라진것(답, 전) {
    if (!답 || !전 || !전.문단) return 답; const 봄 = new Set(); 전.문단.forEach(p => { if (p.글) 봄.add(글자(p.글)); (p.목록 || []).forEach(x => 봄.add(글자(x))); });
    const 문단 = 답.문단.map(p => p.칸 === '위기' || p.칸 === '급' || p.칸 === '위험' ? p : p.목록 ? Object.assign({}, p, { 목록: p.목록.filter(x => !봄.has(글자(x))) }) : p).filter(p => !(p.목록 && !p.목록.length) && !(p.글 && !p.목록 && 봄.has(글자(p.글)) && !['위기', '급', '위험'].includes(p.칸)));
    return Object.assign({}, 답, { 문단, 달라짐만: true }); }

  /* 1207k — 줄판정(글, 토막들, 급들): 조건 칸이 없는 토막도 «병원» 줄을 판정 근거로(곁에·백세 토막줄급을 공용으로 옮김).
     줄을 «·,» 로 조각 → 조각마다 낱말 줄기(조사 뗀 앞 두 글자) · 조각의 줄기가 다 글에 있으면 그 조각이 맞음 → 맞은 조각 둘 이상(조각 하나뿐인 줄은 줄기 둘 이상)이면 그 급.
     그 토막 낱말이 글에 하나도 없으면 건너뜀 · 위기번호 줄(109·1577·112)·위기 토막은 뺌 · 부정지움 뒤 글로 본다. 돌려줌 null | {급, 줄, 토막} */
  const 줄쉼 = /^(때|함께|함께일|있을|있거나|있으면|일|할|날|수|것|같을|갑자기|심한|심하게|겪는|처음|새|전|후|뒤|다른|평소|보다|경우|이상|가운데|하나라도|이|가|또는|그리고|있고|없이|지금|바로|곧|아이|아기|아이가|아기가)$/;
  const 줄기 = w => { w = w.replace(/(에서|으로|이나|이고|이면|에게|부터|까지|함이|함을|함|이|가|을|를|은|는|에|과|와|도|로|의|만|일)$/, ''); return w.length >= 2 ? w.slice(0, 2) : w; };
  const 줄기있나 = (z, q) => z.length === 1 ? new RegExp('(^|[\\s·,])' + z + '(이|가|을|를|은|는|도|에|과|와|\\s|$)').test(q) : new RegExp('(^|[\\s·,])' + z.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).test(q);
  function 줄판정(글, 토막들, 급들) {
    try { const q = ' ' + 부정지움(글자(글)) + ' '; let 결 = null; const 차례 = 급들 || ['119', '지금', '오늘'];
      (토막들 || []).forEach(tm => { if (/^정신\.위기\./.test(tm.id) || (결 && 결.급 === '119')) return;
        if (!(tm.낱말 || []).some(w => q.indexOf(w) >= 0)) return;
        차례.forEach(g => ((tm.병원 || {})[g] || []).forEach(줄 => { if ((결 && 급차례.indexOf(결.급) <= 급차례.indexOf(g)) || /109|1577|112/.test(줄)) return;
          const 조각 = 글자(줄).replace(/\([^)]*\)/g, ' ').replace(/—.*$/, '').split(/[·,]/).map(c => c.split(/\s+/).filter(Boolean).map(줄기).filter(z => z && !줄쉼.test(z))).filter(c => c.length);
          const 맞 = 조각.filter(c => c.every(z => 줄기있나(z, q)));
          if ((조각.length >= 2 && 맞.length >= 2) || (조각.length === 1 && 맞.length === 1 && 조각[0].length >= 2)) 결 = { 급: g, 줄, 토막: tm.id }; })); });
      return 결; } catch (e) { return null; } }

  function 엔진(설정) {
    const 첫 = f => { if (!f.처음글) f.처음글 = f.글; return f; };
    return {
      판,
      읽기: (t, f) => { f = Object.assign({}, f || {}); f.글 = (글자(f.글) + ' ' + 글자(t)).trim(); 첫(f); return 설정.읽기 ? 설정.읽기(t, f) : f; },
      모자람: f => { const q = 설정.되묻기 ? 설정.되묻기(f) : null; if (q || !설정.개념사전 || f._개념물음) return q;
        try { const 고 = 고르기(설정, f); const 조 = 조건판정(설정.조건토막 ? 설정.조건토막(f) : 고, 개념뽑기(f.글 || f.처음글 || '', 설정.개념사전), 설정.개념사전);
          if (조.되묻기 && 조.되묻기.물음) { f._개념물음 = true; return { k: '개념:' + 조.되묻기.개념들.join('|'), q: 조.되묻기.물음, 칩: [['네, 있어요', { _개념예: 조.되묻기.개념들[0] }], ['아니요', {}]] }; } } catch (e) {}
        return null; },   /* 1207j — 조건 하나가 모자라 급이 갈리면 그 하나만 되묻는다(놓침 0 먼저) */
      답읽기: (k, t, f) => { f = Object.assign({}, f || {}); 첫(f);
        if (String(k).indexOf('개념:') === 0) { const 표 = (설정.개념사전 && (설정.개념사전.개념 || 설정.개념사전)) || {}, c = String(k).slice(3).split('|')[0];
          const 예 = /^(네|예|응|있|맞|그래|그런|조금|약간)/.test(글자(t).trim()) && !/(없|아니|않)/.test(글자(t));
          if (예 && 표[c] && (표[c].꼴 || [])[0]) f.글 = (글자(f.글) + ' ' + 표[c].꼴[0]).trim(); return f; }   /* 1207j — 개념 되묻기의 답은 그 개념의 대표 꼴로 글에 보탠다 */
        f.글 = (글자(f.글) + ' ' + 글자(t)).trim(); return 설정.답읽기 ? 설정.답읽기(k, t, f) : f; },
      고르기: f => 고르기(설정, f),
      답: f => { try { return 조립(설정, f); } catch (e) { const 글 = String((e && e.message) || e); try { console.error('[상담부품 ' + 판 + '] 조립 오류 — 옛 답으로 돌아갑니다: ' + 글); } catch (x) {} return { 오류: 글, 판, 문단: [], 고른: [], 출처: [], 사실: f }; } },   /* 1201i — 조용히 삼켜지지 않게: 답.오류 가 있으면 앱은 옛 답으로 가되 오류는 남긴다 */
      그림, 한벌
    };
  }

  /* 1207e — 다른말위험(글): 한국어가 아닌 줄글의 응급 낱말(영어 20 · 서·일·중·베·타·태는 119 낱말). 돌려줌 [[급, 이름]] — 앱 위험층이 한국어 표와 함께 본다.
     급은 한국어 짝과 같게(공용 잣대 `_도구/시험_위험말_공용.json` 영어 줄). 영어는 바로 앞 부정(no·not·never·didn't·without)이면 뺀다. */
  const 다른말표 = [
    ['119', '숨을 못 쉼', /can'?t breathe|cannot breathe|unable to breathe|not breathing|stopped breathing|isn'?t breathing|no puede respirar|no respira|息ができない|息をしていない|呼吸していない|不能呼吸|没有呼吸|没呼吸|喘不过气|không thở được|ngừng thở|hindi makahinga|hindi humihinga|หายใจไม่ออก|ไม่หายใจ/i, 1],
    ['119', '의식이 없음·반응이 없음', /unconscious|not responding|unresponsive|won'?t wake|can'?t wake|passed out and (?:won'?t|didn'?t)|inconsciente|no responde|意識がない|反応がない|昏迷|没有反应|叫不醒|bất tỉnh|không phản ứng|walang malay|hindi magising|หมดสติ|ไม่ตอบสนอง|ปลุกไม่ตื่น/i, 1],
    ['119', '입술·얼굴이 파래짐', /(?:lips|face) (?:are |is |turning |turned |going )?blue|turning blue|labios azules|唇が紫|嘴唇发紫|嘴唇发青|môi tím|kulay ube ang labi|ปากเขียว|ปากม่วง/i],
    ['119', '숨이 막힘(질식)', /choking|can'?t swallow (?:or|and) breathe|atragant|喉に詰ま|噎住|卡住喉咙|hóc|nabubulunan|สำลัก/i],
    ['119', '멈추지 않는 경련', /seizure (?:won'?t|will not|doesn'?t|isn'?t) stop|(?:seizure|convulsion|fit)[^.]{0,20}(?:5|five|more than \d+) min|still (?:having a )?seiz/i, 1],
    ['119', '심한 알레르기(목·입술 부음)', /anaphyla|throat (?:is )?(?:closing|swelling|tight)|swollen (?:lips|tongue|throat)|lips? (?:are |is )?swelling|tongue (?:is )?swelling/i],
    ['119', '뇌졸중 신호', /face (?:is )?drooping|slurred speech|one side (?:of (?:the|his|her) (?:body|face) )?(?:is )?(?:weak|numb)|stroke/i],
    ['119', '많은 출혈', /bleeding (?:heavily|a lot)|lots of blood|soaked (?:with|in) blood/i],
    ['지금', '경련', /seizure|convulsi|fitting|febrile fit|convulsión|けいれん|痙攣|抽搐|惊厥|co giật|kombulsyon|nangingisay|ชัก/i],
    ['지금', '숨쉬기 힘들어함', /difficulty breathing|trouble breathing|struggling to breathe|hard to breathe|working hard to breathe|short of breath|breathing (?:very )?fast|grunting|ribs (?:are )?sucking in|dificultad para respirar|息が苦しい|呼吸困难|呼吸急促|khó thở|nahihirapang huminga|หายใจลำบาก|หอบ/i],
    ['지금', '가슴 통증', /chest pain|pain in (?:my|his|her) chest|dolor de pecho|胸が痛い|胸痛|đau ngực|sakit sa dibdib|เจ็บหน้าอก/i],
    ['지금', '멈추지 않는 피', /bleeding (?:won'?t|will not|doesn'?t|does not|hasn'?t) stop|can'?t stop the bleeding|no para de sangrar|血が止まらない|血止不住|chảy máu không ngừng|hindi tumitigil ang dugo|เลือดไม่หยุด/i, 1],
    ['지금', '약·세제·건전지를 삼킴', /swallowed (?:a |some |the |my |his |her )?(?:\w+ )?(?:battery|batteries|magnet|pills?|tablets?|medicine|medication|bleach|detergent|laundry pod)|ate (?:some )?(?:pills|medicine|bleach|detergent)/i, 1],
    ['지금', '목이 뻣뻣함', /stiff neck|neck (?:is )?stiff/i],
    ['지금', '눌러도 안 없어지는 발진', /rash (?:that )?(?:doesn'?t|does not|won'?t) fade|non-?blanching/i, 1],
    ['지금', '아주 처지고 졸려 함', /very (?:drowsy|sleepy|floppy|lethargic)|floppy|limp and|hard to wake/i],
    ['지금', '8시간 넘게 소변 없음', /no (?:wet )?(?:diapers?|nappies|pee|urine)[^.]{0,20}(?:8|9|1\d|twelve|eight) hours|hasn'?t peed[^.]{0,20}(?:8|9|1\d) hours/i, 1],
    ['지금', '피를 토함', /vomiting blood|throwing up blood|blood in (?:the |his |her )?vomit/i],
    ['지금', '머리를 다친 뒤 토함', /(?:hit|bumped|banged) (?:his|her|their|the)? ?head[^.]{0,40}(?:vomit|throw(?:ing)? up|threw up)/i],
    ['지금', '넓은 화상', /(?:large|big|bad|severe) burn|burn (?:on|to) (?:the |his |her )?face/i],
    ['지금', '생후 3개월 미만의 열', /(?:\b(?:[1-9]|1[0-2])\s*-?\s*(?:weeks?|wks?)|\b(?:[1-9]|[1-5]\d)\s*-?\s*days?|\b[12]\s*-?\s*months?|newborn)\s*-?\s*old[^.]{0,40}(?:3[89](?:[.,]\d)?|fever|temperature)|(?:\d+\s*tuần tuổi|sơ sinh)[^.]{0,30}(?:sốt|3[89])/i]];   /* 영어·베트남어 「6주 된 아기 38.3」 */
  function 다른말위험(t) {
    const g = ' ' + 글자(t) + ' '; const r = [];
    다른말표.forEach(([급, 이름, re, 부정품음]) => { const m = g.match(re); if (!m) return;
      if (!부정품음 && /[a-z]/i.test(m[0])) { const 앞 = g.slice(Math.max(0, m.index - 30), m.index); if (/\b(?:no|not|never|without|didn'?t|doesn'?t|isn'?t|wasn'?t|hasn'?t|haven'?t|any)\s+(?:\w+\s+){0,2}$/i.test(앞)) return; }
      if (!r.some(x => x[1] === 이름)) r.push([급, 이름]); });
    if (r.some(x => x[1] === '멈추지 않는 경련')) return r.filter(x => x[1] !== '경련');
    return r; }

  /* 1201h — 숫자읽기: 줄글의 활력 징후를 앱마다 따로 읽지 않게. 의학 판정은 하지 않는다(값만 읽음).
     체온 「37도 1」「37도1부」「37.1도」「37점1」「열이 38」 → 37.1 · 맥박 「104회」「맥이 104」 · 산소 「산소 94」「포화도 94%」 · 혈압 「100/60」 · 호흡 「숨을 1분에 40번」 */
  function 숫자읽기(t) {
    const g = ' ' + 글자(t) + ' ', r = {}; let m;
    m = g.match(/(?:^|[^\d.])(3[4-9]|4[0-2])\s*(?:[.점]\s*(\d)\s*(?:도|℃|°)?|도\s*(\d)\s*부?(?!\s*(?:번|회|시|살|개|kg|분|일|주|mL|ml))|\s*(?:도|℃|°C?))/);
    if (m) r.체온 = +(m[1] + '.' + (m[2] || m[3] || '0'));
    else if ((m = g.match(/(?:열|체온)[^\d]{0,6}(3[4-9]|4[0-2])(?![\d개살kg])/))) r.체온 = +m[1];
    if ((m = g.match(/(?:산소(?:포화도)?|포화도|SpO2|사포)[^\d]{0,6}(\d{2,3})\s*%?/i)) && +m[1] >= 50 && +m[1] <= 100) r.산소 = +m[1];
    if ((m = g.match(/(?:^|[^\d])(\d{2,3})\s*\/\s*(\d{2,3})(?![\d.])/)) && +m[1] >= 50 && +m[1] <= 260 && +m[2] >= 20 && +m[2] <= 160 && +m[1] > +m[2]) r.혈압 = { 수축: +m[1], 이완: +m[2] };
    else if ((m = g.match(/혈압[^\d]{0,4}(\d{2,3})\s*(?:에|\/|이고)\s*(\d{2,3})/)) && +m[1] > +m[2]) r.혈압 = { 수축: +m[1], 이완: +m[2] };
    if ((m = g.match(/(?:호흡(?:수)?|숨(?:을|은)?(?:\s*쉬는)?(?:\s*(?:횟수|수))?)[^\d]{0,10}?(?:1분에\s*)?(\d{1,3})\s*(?:회|번)/)) && +m[1] >= 5 && +m[1] <= 120) r.호흡 = +m[1];
    if ((m = g.match(/(?:맥박|맥이|맥은|심박(?:수)?|심장(?:이| 박동)?)[^\d]{0,6}(\d{2,3})/)) && +m[1] >= 30 && +m[1] <= 260) r.맥박 = +m[1];
    else { const 회 = [...g.matchAll(/(?:^|[^\d])(\d{2,3})\s*회/g)].filter(x => +x[1] >= 40 && +x[1] <= 260 && !/(?:호흡|숨)[^\d]{0,12}$/.test(g.slice(Math.max(0, x.index - 14), x.index + 1)));
      if (회.length) r.맥박 = +회[0][1]; }
    return r;
  }

  /* 부정지움(1201l 구조 — Main·CS 실측 뒤 다시 지음) — 「경련은 안 했어요」「숨은 안 차요」「입술 파랗지 않아요」처럼
     «없으면 안심인 증상» 뒤 8글자 안에 부정이 오면 그 낱말을 ∅ 로 지운다. 위험층·급판정이 읽기 전에 한 번 거른다.
     ① 지울 수 있는 낱말은 «없으면 안심» 허용 목록만(앱이 넘겨도 아래 금지 낱말은 빠진다).
     ② «위험한 부정»(의식이 없어요·숨을 안 쉬어요·피가 멎지 않아요·경련이 멈추지 않아요·소변이 안 나와요·태동이 없어요·물을 못 마셔요·눈을 못 떠요·
        열이 안 떨어져요·참을 수 없어요…)은 낱말·동사 짝으로 못박아 어떤 목록이 와도 지우지 않는다.
     ③ 사이에 「고 ·는데·지만·했고·(+)·양성·수 ·수가 」가 끼면 다른 말이라 건너뛴다. 꾸밈말(전혀·별로·하나도…)은 셈에 넣지 않는다.
     시험 `_도구/시험_부정지움.mjs` 가 문지기 — 위험한 부정을 하나라도 지우면 판을 올리지 않는다. */
  const 부정기본 = ['열', '기침', '콧물', '구토', '토', '설사', '발진', '두드러기', '피', '출혈', '혈변', '숨이 차', '숨차', '숨', '가슴 통증', '가슴이 아', '가슴', '두통', '머리가 아', '머리', '배가 아', '배', '배 통증', '복통', '오한', '부기', '부어', '부었', '붓', '경련', '처지', '처져', '처짐', '파랗', '파래', '창백', '쌕쌕', '헐떡', '아프', '아파', '저림', '저려', '가려'];
  const 부정금지낱말 = /^(의식|반응|정신|맥|태동|아기|소변|오줌|물|젖|밥|분유|수유|눈|팔|다리|대답|깨|움직|기운|힘|호흡|자발|동공|혈압|포화|산소|말|통증)/;   /* 「있을 때는 적지 않고 없을 때만 적는」 낱말(CS) */
  const 위험부정 = /(멎|멈추지|멈춰지지|안 ?멈|그치지|안 ?그쳐|안 ?그치|계속|안 ?쉬|못 ?쉬|쉬지 않|쉬지 못|안 ?깨|깨지 않|못 ?차리|안 ?돌아|돌아오지|안 ?잡|잡히지|촉지|안 ?움직|움직이지|못 ?마시|안 ?마셔|마시지 않|마시지 못|못 ?먹|안 ?먹|먹지 않|먹지 못|못 ?떠|안 ?떠|뜨지 않|뜨지 못|힘이 없|힘이 안|못 ?봐|안 ?나와|나오지 않|수 ?(가|는|도)? ?없|떨어지지|안 ?떨어|안 ?내려|내리지 않|내려가지|가라앉지|안 ?가라앉|가시지|낫지 않|안 ?나아|좋아지지|줄지 않|안 ?줄|없어지지|안 ?없어|사라지지|안 ?사라|빠지지 않|안 ?빠져|안 ?느껴|느껴지지|대답이 없|대답을 안|대답 ?없|의식|반응 ?없|반응이 없|오르지 않|안 ?올라|늘지 않|만져지지|잇지 못|못 ?하|하지 못|돌아오지)/;
  /* 1201n — 한 글자 낱말의 경계(산부인과 실측: 「피곤하지 않아요」의 «피»를 지움). 뒤에 이 글자가 오면 다른 낱말이라 건너뜀 */
  const 낱말경계 = { '피': '(?!곤|부|로|어|자|리|크|겨|드|씨|임|난|아노|하|해|했)', '토': '(?!요일|마토|끼|론|스트|마|닥|대|지)', '열': '(?!심|정|쇠|매|등|람|차|어|기|쇠|흘)', '배': '(?!고|불|달|우|송|구|추|터|려|경|꼽|탈|란|낭|웅)', '숨': '(?!기|겨|어)' };
  function 부정지움(t, 낱말) {
    let g = 글자(t);
    const 끝 = '(없|않|아니|안 ?했|안 ?해|안 ?하|안 ?차|안 ?섞|안 ?났|안 ?나요|안 ?보여|안 ?보였|안 ?부었|안 ?부어|안 ?아프|안 ?아파|안 ?아팠|\\(\\s*[-−]\\s*\\)|neg(?:ative)?\\b|음성)';   /* 의료인 기록체 「(-)·neg·음성」도 부정 */
    const 꾸밈 = '(?:(?:전혀|별로|하나도|딱히|그다지|조금도|아예|통)\\s*)?';
    const 사이 = '((?:(?!고 |는데|지만|했고|하고|인데|\\(\\s*\\+|양성|pos|수 |수가 |수는 |수도 |요 |다 |죠 |니다|어요|아요)[^.,!?\\n]){0,8}?)';   /* 1207i — 마침표 없이 이어 쓴 줄글에서 「…나요 숨은 안 차요」의 부정이 앞 문장 낱말(열)을 지우던 것(산부인과 실측) — 문장 끝 «요 ·다 »를 넘지 않는다 */
    (낱말 || 부정기본).filter(w => w && !부정금지낱말.test(w)).slice().sort((a, b) => b.length - a.length).forEach(w => {
      const re = new RegExp(w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + (낱말경계[w] || '') + 사이 + 꾸밈 + 끝, 'gi');
      g = g.replace(re, (m, _사이, _끝, 자리, 온) => { const 뒤 = (온.slice(자리 + m.length).match(/^[가-힣]{0,4}/) || [''])[0];   /* 부정 낱말이 이어지는 데까지만(「없」→「없어지지」) — 띄어 쓴 다음 말은 다른 말 */
        return 위험부정.test(m + 뒤) ? m : '∅' + m.slice(w.length); }); });
    return g;
  }
  root.상담부품 = { 판, 엔진, 고르기, 조립, 그림, 한벌, 급이름, 다른말위험, 개념뽑기, 조건판정, 달라진것, 줄판정, 문장들, 닮음, 숫자읽기, 부정지움, 위기판정 };
})(typeof window !== 'undefined' ? window : globalThis);
