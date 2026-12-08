/* 약지도 말 알아듣기(12-07) — 지식베이스 개념 사전(토막 묶음 «개념사전») + 토막 «병원조건»·«언제 병원» 줄로 급을 정한다.
   본보기: 백세(yozm-health med/어른_앱/틀.html 1069~1153 · 기준 구현 med/medical_kb/개념_공통.py)를 그대로 옮기고 이름만 바꿈.
   바꾼 곳: 백세토막 → 약지도 토막 묶음 · 읽기('adult.me') → 약지도 내 정보 · 쓰는 토막 갈래(아이·임신 토막은 그 말이 있을 때만). 서버·AI 호출 없음 */
(function () {
  if (window.약지도말판정) return;
  var 백세토막 = null;
  window.약지도말준비 = function (j) { 백세토막 = j; 개념표 = null; };
  function 약지도나() { var M = window.ME || {}, it = ''; try { it = (window.takingItems ? takingItems() : []).map(function (x) { return x.id + ' ' + x.name; }).join(' '); } catch (e) {}
    return { 당뇨: !!M.diabetes || /cls:dm|당뇨/.test(it), 콩팥: !!M.kidney, 피: !!M.anticoag || /cls:blood|와파린|항응고/.test(it), 폐: false }; }
  function 약지도토막쓸까(t, q) { var id = t.id || '';
    if (/^내과\.약\./.test(id) && (t.낱말 || []).length) return (t.낱말 || []).some(function (w) { w = String(w); return w.length >= 2 && q.indexOf(w) >= 0; });   /* 12-08 — 약 토막의 병원 줄은 그 약 말이 나올 때만(「설사·변비 번갈아」에 콜히친 줄이 붙던 것) */
    if (/^(어른|내과|정신|제도|암)\./.test(id)) return true;
    if (/^소아\./.test(id)) return /(아이|애기|아기|애가|우리\s*애|[0-9]+\s*(살|개월)|신생아|초등|어린이)/.test(q);
    if (/^산과\./.test(id)) return /(임신|임산부|[0-9]+\s*주(째|차)?|산모|출산)/.test(q);
    return false; }
  function 부정말빼기(s) {   /* 「가슴은 안 아파요」「말은 어눌하지 않아요」 — «무엇은/는 + 아니다» 꼴만 지운다(상담 답에도 쓴다) */
    var r = String(s).replace(/[가-힣 ]{0,14}거나\s?하지는?\s?않[가-힣]*/g, ' ')
      .replace(/[가-힣]+(은|는|도|이|가|이나)\s*((전혀|하나도|별로|그다지|조금도)\s*)?(?!멈|멎|그치|그쳐|그칠|가라앉|낫|나아|좋아|돌아|깨|떨어|줄어|빠지)[가-힣]{1,7}(지|진|지는)\s?(않|안\s?[가-힣])[가-힣]*/g, ' ')   /* 「경련이 멈추지 않아요」「피가 그치지 않아요」는 부정이 아니라 계속 — 지우지 않는다 */   /* 12-01 「말은 어눌하지 않아요」 꼴 */
      .replace(/[가-힣]+(은|는|이나)\s*((전혀|하나도|별로|그다지|조금도)\s*)?(안\s?[가-힣]+|않[가-힣]*|없[가-힣]*|괜찮[가-힣]*|맑[가-힣]*|또렷[가-힣]*|똑똑[가-힣]*|그대로[가-힣]*|정상[가-힣]*|평소[가-힣]{0,4}(\s?[가-힣]+)?|비슷[가-힣]*)/g, ' ');
    return window.상담부품 && window.상담부품.부정지움 ? window.상담부품.부정지움(r) : r;   /* 12-01 공용 부정지움(허용 목록)도 한 번 더 — 「입술 파랗지 않아요」 */
  }
  /* 12-07 말 알아듣기(docs/shared/말알아듣기_1207.md) — 토막 «언제 병원» 줄을 판정 근거로. 정규식 표와 «둘 중 높은 급».
     줄을 「·,」와 「거나·또는」으로 조각 내고, 조각의 낱말 줄기(조사·어미 뗀 앞 두 글자)가 다 물음에 있으면 그 조각이 맞음.
     조각 둘 이상인 줄은 둘 이상 맞아야, 조각 하나인 줄은 줄기 둘 이상이 다 맞아야 그 급. 같은 뜻 줄기(뜻줄기)는 지식베이스 개념 사전이 오기 전 씨앗 */
  var 줄쉼 = /^(때|때는|함께|있을|있거|있으|일|할|날|수|것|같을|같은|심한|심하|겪는|처음|새로|전|후|뒤|다른|평소|보다|경우|이상|가운데|하나|이|가|또는|그리|있고|없이|지금|바로|오늘|며칠|진료|응급|119|분이|사람|먹는|드시|하는|되는|되거|하거|있는|생길|생긴|생기|생겼|넘게|넘어서|위로|아래|된|된다|함|합니|입니|정도|조금|많이|자꾸|계속|모두|어느|어떤|모양|쪽이|같이|이어|이어질|들|두|번|세|분|시간|기다|않|않고|않을|않는)$/;
  var 뜻줄기 = { 통증: ['아프', '아파', '아픔', '아퍼', '쑤시', '쑤셔', '결리', '결려', '찌르', '욱신'], 아프: ['통증', '아파', '아픔', '쑤시', '쑤셔'], 숨참: ['숨이', '숨차', '숨쉬', '숨을', '가쁘', '가빠', '헐떡'], 숨이: ['숨참', '숨차', '숨을', '숨쉬', '가쁘', '가빠', '헐떡'],
    어지: ['핑돌', '빙빙', '빙글', '어질'], 메스: ['속이', '울렁', '구역', '토할', '메슥'], 붓: ['부어', '부었', '부은', '퉁퉁', '부풀'], 부어: ['붓', '부었', '부은', '퉁퉁'], 힘이: ['힘없', '마비', '힘을'], 마비: ['힘이', '힘없', '못움'],
    의식: ['정신', '깨워', '반응', '대답'], 정신: ['의식', '깨워', '반응', '헛소'], 토하: ['토했', '토해', '구토', '게워', '토를'], 구토: ['토하', '토했', '토해', '게워', '토를'], 토할: ['메스', '구역', '울렁'],
    어눌: ['꼬이', '꼬여', '발음', '말이'], 열이: ['열나', '체온', '열도', '오한'], 피를: ['피가', '피도', '피섞', '출혈'], 출혈: ['피가', '피를', '피섞'], 검은: ['까만', '까맣', '시커', '짜장', '검게', '검어'], 검게: ['검은', '까만', '까맣', '시커'],
    갑자: ['갑작', '확', '벼락', '별안'], 몹시: ['너무', '심하', '아주', '많이', '엄청'], 심한: ['너무', '심하', '아주', '엄청', '제일'], 쓰러: ['넘어', '주저', '기절', '정신'], 소변: ['오줌', '쉬가'], 대변: ['변이', '변에', '똥'], 경련: ['발작', '떨며', '경기'], 두통: ['머리'], 머리: ['두통'], 가슴: ['명치', '흉통'], 다리: ['종아', '허벅'], 저리: ['저려', '저림', '찌릿', '저린'] };
  function 줄기(w) { w = String(w).replace(/[()「」‘’"'.]/g, '').replace(/(에서|으로|이나|이고|이면|에게|부터|까지|함이|함을|함|이|가|을|를|은|는|에|과|와|도|로|의|만|일|이며|하고|하며|하면|할|한|해|져|진|지|고)$/, ''); return w.length >= 2 ? w.slice(0, 2) : /^(숨|열|피|턱|팔|목|눈|귀|배|등|발|코|입|혀|변|땀|잠|약)$/.test(w) ? w : ''; }   /* 한 글자 몸말은 둔다(숨이 → 숨) */
  function 줄기있나(z, q) { if (z.length === 1) return new RegExp('(^|[^가-힣])' + z + '(이|가|을|를|은|는|도|에|과|와|으로|로|이랑|\\s|$)').test(q) && !new RegExp('(발|손|팔)' + z).test(q) || (뜻줄기[z] || []).some(function (y) { return q.indexOf(y) >= 0; }); if (q.indexOf(z) >= 0) return true; return (뜻줄기[z] || []).some(function (y) { return q.replace(/\s+/g, '').indexOf(y) >= 0 || q.indexOf(y) >= 0; }); }
  /* 12-07 말 알아듣기 — 지식베이스 개념 사전(토막.json «개념사전» 1207c)을 기준 구현 med/medical_kb/개념_공통.py 그대로 옮겨 읽는다.
     홀로급(개념 하나만으로 급) · 공용식(급+조건) · 토막 «병원조건»(병원 줄과 같은 차례) 가운데 가장 높은 급. 서버·AI 호출 없음 */
  var 개념표 = null, 개념조사 = '이가은는을를도만에의로와과랑서께좀막참다더요', 개념부사 = '너무|자꾸|계속|갑자기|진짜|정말|완전|조금|약간|많이|엄청|되게|아주|그냥|또|다시|점점|자주|가끔|방금|아까|지금|오늘|어제';
  var 개념틈 = '(?:으로|에서|한테|에게|까지|부터|이랑|[' + 개념조사 + ']){0,2}(?:' + 개념부사 + ')?';
  var 개념부정뒤 = /^(?:은|는|도|이|가|을|를|이나|같은건|같은것은)?(?:전혀|하나도|별로|거의|아직)?(?:없|안했|안해|안하|안나|안났|안보|음성|아니|아닌)|^(?:지|진|지는|지도|지를|치)(?:전혀)?않|^(?:하지|하진|하지는)않|^(?:은|는)?(?:건|것은|거는|게|것이)아니|^(?:은|는)?(?:건|게)아닌|^(?:은|는)?생각(?:은|이|도)?(?:전혀|하나도)?없|^(?:지|진)는?못/;
  var 개념부정앞영 = /(?:no|not|didnt|doesnt|dont|isnt|wasnt|without|never|hasnt|havent)(?:have|having|had|any|a|an|the|been|being|experienced){0,3}$/;
  function 개념다듬(t) { return String(t).toLowerCase().replace(/\(-\)/g, '없음').replace(/[’']/g, '').replace(/[^0-9a-z가-힣]/g, ''); }
  function 개념펼(씨) { var 칸 = String(씨).split(/\s+/).filter(Boolean).map(function (c) { return c.split('|').map(function (x) { return x.replace(/_/g, ' '); }); }), r = ['']; 칸.forEach(function (c) { var n = []; r.forEach(function (a) { c.forEach(function (b) { n.push(a ? a + ' ' + b : b); }); }); r = n; }); return r; }
  var 개념틈식 = new RegExp('^' + 개념틈 + '$');
  function 개념식(꼴) { var p = 꼴.split(/\s+/).map(function (w) { return 개념다듬(w); }).filter(Boolean); return p.length ? p : null; }
  var 한글자앞 = { '목': '발손', '배': '허등', '눈': '', '혀': '' };
  function 개념찾기(p, t) {   /* 낱말 p[0..] 가 차례로, 사이엔 조사 둘·부사 하나까지만 → 맞은 [시작, 끝] 목록 */
    var r = [], i = t.indexOf(p[0]);
    while (i >= 0) { var 끝 = i + p[0].length, ok = true;
      for (var k = 1; k < p.length && ok; k++) { var j = t.indexOf(p[k], 끝), 된 = false;
        while (j >= 0 && j - 끝 <= 6) { if (개념틈식.test(t.slice(끝, j))) { 끝 = j + p[k].length; 된 = true; break; } j = t.indexOf(p[k], j + 1); }
        if (!된) ok = false; }
      if (ok && p[0].length === 1 && i > 0 && (한글자앞[p[0]] || '').indexOf(t[i - 1]) >= 0) ok = false;   /* 12-07 약지도 — 「발목」「손목」의 목을 목으로 읽지 않게(지식베이스 _요청.md 씨앗) */
      if (ok) r.push([i, 끝]); i = t.indexOf(p[0], i + 1); }
    return r; }
  function 개념준비() { if (개념표 !== null) return 개념표; 개념표 = false; try { var d = 백세토막 && 백세토막.개념사전; if (!d || !d.개념) return 개념표; var 표 = {};
      d.개념.forEach(function (c) { var 꼴 = []; (c.씨 || []).forEach(function (x) { 꼴 = 꼴.concat(개념펼(x)); }); var 본 = {}; 꼴 = 꼴.filter(function (f) { if (본[f]) return false; 본[f] = 1; return true; });
        var 제 = []; (c.제외 || []).forEach(function (x) { 제 = 제.concat(개념펼(x)); });
        표[c.id] = { c: c, 식: 꼴.map(function (f) { return [f, 개념식(f)]; }).filter(function (x) { return x[1]; }), 제외: 제.map(개념식).filter(Boolean) }; });
      개념표 = { 표: 표, 공용식: d.공용식 || [] }; } catch (e) { 개념표 = false; } return 개념표; }
  function 개념뽑(글) { var P = 개념준비(); if (!P) return {}; var t = 개념다듬(글), got = {};
    Object.keys(P.표).forEach(function (id) { var c = P.표[id]; if (c.제외.some(function (p) { return 개념찾기(p, t).length; })) return;
      for (var i = 0; i < c.식.length; i++) { var f = c.식[i][0], 자리 = 개념찾기(c.식[i][1], t), hit = false;
        for (var z = 0; z < 자리.length; z++) { if (c.c.부정무시) { hit = true; break; } var 뒤 = t.slice(자리[z][1], 자리[z][1] + 12), 앞 = t.slice(Math.max(0, 자리[z][0] - 24), 자리[z][0]);
          if (개념부정뒤.test(뒤) || (/^[a-z]/.test(f) && 개념부정앞영.test(앞))) continue; hit = true; break; }
        if (hit) { got[id] = f; break; } } });
    Object.keys(got).forEach(function (id) { if ((P.표[id].c.무름 || []).some(function (x) { return got[x]; })) delete got[id]; });
    return got; }
  function 개념숫자(글) { var P = 개념준비(), out = {}; if (!P) return out; var t = String(글).toLowerCase().replace(/[^0-9a-z가-힣.]/g, '');
    Object.keys(P.표).forEach(function (id) { var c = P.표[id], n = c.c.숫자; if (!n) return; var lo = n.범위[0], hi = n.범위[1];
      c.식.forEach(function (x) { if (out[id] != null) return; 개념찾기(x[1], t).forEach(function (자) { if (out[id] != null) return; var 뒤 = t.slice(자[1], 자[1] + (n.뒤 || 12)), 앞 = n.앞 ? t.slice(Math.max(0, 자[0] - n.앞), 자[0]) : '';
        ((뒤.match(/\d{1,3}(?:\.\d)?/g) || []).concat(앞.match(/\d{1,3}(?:\.\d)?/g) || [])).some(function (v) { v = +v; if (v >= lo && v <= hi) { out[id] = v; return true; } }); }); });
      if (out[id] == null && n.홀로) { var m2, re = /(\d{2}(?:\.\d)?)(?:도|℃|°)/g; while ((m2 = re.exec(String(글)))) { var v = +m2[1]; if (v >= lo && v <= hi) { out[id] = v; break; } } } });
    return out; }
  function 개념조건(식, 있, 수) { var 모 = []; (식 || []).forEach(function (묶) { var ok = (Array.isArray(묶) ? 묶 : String(묶).split('|')).some(function (x) { var m = /^(숫자\.[^<>=]+)(<=|>=|<|>)(\d+(?:\.\d+)?)$/.exec(x);
      if (m) { var v = 수[m[1]], k = +m[3]; return v != null && (m[2] === '<=' ? v <= k : m[2] === '>=' ? v >= k : m[2] === '<' ? v < k : v > k); } if (x.charAt(0) === '!') return !있[x.slice(1)]; return !!있[x]; }); if (!ok) 모.push(묶); }); return 모; }
  function 개념판정(글) {   /* → { 급, 줄, 토막, 개념 } · 급 차례 119 > 위기·지금 > 오늘 > 며칠안 */
    try { var P = 개념준비(); if (!P) return null; var 있 = 개념뽑(부정말빼기(String(글))), 수 = 개념숫자(글), 순 = { '119': 4, '위기': 3, '지금': 3, '오늘': 2, '며칠안': 1 }, 결 = null;
      var 올 = function (g, 줄, 토) { if (g && (!결 || 순[g] > 순[결.급])) 결 = { 급: g, 줄: 줄, 토막: 토 }; };
      Object.keys(있).forEach(function (id) { if (P.표[id].c.급 === '119') 올('119', P.표[id].c.뜻 || id, '개념:' + id); });   /* 홀로급은 119 만(지금·오늘 홀로급은 토막 줄과 어긋나 과잉을 낸다 — 공용식·토막 조건으로만) */
      var 폐 = /copd|폐기종|만성\s?폐쇄|만성\s?기관지염/i.test(글) || !!약지도나().폐;
      P.공용식.forEach(function (x) { if (폐 && /산소포화도/.test(JSON.stringify(x.조건))) return; if (!개념조건(x.조건, 있, 수).length) 올(x.급, (x.조건 || []).join(' + '), '공용식'); });
      (백세토막.토막 || []).forEach(function (t) { if (!약지도토막쓸까(t, String(글)) || !t.병원조건 || !조건토막맞나(t, String(글))) return; Object.keys(t.병원조건).forEach(function (g) { (t.병원조건[g] || []).forEach(function (식, i) { if (폐 && /산소포화도/.test(JSON.stringify(식))) return; if (식 && 식.length && !개념조건(식, 있, 수).length) 올(g, ((t.병원 || {})[g] || [])[i] || '', t.id); }); }); });
      if (결) 결.개념 = Object.keys(있); return 결; } catch (e) { return null; } }
  function 토막줄급(q0) {
    try {
      if (!백세토막 || !백세토막.토막) return null; var q = 부정말빼기(String(q0)), 순 = { '119': 4, '지금': 3, '오늘': 2, '며칠안': 1 }, 결 = null;
      백세토막.토막.forEach(function (tm) {
        if (!/^(어른|내과|정신|제도|암)\./.test(tm.id) || /^정신\.위기\./.test(tm.id) || !조건토막맞나(tm, q)) return;
        if ((tm.제외낱말 || []).some(function (w) { return w && q.indexOf(w) >= 0; })) return;
        var 걸 = (tm.낱말 || []).some(function (w) { return q.indexOf(w) >= 0; });
        if (/^내과\.약\./.test(tm.id) && (tm.낱말 || []).length && !걸) return;   /* 12-08 — 약 토막의 병원 줄은 그 약 말이 나올 때만 */
        ['119', '지금', '오늘', '며칠안'].forEach(function (k) {
          ((tm.병원 || {})[k] || []).forEach(function (줄) {
            if (결 && 순[결.급] >= 순[k]) return; if (/109|1577|112|임신|출산|아이|소아|항암|면역항암/.test(줄)) return;
            var 조각 = String(줄).replace(/\([^)]*\)/g, ' ').replace(/—.*$/, '').split(/[·,]|거나|또는|이나\s/).map(function (c) { return c.split(/\s+/).map(줄기).filter(function (z) { return z && !줄쉼.test(z); }); }).filter(function (c) { return c.length; });
            if (!조각.length) return;
            var 맞 = 조각.filter(function (c) { return c.every(function (z) { return 줄기있나(z, q); }); }), 줄기수 = 맞.reduce(function (n, c) { return n + c.length; }, 0);
            var 됨 = (조각.length >= 2 && 맞.length >= 2) || (조각.length === 1 && 맞.length === 1 && 조각[0].length >= 2);
            if (됨 && (걸 || (맞.length === 조각.length && 줄기수 >= 2))) 결 = { 급: k, 줄: 줄, 토막: tm.id };
          });
        });
      });
      return 결;
    } catch (e) { return null; }
  }
  function 조건토막맞나(t, q) {   /* 조건열쇠 달린 토막(항암 중·심부전·당뇨…)은 그 사정이 글이나 «내 정보»에 있을 때만 판정 근거로 */
    var 쇠 = (t.대상 && t.대상.조건열쇠) || []; if (!쇠.length) return !(t.대상 && (t.대상.조건 || []).length && /^암\./.test(t.id)); var 나 = 약지도나();
    var 표 = { 고령: /./, 당뇨: /당뇨|인슐린|혈당|당\s?약/, 콩팥: /콩팥|신장|투석/, 항응고제: /와파린|항응고|피\s?묽게|엘리퀴스|자렐토|릭시아나|프라닥사/, COPD: /copd|폐기종|만성\s?폐쇄/i, 심부전: /심부전/, 돌봄: /돌보|간병|요양|모시|누워\s?지내/, 암진단: /암|항암|림프종|백혈병/, 암치료중: /항암|암\s?치료/, 암치료뒤: /항암.{0,8}(끝|마친|마쳤)/, 면역항암제: /면역항암|키트루다|옵디보/, 마약성진통제: /마약성|모르핀|옥시코돈|펜타닐/, 정신과약: /항우울|정신과\s?약|수면제|신경안정제/ };
    var 내 = { 당뇨: 나.당뇨, 콩팥: 나.콩팥, 항응고제: 나.피, COPD: 나.폐 };
    return 쇠.some(function (k) { return 내[k] || (표[k] && 표[k].test(q)); }); }
  function 말판정(q) { var a = 토막줄급(q), b = 개념판정(q), 순 = { '119': 4, '위기': 3, '지금': 3, '오늘': 2, '며칠안': 1 }; if (b && b.급 === '위기') b = null; if (!a) return b; if (!b) return a; return 순[b.급] > 순[a.급] ? b : a; }   /* 12-07 토막 줄 + 개념 사전 — 둘 중 높은 급(위기는 위기봄이 맡음) */
  window.약지도말판정 = function (q) { try { return 백세토막 ? 말판정(String(q || '')) : null; } catch (e) { return null; } };
})();
