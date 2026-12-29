// 공유 미리보기 그림(og.jpg 1200×630)과 홈 화면 아이콘(touch.png 180)을 다시 만든다: node static/make.js
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => { const b = await chromium.launch(); let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto('file://' + path.join(__dirname, 'og.html'), { waitUntil: 'networkidle' }); await p.waitForTimeout(800);
  console.log('font', await p.evaluate(() => document.fonts.check('800 100px "Pretendard Variable"')));
  await p.screenshot({ path: path.join(__dirname, 'og.jpg'), type: 'jpeg', quality: 90 });
  p = await b.newPage({ viewport: { width: 180, height: 180 } });
  await p.setContent('<body style="margin:0">' + fs.readFileSync(path.join(__dirname, 'icon.svg'), 'utf8').replace('rx="14"', 'rx="0"').replace('<svg ', '<svg width="180" height="180" ') + '</body>');
  await p.screenshot({ path: path.join(__dirname, 'touch.png') }); await b.close(); })();
