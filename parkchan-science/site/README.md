# 박찬 통합과학 학원 홈페이지 (chanscience.com)

`python3 build.py` → `dist/`(index.html + img). 검사 `node check.js <그림 폴더>` — 끝 줄 PASS 여야 하고, 찍힌 그림을 눈으로 본 뒤에만 올린다.

| 고칠 것 | 어디 |
|---|---|
| 공지사항 올리기 | `content/notices.json` 에 한 덩어리 추가(`id` 는 겹치지 않게, `date`, `tag` 갈래(모집·예정강의·수업 안내·안내·휴강), `title`, `lead` 한 줄, `rows` = [항목, 내용, 덧말] 줄들, `foot` 덧붙임, 이어 볼 곳 `"link": ["#classes", "글"]`, 위에 크게 띄울 공지는 `"pin": true`). **글 줄을 나열하지 말고 `rows` 로 「항목 · 내용」을 나눈다**(12-29 현욱님 「단순 나열은 안 된다」) → build → check → 올리기 |
| 반 · 시간 · 학년 버튼 · 한 주 시간표 | `build.py` 의 `CLASSES` · `GRADES` · `WEEK` (올라간 블로그 글과 원장님 확인 값만) |
| 글(반 안내 글 3편, 통합과학 이야기 2편, 원장 인사말) | 블로그 글이 기준. 블로그를 고쳤거나 새 글을 올렸으면 `import_blog.py` 의 `POSTS` 에 줄을 더하고 `python3 import_blog.py` → build |
| 메뉴(탭) | `build.py` 의 `MENU` — PC 는 왼쪽 묶음 메뉴, 폰은 위쪽 가로 탭(현욱님 투자 상황실과 같은 짜임) |
| 모양 | `tpl.html` |

- 화면 주소는 `#home` `#classes` `#timetable` `#notice` `#stories` `#about` `#map` `#post-mid|h1p|h3|graph|diff`, 공지 하나는 `#notice-<id>`.
- 「안내 글 읽기」는 모두 홈페이지 안의 글로 간다(check.js 가 블로그로 나가는 링크를 막는다). 글 맨 아래 「네이버 블로그에서도 보기」만 블로그로 나간다.
- 블로그에서 옮길 때 빼는 것: 표지 그림, 태그 줄, 상담 전화·주소 줄, 「예정강의」 줄(공지사항으로 옮김 — 「1등급」 같은 쓰지 않는 말은 싣지 않는다).
- 글 규칙은 `../marketing/HANDOFF.md` 2절(「아이」 대신 「학생」, 중등부 수업 설명에 「통합과학」 금지 등).
- 교습비·등록번호는 공지사항의 「교습비 안내」(`id: fee`) **한 곳에만** 둔다(12-29 현욱님 — 화면마다 바닥에 보이지 않게). 바닥글에는 그 공지로 가는 링크만. 표시 의무가 있어 지우지는 않는다.
- 글 화면은 `build.py` 의 `body()` 가 다듬는다: 첫 문단 크게, ①②③ 줄은 번호 목록, 「· 낱말 — 설명」 줄은 정리 목록, 굵은 문장은 형광 밑줄, 끝 인사는 서명, 원장 인사말에는 「이 글의 요점」 상자. 글자는 고치지 않는다.
- 원장님이 정한 문구(12-29 현욱님 전달)는 그대로 싣는다: 공지 「예정강의: 2027년 3월 중3 과학 하이탑 내신탑티어」 「예정강의: 2027년 3월 고1 통합과학 1등급 학교별 내신반」.

## 올리기 (2026-12-29 공개)
- 주소 **https://chanscience.com** (www 는 여기로 넘어온다). Cloudflare Worker 「chanscience」가 `dist/index.html` 과 `dist/img/*.jpg` 를 묶어 내준다 — `deploy/worker.js`, 올리기 `CF_ACCOUNT=<계정 번호> bash deploy/deploy.sh`.
- 그림을 새로 넣으면 `deploy/worker.js` 의 import 줄과 `IMG` 에도 더한다(그림은 스크립트와 함께 묶인다 · 묶음 한도 약 3 MB).
- 공개 사이트를 바꾸는 일이므로 **현욱님이 승인한 판만** 올린다. 올린 뒤 실제 주소를 폰·PC 로 열어 본다.
- 이 세션의 Cloudflare 연결로 되는 것: Worker 올리기, Worker 주소 연결(DNS 기록이 자동으로 생김). 안 되는 것: DNS 기록 직접 고치기, 도메인 등록 메뉴, Pages 파일 올리기.
