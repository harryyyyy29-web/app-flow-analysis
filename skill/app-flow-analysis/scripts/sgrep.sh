#!/bin/bash
# 네이티브 문자열 검색.  usage: WORK=<작업폴더> sgrep.sh <정규식> [최대줄수]
# WORK/native_strings.txt (prepare_workspace.sh 가 만듦) 또는 WORK/all_native_strings.txt 를 검색한다.
cd "${WORK:?WORK=분석 작업 폴더를 지정하세요}" || exit 1
FILE=native_strings.txt; [ -f "$FILE" ] || FILE=all_native_strings.txt
# C++ 맹글링 심볼(_ZN 등)은 잡음이라 제외
LC_ALL=C grep -n -i -E "$1" "$FILE" | LC_ALL=C grep -v -E '_ZN|_ZT|_ZZ|NSt' | cut -c1-230 | head -${2:-40}
