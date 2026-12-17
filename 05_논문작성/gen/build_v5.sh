#!/bin/bash
# 통합본 빌드: 인용 처리 → 요지·ABSTRACT 복사 → docx 생성 → 어절 단위 줄바꿈 후처리(postfix) → QA → PDF
# 사용: bash gen/build_v5.sh 출력파일명.docx   (05_논문작성 폴더에서 실행)
set -e
OUT="$1"; [ -z "$OUT" ] && { echo "출력 파일명을 주세요"; exit 1; }
python3 gen/cite.py >/dev/null
cp 원고_v5/00_표지.md 원고_v5/01_국문요지.md 원고_v5/10_ABSTRACT.md 원고_v5/_build/
node gen/make_docx_v4.js --v5 "$OUT" | tail -1
python3 gen/postfix.py "$OUT"
python3 gen/qa.py "$OUT" | tail -1
S=$(ls -d /root/.claude/skills/synced/*/docx 2>/dev/null | head -1)
python3 "$S/scripts/office/soffice.py" --headless --convert-to pdf "$OUT" >/dev/null 2>&1
echo "wordWrap 0 남은 곳: $(unzip -p "$OUT" word/document.xml | grep -c 'wordWrap w:val="0"')"
pdfinfo "${OUT%.docx}.pdf" | grep Pages
