# 박찬 통합과학 학원 홈페이지 (chanscience.com)

`python3 build.py` → `dist/`(공개 판 — 화면마다 진짜 주소) · `python3 build.py --hash` → `dist-preview/`(아티팩트 미리보기 판 — #주소).
검사: `node deploy/serve.mjs 8799 &` 뒤 `BASE=http://127.0.0.1:8799 node check.js <그림 폴더>`(공개 판과 같은 주소 방식) — 끝 줄 PASS 여야 하고, 찍힌 그림을 눈으로 본 뒤에만 올린다. `BASE` 없이 돌리면 미리보기 판을 본다. 올린 뒤에는 `BASE=https://chanscience.com` 으로 한 번 더.

| 고칠 것 | 어디 |
|---|---|
| 공지사항 올리기 | `content/notices.json` 에 한 덩어리 추가(`id` 는 겹치지 않게, `date`, `tag` 갈래(모집·예정강의·수업 안내·안내·휴강), `title`, `lead` 한 줄, `rows` = [항목, 내용, 덧말] 줄들, `foot` 덧붙임, 이어 볼 곳 `"link": ["#classes", "글"]`, 위에 크게 띄울 공지는 `"pin": true`). **글 줄을 나열하지 말고 `rows` 로 「항목 · 내용」을 나눈다**(12-29 현욱님 「단순 나열은 안 된다」) → build → check → 올리기 |
| 반 · 시간 · 학년 버튼 · 한 주 시간표 | `build.py` 의 `CLASSES` · `GRADES` · `WEEK` (올라간 블로그 글과 원장님 확인 값만) |
| 글(반 안내 글 3편, 통합과학 이야기 2편, 원장 인사말) | 블로그 글이 기준. 블로그를 고쳤거나 새 글을 올렸으면 `import_blog.py` 의 `POSTS` 에 줄을 더하고 `python3 import_blog.py` → build |
| 메뉴(탭) | `build.py` 의 `MENU` — PC 는 왼쪽 묶음 메뉴, 폰은 위쪽 가로 탭(현욱님 투자 상황실과 같은 짜임) |
| 모양 | `tpl.html` |

- 화면 주소(12-29 검색 보강): `/` `/classes` `/timetable` `/notice` `/stories` `/about` `/map` `/post/mid|h1p|h3|graph|diff`, 공지 하나는 `/notice/<id>`. 옛 `/#classes` 꼴은 스크립트가 새 주소로 바꿔 준다. 없는 주소는 첫 화면으로 넘긴다.
- 틀과 글 안의 링크는 `#이름` 으로 적는다 — build 가 공개 판에서 진짜 주소로 바꾼다.
- 검색·공유 정보: 화면마다 제목·설명·canonical·og(`build.py` 의 `META`·`head()`), 학원 정보 JSON-LD(`LD`), `/sitemap.xml`, `/robots.txt`, 공유 그림 `static/og.jpg`·아이콘(`node static/make.js` 로 다시 만듦). 주소별 응답은 `deploy/render.mjs`(Worker 와 로컬 서버가 같이 씀).
- 「안내 글 읽기」는 모두 홈페이지 안의 글로 간다(check.js 가 블로그로 나가는 링크를 막는다). 글 맨 아래 「네이버 블로그에서도 보기」만 블로그로 나간다.
- 블로그에서 옮길 때 빼는 것: 표지 그림, 태그 줄, 상담 전화·주소 줄, 「예정강의」 줄(공지사항으로 옮김 — 「1등급」 같은 쓰지 않는 말은 싣지 않는다).
- 글 규칙은 `../marketing/HANDOFF.md` 2절(「아이」 대신 「학생」, 중등부 수업 설명에 「통합과학」 금지 등).
- 교습비·등록번호는 공지사항의 「교습비 안내」(`id: fee`) **한 곳에만** 둔다(12-29 현욱님 — 화면마다 바닥에 보이지 않게). 바닥글에는 그 공지로 가는 링크만. 표시 의무가 있어 지우지는 않는다.
- 글 화면은 `build.py` 의 `body()` 가 다듬는다: 첫 문단 크게, ①②③ 줄은 번호 목록, 「· 낱말 — 설명」 줄은 정리 목록, 굵은 문장은 형광 밑줄, 끝 인사는 서명, 원장 인사말에는 「이 글의 요점」 상자. 글자는 고치지 않는다.
- 원장님이 정한 문구(12-29 현욱님 전달)는 그대로 싣는다: 공지 「예정강의: 2027년 3월 중3 과학 하이탑 내신탑티어」 「예정강의: 2027년 3월 고1 통합과학 1등급 학교별 내신반」.

## 올리기 (2026-12-29 공개)
- 주소 **https://chanscience.com** (www 는 여기로 넘어온다). Cloudflare Worker 「chanscience」가 `dist/index.html` 과 `dist/img/*.jpg` 를 묶어 내준다 — `deploy/worker.js`, 올리기 `CF_ACCOUNT=<계정 번호> bash deploy/deploy.sh`.
- 그림을 새로 넣으면 `deploy/worker.js` 의 import 줄과 `files.assets` 에도 더한다. curl 로 올릴 때 묶음 안 이름은 **파일 이름**을 따른다(다르면 `;filename=` 을 붙인다). 올린 직후 1분쯤은 일부 주소가 옛 판으로 답할 수 있다(그림은 스크립트와 함께 묶인다 · 묶음 한도 약 3 MB).
- 공개 사이트를 바꾸는 일이므로 **현욱님이 승인한 판만** 올린다. 올린 뒤 실제 주소를 폰·PC 로 열어 본다.
- 이 세션의 Cloudflare 연결로 되는 것: Worker 올리기, Worker 주소 연결(DNS 기록이 자동으로 생김). 안 되는 것: DNS 기록 직접 고치기, 도메인 등록 메뉴, Pages 파일 올리기.
- 남은 검색 일: 네이버 서치어드바이저·구글 서치 콘솔 등록(소유 확인 태그를 받으면 `tpl.html` 머리에 넣는다 — DNS 방식은 이 세션에서 못 함).
- 「통합과학 안내」(`/guide`)의 사실은 `build.py` 의 `GUIDE_*` — parkchan-science `docs/19` 에서 확인된 것만 쓰고, 고치면 교재 첫머리(front.html 3쪽)·앱(`openWhy`)도 같이 고친다.
- 오시는 길의 건물·입구 사진(`img/building.jpg`·`entrance.jpg`)은 학원이 스마트플레이스에 올린 사진(「1_건물_정면_맑게」「4_입구_전경_보정본_글씨수정」)을 받아 잘라 쓴 것이다(12-30 현욱님 「학원 전경도 자연스레」). 사람은 찍히지 않았다. 새 사진이 올라오면 `m.place.naver.com/place/1297678376/home` 에서 다시 받는다.
