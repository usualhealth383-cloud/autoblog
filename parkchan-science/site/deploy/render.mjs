// 주소 하나에 맞는 응답을 만든다. Cloudflare Worker(worker.js)와 로컬 검사 서버(serve.mjs)가 같이 쓴다.
// files = { page, routes(JSON 글자), sitemap, assets: { '/og.jpg': [데이터, 형식], … } }
const SEC = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin' };
let ROUTES = null;
export function render(url, files) {
  const u = new URL(url);
  if (u.protocol === 'http:' && u.hostname.endsWith('chanscience.com')) return { status: 301, location: 'https://chanscience.com' + u.pathname };
  if (u.hostname === 'www.chanscience.com') return { status: 301, location: 'https://chanscience.com' + u.pathname };
  const path = u.pathname.length > 1 ? u.pathname.replace(/\/+$/, '') : '/';
  if (files.assets[path]) return { status: 200, body: files.assets[path][0], headers: { 'content-type': files.assets[path][1], 'cache-control': 'public, max-age=604800', ...SEC } };
  if (path === '/robots.txt') return { status: 200, body: 'User-agent: *\nAllow: /\nSitemap: https://chanscience.com/sitemap.xml\n', headers: { 'content-type': 'text/plain; charset=utf-8' } };
  if (path === '/sitemap.xml') return { status: 200, body: files.sitemap, headers: { 'content-type': 'application/xml; charset=utf-8' } };
  ROUTES = ROUTES || JSON.parse(files.routes);
  const r = ROUTES[path === '/index.html' ? '/' : path];
  if (!r) return { status: 302, location: '/' };          // 없는 주소는 첫 화면으로
  let html = files.page.replace(/<!--HEAD-->[\s\S]*?<!--\/HEAD-->/, r.head);
  if (r.id !== 'home')                                      // 그 주소의 화면을 처음부터 보이게(스크립트가 꺼져 있어도)
    html = html.replace('class="view on" id="v-home"', 'class="view" id="v-home"').replace(`class="view" id="v-${r.id}"`, `class="view on" id="v-${r.id}"`);
  return { status: 200, body: html, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', ...SEC } };
}
