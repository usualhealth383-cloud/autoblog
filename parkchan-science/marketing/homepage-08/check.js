// 홈페이지 시안 8 검사 — 네 폭 × 학년 누르기 전·뒤에서 가로 넘침·글자 잘림·글꼴·손가락 크기를 보고 화면을 찍는다.
// 사용: node check.js [그림 폴더]   통과: 모든 줄의 bad·clip·small 이 빈 배열, font true
const { chromium } = require('playwright'); const path = require('path');
const out = process.argv[2] || '/tmp';
(async () => {
  const b = await chromium.launch(); let fail = 0;
  for (const w of [1280, 768, 390, 360]) for (const v of ['a']) {
    const p = await b.newPage({ viewport: { width: w, height: 800 }, deviceScaleFactor: 1 });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + path.join(__dirname, 'index.html') , { waitUntil: 'networkidle' });
    await p.waitForTimeout(1200);
    const states = v === 'a' ? ['', 'm1', 'm3', 'h2'] : [''];
    for (const g of states) {
      if (g) { await p.click(`[data-g=${g}]`); await p.waitForTimeout(500); }
      const r = await p.evaluate(() => {
        const W = document.documentElement.clientWidth, bad = [], clip = [], small = [];
        const vis = el => el.offsetParent !== null;
        document.querySelectorAll('body *').forEach(el => { if (!vis(el)) return; const q = el.getBoundingClientRect();
          if (q.width && (q.right > W + 1 || q.left < -1)) bad.push(el.tagName + '.' + el.className);
          if (el.children.length === 0 && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).display !== 'inline') clip.push(el.textContent.slice(0, 16)); });
        document.querySelectorAll('a,button').forEach(el => { if (!vis(el)) return; const q = el.getBoundingClientRect(); if (q.height < 36 && !el.closest('footer') && !el.classList.contains('more') && !el.classList.contains('logo')) small.push(el.textContent.trim().slice(0, 12) + ':' + Math.round(q.height)); });
        return { sw: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight, bad, clip, small, font: document.fonts.check('16px "Pretendard Variable"') };
      });
      if (r.sw !== w || r.bad.length || r.clip.length || r.small.length || !r.font || errs.length) fail++;
      console.log(w, v, g || '-', JSON.stringify(r), errs.join('|'));
      await p.screenshot({ path: path.join(out, `h8_${w}_${v}${g ? '_' + g : ''}.png`), fullPage: true });
    }
    // 선택된 학년을 다시 누르면 처음 화면으로 돌아가는지
    await p.click('[data-g=h2]'); await p.waitForTimeout(200);
    const back = await p.evaluate(() => document.getElementById('answer').hidden && !document.getElementById('hint').hidden && !document.querySelector('.grades [aria-pressed=true]'));
    if (!back) { fail++; console.log(w, 'TOGGLE FAIL'); }
    await p.close();
  }
  await b.close(); console.log(fail ? 'FAIL ' + fail : 'PASS');
})();
