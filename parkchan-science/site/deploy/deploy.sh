#!/bin/bash
# chanscience.com 에 올리기 — python3 build.py 와 node check.js(PASS) 뒤에, 현욱님이 공개를 승인한 판만 올린다.
# Cloudflare Worker 「chanscience」 한 개가 index.html 과 그림을 묶어 내준다(주소 chanscience.com · www 는 여기에 붙어 있다).
# Pages 파일 올리기(wrangler pages deploy)는 이 세션의 연결에서 인증이 막혀 쓰지 못한다(12-29).
# 계정 번호는 넣어 주어야 한다: CF_ACCOUNT=... bash deploy/deploy.sh   (세션 연결이 인증을 대신 넣는다 — 키를 적지 않는다)
set -e; cd "$(dirname "$0")/.."
[ -n "$CF_ACCOUNT" ] || { echo "CF_ACCOUNT 를 넣어 주세요"; exit 1; }
IMGS=$(for f in dist/img/*.jpg; do n=$(basename "$f"); printf -- "-F %s=@%s;type=application/octet-stream " "$n" "$f"; done)
curl -s -m 90 -X PUT "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT/workers/scripts/chanscience" -H 'Authorization: Bearer dummy' \
  -F 'metadata={"main_module":"worker.js","compatibility_date":"2026-01-01"};type=application/json' \
  -F 'worker.js=@deploy/worker.js;type=application/javascript+module' -F 'index.html=@dist/index.html;type=text/plain' $IMGS \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('올리기', d.get('success'), d.get('errors'))"
sleep 5; curl -s -m 30 -o /tmp/chan_live.html https://chanscience.com/ && cmp -s /tmp/chan_live.html dist/index.html && echo "확인: chanscience.com 이 방금 지은 판과 같습니다" || echo "⚠ 아직 다릅니다 — 1분 뒤 다시 확인"
