/* 토막대화 — 토막의 「되묻기 · 이어묻기」를 읽는 공용 조각 (2026-12-08 길동무 → 공용, Main 부탁)
   앱 낱말이 하나도 없다. 임상 사실을 새로 짓지 않는다 — 토막에 실린 글만 쓴다.

   앱이 붙이는 법 — 열 줄
   ① 이 파일을 앱 한 파일(HTML)에 그대로 심는다. 끝나면 window.토막대화 가 생긴다.
   ② 엔진의 「답」을 감싸, 답을 쓴 토막(뜻 문단의 id, 없으면 답.고른[0])을 찾아 어딘가에 기억한다.
      예) var _답=엔.답; 엔.답=function(f){ var a=_답.apply(this,arguments); 내토막 = 토막찾기(뜻id(a)); return a; };
   ③ 앱의 되묻기가 아무것도 안 낼 때 토막대화.되묻기(내토막) 를 쓴다 — {k, q, 칩[]} 꼴이라 그대로 그리면 된다.
      (급을 바꾸는 앱 물음이 먼저다. 토막 되묻기는 «빈 자리»를 메우는 몫이다.)
   ④ 답 끝에 토막대화.이어묻기(내토막) 를 칩으로 그린다. 칩마다 data-id(토막 id)·data-kan(답칸)·data-l(보이는 물음).
   ⑤ 칩 누름 처리: 토막대화.답칸풀기(토막, 답칸, 토막찾기) → {머리, 줄들[]} 을 칩 아래에 그린다.
      풀리지 않으면(null) «아무 말도 만들지 않는다» — 지어내는 것보다 비는 것이 낫다.
   ⑥ 토막찾기(id) 는 앱이 준다(그 앱의 묶음에서 id 로 토막 하나 돌려주기 · 없으면 null).
   ⑦ 받는 답칸은 일곱 꼴뿐이다: 오해.N · 할일 · 하지말것.N · 병원.오늘|지금|119|며칠안 · 병원에서 · 숫자.N · 토막:<id>
      («말» — 토막 본문 — 은 받지 않는다: 화면에 이미 보이는 글을 다시 여는 칩이 된다)
      그 밖의 꼴은 토막대화.아는칸() 이 거짓을 돌려주니, 그 칩은 그리지 않는다.
   ⑧ 되묻기 안에 「알약」 목록(셋)이 있으면 칩으로 쓴다(곁에 되.알약 과 같은 꼴). 없으면 물음만 그린다.
   ⑨ 머리말(「자주 듣는 오해」·「지금 할 일」 같은 말)은 이 파일이 돌려주는 글이다 — 앱의 네 말 사전에 그 열쇠를 넣어라.
   ⑩ 임상 숫자·급은 토막 것을 그대로 옮기기만 한다. 이 파일에서 새로 만들거나 고치지 않는다. */
(function(){
/* ── 1부: 어느 앱에서나 쓰는 읽는 함수 ── */
/* 받는 답칸 — 일곱 꼴. 12-08 Main: 「병원에서」(병원에 가면 하는 일)를 보탰다.
   금지: 「말」(토막 본문)은 넣지 않는다 — 화면에 이미 보이는 글을 다시 여는 칩이 된다(CS 와 같은 판단). */
var 칸꼴 = /^(오해(\.\d+)?|할일|하지말것(\.\d+)?|병원\.(오늘|지금|119|며칠안)|병원에서|숫자(\.\d+)?|토막:\S+)$/;
function 줄(x){ return String(x == null ? '' : x); }
var 토막대화 = {
  /* 되묻기 — {k, q, 칩[]} 꼴로 돌려준다(앱 되묻기와 같은 꼴) */
  되묻기: function(토){
    if(!토 || !(토.되묻기 instanceof Array) || !토.되묻기.length) return null;
    var it = 토.되묻기[0]; if(!it || !it.물음) return null;
    var 알 = (it.알약 instanceof Array) ? it.알약 : ((토.알약 instanceof Array) ? 토.알약 : []);
    return { k: '토막' + (it.빠진것 ? '·' + 줄(it.빠진것) : ''), q: 줄(it.물음),
             칩: 알.slice(0, 3).map(줄) };
  },
  /* 이어묻기 — 답칸이 아는 꼴인 것만 */
  이어묻기: function(토){
    if(!토 || !(토.이어묻기 instanceof Array)) return [];
    return 토.이어묻기.filter(function(x){ return x && x.물음 && 칸꼴.test(줄(x.답칸)); }).slice(0, 5);
  },
  아는칸: function(칸){ return 칸꼴.test(줄(칸)); },
  /* 답칸 풀기 — 토막에 실린 글만 쓴다. 찾기(id) 로 다른 토막을 받아 온다(없으면 안 그린다). */
  답칸풀기: function(토, 칸, 찾기){
    try{
      칸 = 줄(칸); if(!토 || !칸꼴.test(칸)) return null;
      var 조 = 칸.split('.'), 수 = 조[1] != null ? +조[1] : null;
      if(칸.indexOf('토막:') === 0){
        var 다 = 찾기 ? 찾기(칸.slice(3)) : null; if(!다) return null;
        var 줄들 = [];
        if(다.할일짧게 instanceof Array) 줄들 = 다.할일짧게.slice(0, 2).map(function(h){ return 줄(h.제목) + (h.풀이 ? ' — ' + 줄(h.풀이) : ''); });
        else if(다.할일 instanceof Array) 줄들 = 다.할일.slice(0, 2).map(줄);
        return { 머리: 줄(다.한줄 || 다.주제), 줄들: 줄들 };
      }
      if(조[0] === '오해'){
        var 오 = (토.오해 instanceof Array) ? 토.오해 : []; if(!오.length) return null;
        var 골 = 수 == null ? 오.slice(0, 2) : (오[수] ? [오[수]] : []);
        if(!골.length) return null;
        return { 머리: '자주 듣는 오해', 줄들: 골.map(function(o){ return '‘' + 줄(o.오해) + '’ — ' + 줄(o.바로); }) };
      }
      if(조[0] === '할일'){
        if(토.할일짧게 instanceof Array && 토.할일짧게.length)
          return { 머리: '지금 할 일', 줄들: 토.할일짧게.slice(0, 3).map(function(h){ return 줄(h.제목) + (h.풀이 ? ' — ' + 줄(h.풀이) : ''); }) };
        if(토.할일 instanceof Array && 토.할일.length) return { 머리: '지금 할 일', 줄들: 토.할일.slice(0, 3).map(줄) };
        return null;
      }
      if(조[0] === '하지말것'){
        var 말 = (토.하지말것 instanceof Array) ? 토.하지말것 : []; if(!말.length) return null;
        var 골2 = 수 == null ? 말.slice(0, 2) : (말[수] ? [말[수]] : []);
        if(!골2.length) return null;
        return { 머리: '이건 하지 마세요', 줄들: 골2.map(줄) };
      }
      if(칸 === '병원에서'){
        var 가 = 줄(토.병원에서).trim(); if(!가) return null;   /* 칸이 비면 칩을 그리지 않는다 */
        return { 머리: '병원에 가면', 줄들: [가] };
      }
      if(조[0] === '병원'){
        var 병 = (토.병원 && 토.병원[조[1]]) || null;
        if(!(병 instanceof Array) || !병.length) return null;
        /* 네 말 사전에 이미 있는 말만 쓴다(새 열쇠를 늘리지 않는다 — 사다리와 같은 말) */
        var 이름 = { '오늘': '오늘 병원에 전화', '지금': '지금 응급실', '119': '바로 119', '며칠안': '며칠 안에 진료' };
        return { 머리: 이름[조[1]] || '언제 병원에 가나', 줄들: 병.slice(0, 3).map(줄) };
      }
      if(조[0] === '숫자'){
        var 숫 = (토.숫자 instanceof Array) ? 토.숫자 : []; if(!숫.length) return null;
        var s = 수 == null ? 숫[0] : 숫[수]; if(!s) return null;
        return { 머리: 줄(s.이름), 줄들: [줄(s.값) + (s.단위 ? ' ' + 줄(s.단위) : '') + (s.덧 ? ' (' + 줄(s.덧) + ')' : '')] };
      }
    }catch(e){}
    return null;
  }
};
  window.토막대화 = 토막대화;
})();
