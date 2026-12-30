// 홈페이지 검사 — 네 폭 × 모든 화면(탭 7 + 글 5)에서 가로 넘침·글자 잘림·글꼴·손가락 크기·그림 로딩·탭 표시를 보고 화면을 찍는다.
// 사용: node check.js [그림 폴더]   통과: 끝 줄 PASS
const { chromium } = require('playwright'); const path = require('path');
const out = process.argv[2] || '/tmp';
const BASE = process.env.BASE || '';  // 예: BASE=http://127.0.0.1:8799 (node deploy/serve.mjs) — 공개 판과 같은 주소 방식으로 검사. 없으면 미리보기 판(dist-preview, #주소)
const R = v => v === 'home' ? '/' : '/' + v.replace(/^(post|notice)-/, '$1/');
const VIEWS = ['home', 'classes', 'timetable', 'guide', 'notice', 'stories', 'about', 'map', 'post-mid', 'post-h1p', 'post-h3', 'post-graph', 'post-diff'];
(async () => {
  const b = await chromium.launch(); let fail = 0; const bad = m => { fail++; console.log('  ✗', m); };
  for (const w of [1280, 768, 390, 360]) {
    const p = await b.newPage({ viewport: { width: w, height: 800 } });
    const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('req ' + r.url().slice(-40)));
    await p.goto(BASE ? BASE + '/' : 'file://' + path.join(__dirname, 'dist-preview', 'index.html'), { waitUntil: 'networkidle' });
    for (const v of VIEWS) {
      if (BASE) { await p.goto(BASE + R(v), { waitUntil: 'networkidle' }); const t = await p.title(); if (v !== 'home' && !t.includes(' · 박찬')) bad(w + ' title ' + v + ' ' + t); }
      else { await p.evaluate(h => { location.hash = h; }, v); await p.waitForTimeout(350); }
      if (v === 'notice') await p.click('.ntc summary');
      if (v === 'about' && !(await p.locator('#v-about .toc button').count())) bad(w + ' toc');
      await p.evaluate(async () => { for (const i of document.querySelectorAll('.view.on img')) { i.loading = 'eager'; if (!i.complete) await new Promise(r => { i.onload = i.onerror = r; }); } });
      const r = await p.evaluate(() => {
        const W = document.documentElement.clientWidth, over = [], clip = [], small = [], img = [];
        const vis = el => el.offsetParent !== null || getComputedStyle(el).position === 'sticky';
        document.querySelectorAll('.main *, footer *').forEach(el => { if (!vis(el)) return; const q = el.getBoundingClientRect();
          if (q.width && (q.right > W + 1 || q.left < -1)) over.push(el.tagName + '.' + el.className);
          if (el.children.length === 0 && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).display !== 'inline') clip.push(el.textContent.slice(0, 16)); });
        document.querySelectorAll('.main a, .main button, .main summary, .nv, .tel').forEach(el => { if (!vis(el)) return; const q = el.getBoundingClientRect();
          if (q.height && q.height < 40 && !el.closest('.post p, .post td, .row h2, .info, .srcs li')) small.push(el.textContent.trim().slice(0, 12) + ':' + Math.round(q.height)); });
        document.querySelectorAll('.view.on img').forEach(i => { if (!i.naturalWidth) img.push(i.getAttribute('src')); });
        const on = document.querySelectorAll('.view.on'), nv = document.querySelectorAll('.nv.on');
        return { sw: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight, over, clip, small, img, views: on.length, id: on[0] && on[0].id, nav: nv.length,
          font: document.fonts.check('16px "Pretendard Variable"'), text: on[0] ? on[0].innerText.length : 0 };
      });
      const ok = r.sw === w && !r.over.length && !r.clip.length && !r.small.length && !r.img.length && r.views === 1 && r.id === 'v-' + v && r.nav === 1 && r.font && r.text > 40;
      console.log(w, v, r.h, ok ? 'ok' : JSON.stringify(r)); if (!ok) fail++;
      await p.screenshot({ path: path.join(out, `s_${w}_${v}.png`), fullPage: true });
    }
    // 홈: 학년 누르기 → 답 → 다시 누르면 닫힘 → 안내 글 읽기는 홈페이지 안의 글로
    await p.click('.logo'); await p.waitForTimeout(300);
    for (const g of ['m1', 'm2', 'm3', 'h2']) { await p.click(`[data-g=${g}]`); if (await p.locator('#answer').isHidden()) bad(w + ' answer ' + g); }
    await p.screenshot({ path: path.join(out, `s_${w}_home_h2.png`), fullPage: true });
    await p.click('[data-g=h2]'); if (!(await p.locator('#answer').isHidden())) bad(w + ' toggle');
    await p.click('[data-g=m3]'); await p.click('#answer .more'); await p.waitForTimeout(300);
    if (await p.evaluate(() => (location.hash || location.pathname) + '|' + document.querySelector('.view.on').id) !== (BASE ? '/post/h1p' : '#post-h1p') + '|v-post-h1p') bad(w + ' inner link');
    if (BASE) { await p.goBack(); await p.waitForTimeout(300); if (await p.evaluate(() => document.querySelector('.view.on').id) !== 'v-home') bad(w + ' back'); }
    // 홈 공지 줄 → 공지사항 탭에서 그 줄이 펼쳐짐 · 없는 주소는 홈
    await p.click('.logo'); await p.waitForTimeout(200); await p.click('.nrow'); await p.waitForTimeout(300);
    if (!(await p.evaluate(() => document.querySelector('.view.on').id === 'v-notice' && !!document.querySelector('.feat, .ntc[open]')))) bad(w + ' notice open');
    if (BASE) await p.goto(BASE + '/nope', { waitUntil: 'networkidle' }); else { await p.evaluate(() => { location.hash = 'nope'; }); await p.waitForTimeout(200); }
    if (await p.evaluate(() => document.querySelector('.view.on').id) !== 'v-home') bad(w + ' fallback');
    // 블로그로 나가는 안내 글 링크가 남아 있으면 안 된다(맨 아래 「네이버 블로그에서도 보기」·바닥글 제외)
    if (BASE) { await p.goto(BASE + '/#classes', { waitUntil: 'networkidle' }); if (await p.evaluate(() => location.pathname + document.querySelector('.view.on').id) !== '/classesv-classes') bad(w + ' old hash link'); }
    const ext = await p.evaluate(() => [...document.querySelectorAll('.main a[href*="blog.naver.com"]')].filter(a => !a.closest('.src')).length);
    if (ext) bad(w + ' blog links ' + ext);
    if (errs.length) bad(w + ' ' + errs.join('|'));
    await p.close();
  }
  await b.close(); console.log(fail ? 'FAIL ' + fail : 'PASS');
})();
