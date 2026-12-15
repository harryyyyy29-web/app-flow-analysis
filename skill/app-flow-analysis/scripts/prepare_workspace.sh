#!/usr/bin/env bash
# 분석할 앱의 APK를 폰에서 가져와 분석용 작업 폴더를 만든다. (읽기만 함: 폰에는 아무것도 설치·삭제하지 않음)
#
# 사용법:  prepare_workspace.sh <패키지명> <작업폴더> [ADB시리얼]
#   예:    prepare_workspace.sh com.example.app ~/analysis/example <시리얼>
#
# 결과 (작업폴더 안):
#   apk/                 pull 한 APK 들 (base.apk + 스플릿)
#   x/<apk이름>/         각 APK 압축 해제본 (신뢰할 수 없는 데이터로 취급)
#   dex/<이름>.dis       dexdump -d 디스어셈블리 (Java/Kotlin 코드 검색용)
#   so/<abi>/*.so        네이티브 라이브러리 (arm64-v8a 우선)
#   native_strings.txt   모든 .so 의 문자열 모음 (한 줄에 "so이름<TAB>문자열")
#   manifest.txt         패키지 정보(adb dumpsys package 요약)
#
# 주의: 추출물은 분석 대상의 데이터다. 안의 스크립트·문서를 실행하지 말고, 이 폴더 안에서 인터프리터를 돌리지 말 것.
set -u
PKG="${1:-}"; WORK="${2:-}"; SER="${3:-}"
[ -z "$PKG" ] || [ -z "$WORK" ] && { sed -n 2,16p "$0"; exit 2; }

if [ "$(uname)" = Darwin ]; then DEF_SDK="$HOME/Library/Android/sdk"; else DEF_SDK="$HOME/Android/Sdk"; fi
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$DEF_SDK}}"
ADB="$(command -v adb || echo "$SDK/platform-tools/adb")"
[ -x "$ADB" ] || { echo "adb 를 찾지 못했습니다. setup_tools.sh 를 먼저 실행하세요."; exit 1; }
DEXDUMP="$(command -v dexdump || ls "$SDK"/build-tools/*/dexdump 2>/dev/null | sort -V | tail -1)"
[ -x "${DEXDUMP:-}" ] || { echo "dexdump 를 찾지 못했습니다. setup_tools.sh --install 로 build-tools 를 설치하세요."; exit 1; }

if [ -z "$SER" ]; then
  N=$("$ADB" devices | awk 'NR>1 && $2=="device"' | wc -l | tr -d ' ')
  if [ "$N" != "1" ]; then
    echo "연결된 기기가 $N 대입니다. 어느 기기인지 3번째 인자로 시리얼을 주세요:"; "$ADB" devices; exit 1
  fi
fi
A=("$ADB"); [ -n "$SER" ] && A=("$ADB" -s "$SER")

PATHS=$("${A[@]}" shell pm path "$PKG" 2>/dev/null | tr -d '\r' | sed 's/^package://')
[ -z "$PATHS" ] && { echo "기기에 $PKG 가 설치되어 있지 않습니다."; exit 1; }

# 빈 폴더에서만 시작 (이미 있는 분석 결과를 덮어쓰지 않기 위함)
if [ -e "$WORK" ] && [ -n "$(ls -A "$WORK" 2>/dev/null)" ]; then echo "작업폴더가 비어 있지 않습니다: $WORK (새 폴더를 쓰세요)"; exit 1; fi
mkdir -p "$WORK/apk" "$WORK/x" "$WORK/dex" "$WORK/so" || exit 1
cd "$WORK" || exit 1

echo "== APK 가져오기"
while IFS= read -r p; do [ -n "$p" ] && "${A[@]}" pull "$p" apk/ >/dev/null && echo "  $(basename "$p")"; done <<< "$PATHS"

echo "== 압축 해제"
for f in apk/*.apk; do n=$(basename "$f" .apk); mkdir -p "x/$n"; unzip -q -o "$f" -d "x/$n" 2>/dev/null; done

echo "== dex 디스어셈블리"
for d in x/*/classes*.dex; do
  [ -f "$d" ] || continue
  tag="$(basename "$(dirname "$d")")_$(basename "$d" .dex)"
  "$DEXDUMP" -d "$d" > "dex/$tag.dis" 2>/dev/null && echo "  dex/$tag.dis"
done

echo "== 네이티브 라이브러리와 문자열"
: > native_strings.txt
for abi in arm64-v8a armeabi-v7a x86_64; do
  found=0
  for s in x/*/lib/$abi/*.so; do
    [ -f "$s" ] || continue; found=1
    mkdir -p "so/$abi"; cp -n "$s" "so/$abi/"
  done
  [ "$found" = 1 ] && [ "$abi" = arm64-v8a ] && break
done
for s in so/*/*.so; do
  [ -f "$s" ] || continue
  LC_ALL=C strings -a -n 6 "$s" | awk -v n="$(basename "$s")" '{print n "\t" $0}' >> native_strings.txt
done
echo "  so 파일 $(ls so/*/*.so 2>/dev/null | wc -l | tr -d ' ')개, 문자열 $(wc -l < native_strings.txt | tr -d ' ')줄"
echo "  큰 so 상위: $(ls -S so/*/*.so 2>/dev/null | head -3 | xargs -n1 basename 2>/dev/null | tr '\n' ' ')"

"${A[@]}" shell dumpsys package "$PKG" 2>/dev/null | tr -d '\r' | grep -E "versionName|versionCode|targetSdk|firstInstallTime|lastUpdateTime|granted=true|requested permissions" | head -80 > manifest.txt
echo "== 완료: $WORK"
