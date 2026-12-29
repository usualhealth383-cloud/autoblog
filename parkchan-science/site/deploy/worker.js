// chanscience.com — 지은 홈페이지(dist)를 그대로 내준다. 파일은 올릴 때 이 스크립트와 함께 묶여 들어온다.
import page from './index.html';
import a from './diff-1.jpg'; import b from './diff-2.jpg'; import c from './diff-3.jpg';
import d from './graph-1.jpg'; import e from './graph-2.jpg'; import f from './h1p-1.jpg';
const IMG = { 'diff-1': a, 'diff-2': b, 'diff-3': c, 'graph-1': d, 'graph-2': e, 'h1p-1': f };
const SEC = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin' };
export default {
  async fetch(req) {
    const u = new URL(req.url);
    if (u.hostname === 'www.chanscience.com') return Response.redirect('https://chanscience.com' + u.pathname, 301);
    const m = u.pathname.match(/^\/img\/([a-z0-9-]+)\.jpg$/);
    if (m && IMG[m[1]]) return new Response(IMG[m[1]], { headers: { 'content-type': 'image/jpeg', 'cache-control': 'public, max-age=604800', ...SEC } });
    if (u.pathname === '/robots.txt') return new Response('User-agent: *\nAllow: /\n', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
    if (u.pathname === '/' || u.pathname === '/index.html') return new Response(page, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', ...SEC } });
    return Response.redirect('https://' + u.host + '/', 302);
  },
};
