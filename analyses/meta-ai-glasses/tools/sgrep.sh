#!/bin/bash
# usage: sgrep.sh <regex> [max]
cd "${WORK:?WORK=분석 작업 폴더(all_native_strings.txt가 있는 곳)를 지정하세요}"
F='^[0-9]*:_ZN\|^[0-9]*:_ZT\|^[0-9]*:NSt\|^[0-9]*:N8face'
LC_ALL=C grep -n -i -E "$1" all_native_strings.txt | LC_ALL=C grep -v "$F" | LC_ALL=C grep -v -i "bulunamad" | cut -c1-210 | head -${2:-40}
