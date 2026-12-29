# 박찬 통합과학 학원 홈페이지 (chanscience.com)

`python3 build.py` → `dist/`(index.html + img). 검사 `node check.js <그림 폴더>` — 끝 줄 PASS 여야 하고, 찍힌 그림을 눈으로 본 뒤에만 올린다.

| 고칠 것 | 어디 |
|---|---|
| 공지사항 올리기 | `content/notices.json` 맨 위에 한 덩어리 추가(`id` 는 겹치지 않게, `date`, `title`, `body` 줄 목록, 굵게는 `**글**`, 홈에도 보이게 하려면 `"pin": true`, 이어 볼 곳은 `"link": ["#classes", "글"]`) → build → check → 올리기 |
| 반 · 시간 · 학년 버튼 · 한 주 시간표 | `build.py` 의 `CLASSES` · `GRADES` · `WEEK` (올라간 블로그 글과 원장님 확인 값만) |
| 글(반 안내 글 3편, 통합과학 이야기 2편, 원장 인사말) | 블로그 글이 기준. 블로그를 고쳤거나 새 글을 올렸으면 `import_blog.py` 의 `POSTS` 에 줄을 더하고 `python3 import_blog.py` → build |
| 메뉴(탭) | `build.py` 의 `MENU` — PC 는 왼쪽 묶음 메뉴, 폰은 위쪽 가로 탭(현욱님 투자 상황실과 같은 짜임) |
| 모양 | `tpl.html` |

- 화면 주소는 `#home` `#classes` `#timetable` `#notice` `#stories` `#about` `#map` `#post-mid|h1p|h3|graph|diff`, 공지 하나는 `#notice-<id>`.
- 「안내 글 읽기」는 모두 홈페이지 안의 글로 간다(check.js 가 블로그로 나가는 링크를 막는다). 글 맨 아래 「네이버 블로그에서도 보기」만 블로그로 나간다.
- 블로그에서 옮길 때 빼는 것: 표지 그림, 태그 줄, 상담 전화·주소 줄, 「예정강의」 줄(공지사항으로 옮김 — 「1등급」 같은 쓰지 않는 말은 싣지 않는다).
- 글 규칙은 `../marketing/HANDOFF.md` 2절(「아이」 대신 「학생」, 중등부 수업 설명에 「통합과학」 금지 등).
