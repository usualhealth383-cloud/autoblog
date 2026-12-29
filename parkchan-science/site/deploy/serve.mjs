// 로컬 검사 서버 — 공개 판과 같은 render() 로 dist 를 내준다: node deploy/serve.mjs [포트]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { render } from './render.mjs';
const D = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist'), rd = f => fs.readFileSync(path.join(D, f));
const J = 'image/jpeg', assets = { '/icon.svg': [rd('icon.svg'), 'image/svg+xml'], '/favicon.ico': [rd('icon.svg'), 'image/svg+xml'], '/touch.png': [rd('touch.png'), 'image/png'], '/og.jpg': [rd('og.jpg'), J] };
for (const f of fs.readdirSync(path.join(D, 'img'))) assets['/img/' + f] = [rd('img/' + f), J];
const files = { page: rd('index.html').toString(), routes: rd('routes.json').toString(), sitemap: rd('sitemap.xml').toString(), assets };
const port = +process.argv[2] || 8799;
http.createServer((q, s) => { const r = render('http://127.0.0.1:' + port + q.url, files);
  if (r.location) { s.writeHead(r.status, { location: r.location }); return s.end(); }
  s.writeHead(r.status, r.headers); s.end(r.body); }).listen(port, '127.0.0.1', () => console.log('serve', port));
