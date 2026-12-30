// chanscience.com — 지은 홈페이지(dist)를 주소별로 내준다. 파일은 올릴 때 이 스크립트와 함께 묶여 들어온다(deploy.sh).
import { render } from './render.mjs';
import page from './index.html'; import routes from './routes.json.txt'; import sitemap from './sitemap.xml';
import icon from './icon.svg'; import touch from './touch.png'; import og from './og.jpg';
import a from './diff-1.jpg'; import b from './diff-2.jpg'; import c from './diff-3.jpg';
import bd from './building.jpg'; import en from './entrance.jpg';
import d from './graph-1.jpg'; import e from './graph-2.jpg'; import f from './h1p-1.jpg';
const J = 'image/jpeg';
const files = { page, routes, sitemap, assets: {
  '/icon.svg': [icon, 'image/svg+xml'], '/favicon.ico': [icon, 'image/svg+xml'], '/touch.png': [touch, 'image/png'], '/og.jpg': [og, J],
  '/img/building.jpg': [bd, J], '/img/entrance.jpg': [en, J],
  '/img/diff-1.jpg': [a, J], '/img/diff-2.jpg': [b, J], '/img/diff-3.jpg': [c, J], '/img/graph-1.jpg': [d, J], '/img/graph-2.jpg': [e, J], '/img/h1p-1.jpg': [f, J] } };
export default {
  async fetch(req) {
    const r = render(req.url, files);
    if (r.location) return Response.redirect(new URL(r.location, req.url).toString(), r.status);
    return new Response(r.body, { status: r.status, headers: r.headers });
  },
};
