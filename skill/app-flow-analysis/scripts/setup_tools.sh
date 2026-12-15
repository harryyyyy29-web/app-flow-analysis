#!/usr/bin/env bash
# app-flow-analysis 도구 점검·설치 (macOS, Ubuntu/Debian 계열 Linux)
#
# 기본 동작은 "점검만" 입니다. 아무것도 설치하지 않습니다.
#
#   setup_tools.sh                     점검만 (무엇이 있고 무엇이 빠졌는지 표로 보여 줌)
#   setup_tools.sh --install           빠진 도구를 모두 설치 (설치 목록을 보여 주고 확인을 받음)
#   setup_tools.sh --install --yes     확인 없이 설치 (Android SDK 라이선스 동의는 별도 옵션 필요)
#
# 옵션
#   --accept-android-licenses  Android SDK 라이선스에 동의 (직접 읽어 본 뒤에만 사용)
#   --with-ghidra              Ghidra 12.1.4 도 설치 (네이티브 .so 깊은 분석용, Apple Silicon + macOS 26 이상)
#   --no-rea-register          REA 를 Claude Code MCP 로 등록하는 단계를 건너뜀
#   --skill                    이 스킬(app-flow-analysis)을 ~/.claude/skills 에 복사 (이미 있으면 건너뜀)
#   --force-skill              --skill 과 함께: 이미 있어도 덮어씀
#
# 설치되는 것
#   1) 분석 키트 (scripts/setup_kit.sh, 관리자 권한 불필요, ~/app-flow-kit 한 폴더, 버전·체크섬 고정)
#      JDK 21 · Android platform-tools(adb) · build-tools 36.1.0(dexdump) · jadx 엔진(jadx-headless-mcp 0.7.1)
#      · jadx-dex(JadxDump) · apktool 3.0.3 · Node 26 · REA 6.8.0 (+ Claude Code MCP 등록) · [선택] Ghidra
#   2) 시스템 도구 (brew / apt)
#      llvm-objdump(네이티브 .so 분석) · python3 · strings · unzip · draw.io(도면 편집·PNG/SVG 내보내기)
#      · Chrome(SVG 도면 PNG) · [Linux] ImageMagick · 한글 글꼴(fonts-noto-cjk)
# 직접 해야 하는 것: Claude Code 설치·로그인, Homebrew 설치(macOS), sudo 비밀번호(Linux), 폰 USB 디버깅 허용

INSTALL=0; YES=0; ACCEPT_LIC=0; GHIDRA=0; NO_REG=0; SKILL=0; FORCE_SKILL=0
for a in "$@"; do
  case "$a" in
    --install) INSTALL=1 ;;
    --yes) YES=1 ;;
    --accept-android-licenses) ACCEPT_LIC=1 ;;
    --with-ghidra) GHIDRA=1 ;;
    --no-rea-register) NO_REG=1 ;;
    --extras) ;;  # 예전 옵션: 이제 jadx·apktool·JDK 는 기본 설치 대상
    --skill) SKILL=1 ;;
    --force-skill) FORCE_SKILL=1 ;;
    -h|--help) sed -n '2,26p' "$0"; exit 0 ;;
    *) echo "알 수 없는 옵션: $a (도움말: -h)"; exit 2 ;;
  esac
done

OS="$(uname)"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
KIT="${KIT_DIR:-$HOME/app-flow-kit}"
# 키트가 있으면 그 도구를 이 점검에서 쓴다 (전역 설정은 바꾸지 않음)
[ -f "$KIT/env.sh" ] && . "$KIT/env.sh"

APT=0
if [ "$OS" = Linux ] && command -v apt-get >/dev/null 2>&1; then APT=1; fi
if [ "$OS" != Darwin ] && [ "$APT" = 0 ]; then
  echo "시스템 도구 자동 설치는 macOS 와 apt 기반 Linux(Ubuntu/Debian) 만 지원합니다(현재: $OS). 분석 키트(setup_kit.sh)는 Linux 에서도 동작합니다."
fi

have() { command -v "$1" >/dev/null 2>&1; }
ver_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" = "$2" ]; }  # $1 >= $2

find_objdump() {
  have llvm-objdump && { command -v llvm-objdump; return; }
  [ -x /Library/Developer/CommandLineTools/usr/bin/llvm-objdump ] && { echo /Library/Developer/CommandLineTools/usr/bin/llvm-objdump; return; }
  ls /usr/bin/llvm-objdump-* /usr/lib/llvm-*/bin/llvm-objdump 2>/dev/null | sort -V | tail -1
}
find_java21() {
  local j="${JAVA_HOME:+$JAVA_HOME/bin/}java"
  "$j" -version 2>&1 | grep -qE 'version "(2[1-9]|[3-9][0-9])' && "$j" -version 2>&1 | head -1
}
find_dexdump() { have dexdump && { command -v dexdump; return; }; ls "${ANDROID_HOME:-/nonexistent}"/build-tools/*/dexdump 2>/dev/null | sort -V | tail -1; }
find_jadxjar() { [ -n "${REA_JADX_MCP_JAR:-}" ] && [ -f "$REA_JADX_MCP_JAR" ] && echo "$REA_JADX_MCP_JAR"; }
find_jadxdex() { have jadx-dex && [ -f "$KIT/tools/JadxDump.class" ] && command -v jadx-dex; }
find_apktool() { have apktool && echo "$(command -v apktool) ($(apktool --version 2>/dev/null))"; }
find_node() { have node && { local v; v=$(node --version); ver_ge "${v#v}" 24.22.0 && echo "$(command -v node) ($v)"; }; }
find_rea() { have rea && { local v; v=$(rea --version 2>/dev/null); [ "$v" = 6.8.0 ] && echo "$(command -v rea) ($v)"; }; }
find_rea_reg() { have claude && claude mcp list 2>/dev/null | grep -E '^rea:' | sed -E 's/^rea: *//' | cut -c1-70; }
find_chrome() {
  [ -d "/Applications/Google Chrome.app" ] && { echo "/Applications/Google Chrome.app"; return; }
  for c in google-chrome google-chrome-stable chromium chromium-browser; do command -v "$c" && return; done
}
find_drawio() {
  [ -x "/Applications/draw.io.app/Contents/MacOS/draw.io" ] && { echo "/Applications/draw.io.app"; return; }
  command -v drawio
}
find_fonts() { fc-list 2>/dev/null | grep -qi -E "Noto Sans CJK|Noto Sans KR|NanumGothic|Apple SD Gothic" && echo "한글 글꼴 있음"; }
find_imgcrop() { command -v sips || command -v magick || command -v convert; }

TODO=()   # 설치할 항목
NOTES=()  # 직접 해야 하는 일
row() { printf "  %-30s %-8s %s\n" "$1" "$2" "$3"; }
check() { # 이름 용도 경로 설치키
  if [ -n "$3" ]; then row "$1" "있음" "$3"
  else row "$1" "없음" "($2)"; [ -n "$4" ] && { printf '%s\n' "${TODO[@]}" | grep -qx "$4" || TODO+=("$4"); }; fi
}

echo "== app-flow-analysis 도구 점검 (키트: $KIT$([ -f "$KIT/env.sh" ] || echo ' — 아직 없음')) =="
echo "[분석 키트 — setup_kit.sh 로 설치]"
check "JDK 21+"                    "jadx·apktool·sdkmanager"          "$(find_java21)"  kit
check "adb (platform-tools)"       "폰에서 APK·로그 가져오기"        "$(command -v adb)" kit
check "dexdump (build-tools)"      "dex 디스어셈블리"                "$(find_dexdump)" kit
check "jadx 엔진 jar"              "Java 디컴파일 · REA Android 엔진" "$(find_jadxjar)" kit
check "jadx-dex (JadxDump)"        "큰 앱 dex 하나씩 디컴파일"       "$(find_jadxdex)" kit
check "apktool"                    "리소스·매니페스트 디코딩"        "$(find_apktool)" kit
check "Node.js 24.22+"             "REA 실행"                        "$(find_node)"    kit
check "REA 6.8.0 (rea-agents)"     "리버스 엔지니어링 MCP"           "$(find_rea)"     kit
if [ "$GHIDRA" = 1 ]; then check "Ghidra"  "네이티브 디컴파일 (선택)" "${GHIDRA_INSTALL_DIR:-}" kit; fi
echo "[Claude Code 연결]"
if have claude; then row "Claude Code" "있음" "$(claude --version 2>/dev/null | head -1)"
  REG="$(find_rea_reg)"
  if [ -n "$REG" ]; then row "REA MCP 등록" "등록됨" "$REG"
  else row "REA MCP 등록" "없음" "(키트 설치 때 rea setup 으로 등록)"; [ "$NO_REG" = 0 ] && { printf '%s\n' "${TODO[@]}" | grep -qx kit || TODO+=("kit"); }; fi
else row "Claude Code" "없음" "(직접 설치)"
  NOTES+=("Claude Code 설치: curl -fsSL https://claude.ai/install.sh | bash  → 새 터미널에서 claude 로 로그인. 그 뒤 이 스크립트를 다시 실행하면 REA 를 등록합니다.")
fi
echo "[시스템 도구]"
check "llvm-objdump"               "네이티브 .so 분석"               "$(find_objdump)" clt
if have python3; then check "python3" "도면 생성기·보조 스크립트" "$(command -v python3) ($(python3 --version 2>&1))" ""
else check "python3" "도면 생성기·보조 스크립트" "" python; fi
check "strings"                    "네이티브 문자열"                 "$(command -v strings)" binutils
check "unzip"                      "APK 풀기"                        "$(command -v unzip)"   unzip
check "draw.io"                    "도면 편집 · drawio→PNG/SVG"      "$(find_drawio)"  drawio
check "Chrome/Chromium"            "SVG 도면 → PNG"                  "$(find_chrome)"  chrome
if [ "$OS" != Darwin ]; then
  check "이미지 자르기(ImageMagick)" "도면 확인"                     "$(find_imgcrop)" imagemagick
  check "한글 글꼴(fonts-noto-cjk)"  "도면 한글 렌더링"              "$(find_fonts)"   fonts
fi
if [ "$OS" = Darwin ]; then
  if have brew; then row "Homebrew" "있음" "$(command -v brew)"
  else row "Homebrew" "없음" "(시스템 도구 설치에 필요)"
    NOTES+=("Homebrew 가 없습니다. 공식 설치 방법은 https://brew.sh 에 있습니다(스크립트가 대신 실행하지 않습니다). 분석 키트는 Homebrew 없이 설치됩니다."); fi
fi

echo
if [ "${#TODO[@]}" -eq 0 ]; then echo "빠진 도구가 없습니다."; else echo "빠진 항목: ${TODO[*]}"; fi
for n in "${NOTES[@]}"; do echo "※ $n"; done
[ -f "$KIT/env.sh" ] && echo "※ 키트 도구를 쓰려면 분석 창에서 먼저: source \"$KIT/env.sh\"  (그 창에서 claude 실행)"

apt_install() { sudo apt-get install -y "$@"; }
install_item() {
  case "$1" in
    kit)
      local args=()
      [ "$YES" = 1 ] && args+=(--yes)
      [ "$ACCEPT_LIC" = 1 ] && args+=(--accept-android-licenses)
      [ "$GHIDRA" = 1 ] && args+=(--with-ghidra)
      [ "$NO_REG" = 1 ] && args+=(--no-rea-register)
      KIT_DIR="$KIT" bash "$SCRIPT_DIR/setup_kit.sh" "${args[@]}" ;;
    clt)
      if [ "$APT" = 1 ]; then apt_install llvm
      else echo "→ Xcode Command Line Tools 설치 창을 엽니다(설치는 창에서 직접 진행)"; xcode-select --install; fi ;;
    python)   if [ "$APT" = 1 ]; then apt_install python3; else have brew && brew install python@3.13; fi ;;
    binutils) apt_install binutils ;;
    unzip)    apt_install unzip ;;
    imagemagick) apt_install imagemagick ;;
    fonts)    apt_install fonts-noto-cjk ;;
    drawio)
      if [ "$APT" = 1 ]; then
        if have snap; then sudo snap install drawio
        else echo "※ draw.io: https://github.com/jgraph/drawio-desktop/releases 의 .deb 를 받아 'sudo apt install ./drawio-*.deb'"; return 1; fi
      else have brew && brew install --cask drawio; fi ;;
    chrome)
      if [ "$APT" = 1 ]; then
        if have snap; then sudo snap install chromium
        else echo "※ Chrome: https://www.google.com/chrome/ 의 .deb 를 직접 설치하세요."; return 1; fi
      else have brew && brew install --cask google-chrome; fi ;;
  esac
}

FAIL=0
if [ "$INSTALL" = 1 ] && [ "${#TODO[@]}" -gt 0 ]; then
  ORDER=(clt python binutils unzip imagemagick fonts drawio chrome kit)
  PLAN=()
  for k in "${ORDER[@]}"; do printf '%s\n' "${TODO[@]}" | grep -qx "$k" && PLAN+=("$k"); done
  echo; echo "설치 계획: ${PLAN[*]}"
  if [ "$YES" != 1 ]; then
    read -r -p "이대로 설치할까요? [y/N] " ans
    case "$ans" in y|Y|yes) ;; *) echo "취소했습니다."; exit 0 ;; esac
  fi
  if [ "$APT" = 1 ] && printf '%s\n' "${PLAN[@]}" | grep -qvx kit; then echo "(apt 패키지 목록 갱신: sudo apt-get update)"; sudo apt-get update -qq; fi
  for k in "${PLAN[@]}"; do
    echo "---- 설치: $k"
    install_item "$k" || { echo "!! $k 설치 실패 또는 건너뜀"; FAIL=1; }
  done
  echo; echo "== 설치 후 다시 점검 =="
  RE=(); [ "$GHIDRA" = 1 ] && RE+=(--with-ghidra); [ "$NO_REG" = 1 ] && RE+=(--no-rea-register)
  [ "$SKILL" = 1 ] && RE+=(--skill); [ "$FORCE_SKILL" = 1 ] && RE+=(--force-skill)
  exec "$0" "${RE[@]}"
elif [ "$INSTALL" = 0 ] && [ "${#TODO[@]}" -gt 0 ]; then
  echo "설치하려면: $0 --install   (Android SDK 라이선스에 동의한다면 --accept-android-licenses 도)"
fi

if [ "$SKILL" = 1 ]; then
  SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"; DEST="$HOME/.claude/skills/app-flow-analysis"
  if [ -e "$DEST" ] && [ "$FORCE_SKILL" != 1 ]; then echo "스킬이 이미 있습니다: $DEST (덮어쓰려면 --force-skill)"
  else mkdir -p "$HOME/.claude/skills"; rm -rf "$DEST"; cp -R "$SKILL_SRC" "$DEST" && echo "스킬을 설치했습니다: $DEST (새 Claude Code 세션부터 적용)"; fi
fi
exit $FAIL
