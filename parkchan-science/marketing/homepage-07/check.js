// 홈페이지 시안 화면 검사 — 네 폭에서 가로 넘침·글자 잘림·글꼴 로딩을 보고 전체 화면을 찍는다.
// 사용: node check.js [찍은 그림을 둘 폴더]   (playwright 는 컨테이너에 깔려 있다)
// 통과 기준: sw == 폭, clip 빈 배열, font true. bad 에 svg 안쪽 도형(rect·path·g)만 나오면 첫 화면 그림이 잘라 내는 것이라 정상.
const { chromium } = require('playwright');
const path = require('path');
const out = process.argv[2] || '/tmp';
(async () => {
  const b = await chromium.launch();
  for (const w of [1280, 768, 390, 360]) {
    const p = await b.newPage({ viewport: { width: w, height: 860 } });
    const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + path.join(__dirname, 'index.html'), { waitUntil: 'networkidle' });
    await p.waitForTimeout(1500);
    const r = await p.evaluate(() => {
      const W = document.documentElement.clientWidth, bad = [], clip = [];
      document.querySelectorAll('body *').forEach(el => {
        const q = el.getBoundingClientRect();
        if (q.width && q.right > W + 1 && getComputedStyle(el).position !== 'fixed') bad.push(el.tagName + ' ' + Math.round(q.right));
      });
      document.querySelectorAll('.blk b,.blk span,.cls b,.slot span,.tag,.ans b,.ans small,.grades button,.btn').forEach(el => {
        if (getComputedStyle(el).display !== 'none' && el.scrollWidth > el.clientWidth + 1) clip.push(el.className + ':' + el.textContent.slice(0, 14));
      });
      return { sw: document.documentElement.scrollWidth, bad: bad.slice(0, 5), clip: clip.slice(0, 10), font: document.fonts.check('16px "Pretendard Variable"') };
    });
    console.log(w, JSON.stringify(r), errs);
    await p.screenshot({ path: path.join(out, `home_${w}.png`), fullPage: true });
    await p.close();
  }
  await b.close();
})();
