#!/bin/sh
# 도면 다시 만들기: core_texts.py(핵심 구조도 문구) · gen_seq.py(시간 순서도) · gen_glossary.py(용어) 를 고친 뒤 실행
# 사용: sh tools/build_diagrams.sh   (analyses/google-ai-glasses 폴더에서)
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
F="$HERE/google-ai-glasses.drawio"
G="$HERE/tools/diagram_gen"
printf '<mxfile host="app.diagrams.net" agent="claude-code"></mxfile>' > "$F"
python3 -I "$G/gen_core.py" "$F"
python3 -I "$G/gen_seq.py" "$F"
python3 -I "$G/gen_glossary.py" "$F"
# PNG/SVG 내보내기 (draw.io 데스크톱 CLI; macOS 경로, Linux는 drawio 명령)
D=/Applications/draw.io.app/Contents/MacOS/draw.io
[ -x "$D" ] || D=$(command -v drawio || true)
if [ -z "$D" ]; then echo "draw.io 가 없어 PNG/SVG 내보내기는 건너뜀"; exit 0; fi
i=1
for n in 1-core 2-sequence 3-glossary; do
  "$D" -x -f png -p $i -s 1 -b 10 -o "$HERE/pages/google-ai-glasses-$n.png" "$F" >/dev/null 2>&1
  "$D" -x -f svg -p $i -o "$HERE/pages/google-ai-glasses-$n.svg" "$F" >/dev/null 2>&1
  i=$((i+1))
done
# 탭 3개를 한 장으로 합친 이미지 (drawio 옆에 google-ai-glasses.png/.svg)
TMP="${TMPDIR:-/tmp}/google-ai-glasses-all.$$.drawio"
python3 -I "$G/combine_pages.py" "$F" "$TMP"
"$D" -x -f png -s 1 -b 20 -o "$HERE/google-ai-glasses.png" "$TMP" >/dev/null 2>&1
"$D" -x -f svg -b 20 -o "$HERE/google-ai-glasses.svg" "$TMP" >/dev/null 2>&1
rm -f "$TMP"
echo "done: $F, $HERE/google-ai-glasses.png|svg (전체 한 장), $HERE/pages/ (탭별)"
