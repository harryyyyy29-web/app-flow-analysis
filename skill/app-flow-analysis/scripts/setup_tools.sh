#!/usr/bin/env bash
# 앱 정적 분석 도구 점검·설치 스크립트 (macOS, Ubuntu/Debian 계열 Linux)
#
# 기본 동작은 "점검만" 입니다. 아무것도 설치하지 않습니다.
#
#   setup_tools.sh                     점검만 (무엇이 있고 무엇이 빠졌는지 표로 보여 줌)
#   setup_tools.sh --install           빠진 필수 도구를 설치 (설치 목록을 보여 주고 확인을 받음)
#   setup_tools.sh --install --yes     확인 없이 설치
#
# 옵션
#   --extras                   jadx, apktool, JDK 도 점검/설치 (Java/Kotlin 위주 앱·여러 앱 연동 분석에 필요 — Google AI 안경 분석에서 사용)
#   --accept-android-licenses  Android SDK build-tools 설치에 필요한 라이선스에 동의 (직접 읽어 본 뒤에만 사용)
#   --skill                    이 스킬(app-flow-analysis)을 ~/.claude/skills 에 복사 (이미 있으면 건너뜀)
#   --force-skill              --skill 과 함께: 이미 있어도 덮어씀
#
# 필수: adb, dexdump(Android build-tools), llvm-objdump(Xcode Command Line Tools), python3
# 있으면 좋음: Google Chrome(SVG 도면 PNG 내보내기), draw.io(도면 편집 · draw.io CLI로 drawio→PNG/SVG 내보내기)
# 설치할 수 없고 점검만 함: REA(리버스 엔지니어링 MCP)
# macOS 기본 제공: strings, sips, unzip
# Ubuntu: apt 로 설치(sudo 필요). 단 dexdump(Android build-tools)와 Chrome 은 apt 로 깔 수 없어 안내만 함
#         (build-tools 는 Google 명령줄 도구의 sdkmanager 가 있으면 자동 설치).

INSTALL=0; YES=0; EXTRAS=0; ACCEPT_LIC=0; SKILL=0; FORCE_SKILL=0
for a in "$@"; do
  case "$a" in
    --install) INSTALL=1 ;;
    --yes) YES=1 ;;
    --extras) EXTRAS=1 ;;
    --accept-android-licenses) ACCEPT_LIC=1 ;;
    --skill) SKILL=1 ;;
    --force-skill) FORCE_SKILL=1 ;;
    -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
    *) echo "알 수 없는 옵션: $a (도움말: -h)"; exit 2 ;;
  esac
done

BUILD_TOOLS_VERSION="${BUILD_TOOLS_VERSION:-36.0.0}"
OS="$(uname)"
if [ "$OS" = Darwin ]; then DEF_SDK="$HOME/Library/Android/sdk"; else DEF_SDK="$HOME/Android/Sdk"; fi
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$DEF_SDK}}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

APT=0
if [ "$OS" = Linux ] && command -v apt-get >/dev/null 2>&1; then APT=1; fi
if [ "$OS" != Darwin ] && [ "$APT" = 0 ]; then
  echo "지원하는 환경은 macOS 와 apt 기반 Linux(Ubuntu/Debian) 입니다(현재: $OS). 점검 결과만 참고하고 설치는 직접 하세요."
  [ "$INSTALL" = 1 ] && { echo "설치를 중단합니다."; exit 1; }
fi

have() { command -v "$1" >/dev/null 2>&1; }

find_adb() {
  have adb && { command -v adb; return; }
  [ -x "$SDK/platform-tools/adb" ] && echo "$SDK/platform-tools/adb"
}
find_dexdump() {
  have dexdump && { command -v dexdump; return; }
  ls "$SDK"/build-tools/*/dexdump 2>/dev/null | sort -V | tail -1
}
find_objdump() {
  have llvm-objdump && { command -v llvm-objdump; return; }
  [ -x /Library/Developer/CommandLineTools/usr/bin/llvm-objdump ] && { echo /Library/Developer/CommandLineTools/usr/bin/llvm-objdump; return; }
  ls /usr/bin/llvm-objdump-* /usr/lib/llvm-*/bin/llvm-objdump 2>/dev/null | sort -V | tail -1
}
find_sdkmanager() {
  have sdkmanager && { command -v sdkmanager; return; }
  for p in "$SDK/cmdline-tools/latest/bin/sdkmanager" \
           "$(brew --prefix 2>/dev/null)/share/android-commandlinetools/cmdline-tools/latest/bin/sdkmanager"; do
    [ -x "$p" ] && { echo "$p"; return; }
  done
}
find_java() {
  # macOS 의 /usr/bin/java 는 실제 JDK 가 없어도 존재하는 껍데기라 실행해서 확인한다
  java -version >/dev/null 2>&1 && echo "$(command -v java)"
}
find_chrome() {
  [ -d "/Applications/Google Chrome.app" ] && { echo "/Applications/Google Chrome.app"; return; }
  for c in google-chrome google-chrome-stable chromium chromium-browser; do command -v "$c" && return; done
}
find_fonts() { fc-list 2>/dev/null | grep -qi -E "Noto Sans CJK|Noto Sans KR|NanumGothic|Apple SD Gothic" && echo "한글 글꼴 있음"; }
find_imgcrop() { command -v sips || command -v magick || command -v convert; }
find_drawio() { [ -d "/Applications/draw.io.app" ] && echo "/Applications/draw.io.app"; }
find_rea() {
  have claude || return
  claude mcp list 2>/dev/null | grep -E '^rea:' | sed -E 's/^rea: *//' | cut -c1-90
}

TODO=()   # 설치할 항목 이름
NOTES=()  # 직접 해야 하는 일 안내

row() { printf "  %-26s %-8s %s\n" "$1" "$2" "$3"; }
check() { # 이름 필수여부 경로 설치키
  local name="$1" need="$2" path="$3" key="$4"
  if [ -n "$path" ]; then row "$name" "있음" "$path"
  else row "$name" "없음" "($need)"; [ -n "$key" ] && TODO+=("$key"); fi
}

echo "== 분석 도구 점검 (SDK 위치: $SDK) =="
echo "[필수]"
check "adb"                 "필수" "$(find_adb)"     adb
check "dexdump"             "필수" "$(find_dexdump)" buildtools
check "llvm-objdump"        "필수" "$(find_objdump)" clt
if have python3; then check "python3" "필수" "$(command -v python3) ($(python3 --version 2>&1))" ""
else check "python3" "필수" "" python; fi
if [ "$OS" = Darwin ]; then
  for t in strings sips unzip; do check "$t (macOS 기본)" "필수" "$(command -v $t)" ""; done
else
  check "strings (binutils)" "필수" "$(command -v strings)" binutils
  check "unzip"              "필수" "$(command -v unzip)"   unzip
  check "이미지 자르기(ImageMagick)" "도면 확인용" "$(find_imgcrop)" imagemagick
  check "한글 글꼴(fonts-noto-cjk)" "도면 렌더링에 필요(없으면 한글이 네모로 나옴)" "$(find_fonts)" fonts
fi
echo "[있으면 좋음]"
check "Chrome/Chromium"     "도면 PNG 내보내기" "$(find_chrome)" chrome
if [ "$OS" = Darwin ]; then check "draw.io"             "도면 편집"         "$(find_drawio)" drawio; fi
if [ "$EXTRAS" = 1 ]; then
  echo "[추가 도구 (--extras)]"
  check "JDK"    "jadx/apktool/sdkmanager 에 필요" "$(find_java)" jdk
  check "jadx"   "Java 디컴파일"  "$(command -v jadx)"   jadx
  check "apktool" "리소스 디코딩" "$(command -v apktool)" apktool
fi
echo "[점검만 하는 것]"
REA_INFO="$(find_rea)"
if [ -n "$REA_INFO" ]; then row "REA (MCP)" "등록됨" "$(echo "$REA_INFO" | cut -c1-60)  (연결 상태는 claude 에서 /mcp 로 확인)"
else row "REA (MCP)" "없음" "(Claude Code 에 'rea' MCP 서버로 등록 필요)"
  NOTES+=("REA 는 이 스크립트로 설치할 수 없습니다. 보유한 REA 키트의 경로를 확인한 뒤: claude mcp add rea -- <REA 실행파일 경로> mcp  (문제가 있으면 'rea doctor')"); fi
if [ "$OS" = Darwin ]; then
echo "[Homebrew]"
if have brew; then row "brew" "있음" "$(command -v brew)"
else row "brew" "없음" "(설치 도구가 필요하면 먼저 필요)"
  NOTES+=("Homebrew 가 없습니다. 공식 설치 방법은 https://brew.sh 에 있습니다(스크립트가 대신 실행하지 않습니다)."); fi
fi

# build-tools 는 SDK 만 있으면 되고 java 와 sdkmanager 가 필요할 수 있어 같이 계획한다
if printf '%s\n' "${TODO[@]}" | grep -qx buildtools; then
  if [ -z "$(find_sdkmanager)" ]; then
    printf '%s\n' "${TODO[@]}" | grep -qx cmdtools || TODO+=("cmdtools")
  fi
  if [ -z "$(find_java)" ]; then printf '%s\n' "${TODO[@]}" | grep -qx jdk || TODO+=("jdk"); fi
fi

echo
if [ "${#TODO[@]}" -eq 0 ]; then echo "빠진 도구가 없습니다."; else
  echo "빠진 항목: ${TODO[*]}"
fi
for n in "${NOTES[@]}"; do echo "※ $n"; done
if [ -n "$(find_dexdump)" ] && ! have dexdump; then
  echo "※ dexdump 는 PATH 에 없습니다. 스킬 스크립트는 자동으로 찾아 쓰지만, 직접 쓰려면: export PATH=\"$(dirname "$(find_dexdump)"):\$PATH\""
fi

apt_install() { sudo apt-get install -y "$@"; }
install_item_linux() {
  case "$1" in
    clt)        apt_install llvm ;;
    python)     apt_install python3 ;;
    adb)        apt_install android-tools-adb ;;
    binutils)   apt_install binutils ;;
    unzip)      apt_install unzip ;;
    imagemagick) apt_install imagemagick ;;
    fonts)      apt_install fonts-noto-cjk ;;
    jdk)        apt_install openjdk-17-jdk-headless ;;
    jadx)       apt_install jadx ;;
    apktool)    apt_install apktool ;;
    chrome)     echo "※ Chrome 은 apt 로 깔 수 없습니다. https://www.google.com/chrome/ 의 .deb 를 직접 설치하거나 'sudo snap install chromium' 을 쓰세요." ; return 1 ;;
    cmdtools)   echo "※ Android 명령줄 도구는 https://developer.android.com/studio#command-line-tools-only 에서 받아 $SDK/cmdline-tools/latest/ 에 풀어 주세요(라이선스 동의 필요). 그 뒤 이 스크립트를 다시 실행하면 build-tools 를 설치합니다."; return 1 ;;
    buildtools) install_buildtools ;;
  esac
}
install_buildtools() {
  local sm; sm="$(find_sdkmanager)"
  if [ -z "$sm" ]; then echo "sdkmanager 를 찾지 못해 build-tools 를 설치하지 못했습니다."; return 1; fi
  if ! find_java >/dev/null; then echo "JDK 가 없어 build-tools 를 설치하지 못했습니다(--extras 로 JDK 설치 후 다시 실행)."; return 1; fi
  mkdir -p "$SDK"
  if [ "$ACCEPT_LIC" = 1 ]; then yes | "$sm" --sdk_root="$SDK" --licenses >/dev/null 2>&1
  else echo "※ Android SDK 라이선스에 동의해야 설치됩니다. 내용을 읽어 본 뒤 --accept-android-licenses 를 붙이거나 직접 'sdkmanager --licenses' 를 실행하세요."; fi
  "$sm" --sdk_root="$SDK" "build-tools;$BUILD_TOOLS_VERSION"
}
install_item() {
  if [ "$APT" = 1 ]; then install_item_linux "$1"; return; fi
  case "$1" in
    clt)        echo "→ Xcode Command Line Tools 설치 창을 엽니다(설치는 창에서 직접 진행)"; xcode-select --install ;;
    python)     have brew && brew install python@3.13 ;;
    adb)        have brew && brew install --cask android-platform-tools ;;
    chrome)     have brew && brew install --cask google-chrome ;;
    drawio)     have brew && brew install --cask drawio ;;
    jdk)        have brew && brew install --cask temurin@21 ;;
    jadx)       have brew && brew install jadx ;;
    apktool)    have brew && brew install apktool ;;
    cmdtools)   have brew && brew install --cask android-commandlinetools ;;
    buildtools)
      local sm; sm="$(find_sdkmanager)"
      if [ -z "$sm" ]; then echo "sdkmanager 를 찾지 못해 build-tools 를 설치하지 못했습니다."; return 1; fi
      if ! find_java >/dev/null; then echo "JDK 가 없어 build-tools 를 설치하지 못했습니다(--extras 로 JDK 설치 후 다시 실행)."; return 1; fi
      mkdir -p "$SDK"
      if [ "$ACCEPT_LIC" = 1 ]; then yes | "$sm" --sdk_root="$SDK" --licenses >/dev/null 2>&1
      else echo "※ Android SDK 라이선스에 동의해야 설치됩니다. 내용을 읽어 본 뒤 --accept-android-licenses 를 붙이거나 직접 'sdkmanager --licenses' 를 실행하세요."; fi
      "$sm" --sdk_root="$SDK" "build-tools;$BUILD_TOOLS_VERSION" ;;
  esac
}

FAIL=0
if [ "$INSTALL" = 1 ] && [ "${#TODO[@]}" -gt 0 ]; then
  # 설치 순서: JDK, 명령줄 도구, 나머지, build-tools 는 마지막
  ORDER=(clt python adb binutils unzip imagemagick fonts jdk cmdtools chrome drawio jadx apktool buildtools)
  PLAN=()
  for k in "${ORDER[@]}"; do printf '%s\n' "${TODO[@]}" | grep -qx "$k" && PLAN+=("$k"); done
  echo; echo "설치 계획: ${PLAN[*]}"
  if [ "$YES" != 1 ]; then
    read -r -p "이대로 설치할까요? [y/N] " ans
    case "$ans" in y|Y|yes) ;; *) echo "취소했습니다."; exit 0 ;; esac
  fi
  [ "$APT" = 1 ] && { echo "(apt 패키지 목록 갱신: sudo apt-get update)"; sudo apt-get update -qq; }
  for k in "${PLAN[@]}"; do
    echo "---- 설치: $k"
    install_item "$k" || { echo "!! $k 설치 실패 또는 건너뜀"; FAIL=1; }
  done
  echo; echo "== 설치 후 다시 점검 =="; exec "$0" $([ "$EXTRAS" = 1 ] && echo --extras)
elif [ "$INSTALL" = 0 ] && [ "${#TODO[@]}" -gt 0 ]; then
  echo "설치하려면: $0 --install   (확인 없이: --install --yes)"
fi

if [ "$SKILL" = 1 ]; then
  SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"; DEST="$HOME/.claude/skills/app-flow-analysis"
  if [ -e "$DEST" ] && [ "$FORCE_SKILL" != 1 ]; then echo "스킬이 이미 있습니다: $DEST (덮어쓰려면 --force-skill)"
  else mkdir -p "$HOME/.claude/skills"; rm -rf "$DEST"; cp -R "$SKILL_SRC" "$DEST" && echo "스킬을 설치했습니다: $DEST (새 Claude Code 세션부터 적용)"; fi
fi
exit $FAIL
