#!/usr/bin/env bash
# 앱 정적 분석 도구 점검·설치 스크립트 (macOS, Ubuntu/Debian 계열 Linux)
#
# 기본 동작은 "점검만" 입니다. 아무것도 설치하지 않습니다.
#
#   setup_tools.sh                     점검만 (무엇이 있고 무엇이 빠졌는지 표로 보여 줌)
#   setup_tools.sh --install           빠진 도구를 전부 설치 (설치 계획을 보여 주고 확인을 받음)
#   setup_tools.sh --install --yes     확인 없이 설치
#
# 옵션
#   --extras                   (예전 옵션. jadx 가 기본 목록에 들어가서 지금은 아무 영향 없음)
#   --accept-android-licenses  Android SDK build-tools 설치에 필요한 라이선스에 동의 (직접 읽어 본 뒤에만 사용)
#   --no-register              REA 를 Claude Code 에 등록하지 않음 (설치만 함)
#   --only=a,b                 계획 중 지정한 항목만 설치 (항목 이름은 점검 결과 맨 아래 "빠진 항목" 참고)
#   --skill                    이 스킬(app-flow-analysis)을 ~/.claude/skills 에 복사 (이미 있으면 건너뜀)
#   --force-skill              --skill 과 함께: 이미 있어도 덮어씀
#
# 이번 정적 분석에서 쓴 도구 전부:
#   기본   adb, dexdump(Android build-tools), llvm-objdump, strings, unzip, python3, Chrome(도면 PNG), sips(macOS), draw.io(CLI 내보내기)
#   Java   JDK 21(javac 포함), jadx(디컴파일), apktool  (Meta AI·Google AI 안경 분석에서 사용)
#   REA    Node.js, REA(rea-agents), Ghidra 12.1.4, JADX 어댑터 jar  (+ REA 를 Claude Code 에 MCP 로 등록)
# 사용자 범위(관리자 권한 없음)로 $TOOLS_HOME 에 설치: Node.js, REA, Ghidra, JADX 어댑터, apktool
#   TOOLS_HOME 기본값: ~/.local/share/app-flow-tools    이미 REA 키트(REA_KIT, 기본 ~/rea-class/kit)가 있으면 그것을 그대로 씀
# 나머지는 macOS 는 Homebrew, Ubuntu 는 apt(sudo 필요)로 설치. 다운로드는 체크섬(SHA-256)을 확인함.
# 직접 해야 하는 것: Ubuntu 의 Chrome·draw.io 와 Android 명령줄 도구(안내만 함), Claude Code 자체 설치

INSTALL=0; YES=0; EXTRAS=0; ACCEPT_LIC=0; SKILL=0; FORCE_SKILL=0; NOREG=0; ONLY=""
for a in "$@"; do
  case "$a" in
    --install) INSTALL=1 ;;
    --yes) YES=1 ;;
    --extras) EXTRAS=1 ;;
    --accept-android-licenses) ACCEPT_LIC=1 ;;
    --no-register) NOREG=1 ;;
    --only=*) ONLY="${a#--only=}" ;;
    --skill) SKILL=1 ;;
    --force-skill) FORCE_SKILL=1 ;;
    -h|--help) sed -n '2,/^$/p' "$0"; exit 0 ;;
    *) echo "알 수 없는 옵션: $a (도움말: -h)"; exit 2 ;;
  esac
done

# ---- 고정 버전 (체크섬은 공식 배포처 또는 REA 수업 키트의 설치 스크립트 값) ----
BUILD_TOOLS_VERSION="${BUILD_TOOLS_VERSION:-36.0.0}"
REA_VERSION="6.8.0"
NODE_VERSION="26.13.0"
JADX_URL="https://github.com/1013503897/jadx-headless-mcp/releases/download/v0.7.1/jadx-headless-mcp-0.7.1-all.jar"
JADX_SHA="6e5eacf500b64292bfb73c49797c1958f6ee44646e43e868039ae7feb573ff75"
APKTOOL_URL="https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar"
APKTOOL_SHA="dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423"
GHIDRA_LINUX_URL="https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.1.4_build/ghidra_12.1.4_PUBLIC_20260921.zip"
GHIDRA_LINUX_SHA="ddac49f903da9d5bac833e5cc79395098b9c33cfd3279be5f31bd00387d2d4db"
GHIDRA_MAC_URL="https://ghcr.io/v2/homebrew/core/ghidra/blobs/sha256:d2a6222389d18d32d48e55079407c1d877d90f86d692911b0399a6ff5e440a9a"
GHIDRA_MAC_SHA="d2a6222389d18d32d48e55079407c1d877d90f86d692911b0399a6ff5e440a9a"

OS="$(uname)"
case "$(uname -m)" in arm64|aarch64) ARCH=arm64 ;; x86_64) ARCH=x64 ;; *) ARCH=other ;; esac
if [ "$OS" = Darwin ]; then DEF_SDK="$HOME/Library/Android/sdk"; else DEF_SDK="$HOME/Android/Sdk"; fi
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$DEF_SDK}}"
KIT="${REA_KIT:-$HOME/rea-class/kit}"
TH="${TOOLS_HOME:-$HOME/.local/share/app-flow-tools}"; export TOOLS_HOME="$TH"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

APT=0
if [ "$OS" = Linux ] && command -v apt-get >/dev/null 2>&1; then APT=1; fi
if [ "$OS" != Darwin ] && [ "$APT" = 0 ]; then
  echo "지원하는 환경은 macOS 와 apt 기반 Linux(Ubuntu/Debian) 입니다(현재: $OS). 점검 결과만 참고하고 설치는 직접 하세요."
  [ "$INSTALL" = 1 ] && { echo "설치를 중단합니다."; exit 1; }
fi

have() { command -v "$1" >/dev/null 2>&1; }
ver_ge() { [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -1)" = "$2" ]; }   # $1 >= $2
first_file() { for p in "$@"; do [ -e "$p" ] && { echo "$p"; return; }; done; }

# ---------- 찾기 ----------
find_adb() { have adb && { command -v adb; return; }; first_file "$SDK/platform-tools/adb"; }
find_dexdump() { have dexdump && { command -v dexdump; return; }; ls "$SDK"/build-tools/*/dexdump "$KIT"/android-sdk/build-tools/*/dexdump 2>/dev/null | sort -V | tail -1; }
find_objdump() {
  have llvm-objdump && { command -v llvm-objdump; return; }
  [ -x /Library/Developer/CommandLineTools/usr/bin/llvm-objdump ] && { echo /Library/Developer/CommandLineTools/usr/bin/llvm-objdump; return; }
  ls /usr/bin/llvm-objdump-* /usr/lib/llvm-*/bin/llvm-objdump 2>/dev/null | sort -V | tail -1
}
find_sdkmanager() {
  have sdkmanager && { command -v sdkmanager; return; }
  first_file "$SDK/cmdline-tools/latest/bin/sdkmanager" \
    "$(brew --prefix 2>/dev/null)/share/android-commandlinetools/cmdline-tools/latest/bin/sdkmanager" \
    "$KIT/android-sdk/cmdline-tools/latest/bin/sdkmanager"
}
java_major() { "$1" -version 2>&1 | head -1 | sed -E 's/.*"([0-9]+)(\.[0-9]+)?.*/\1/'; }
find_jdk() {   # JDK 21 이상의 java 실행 파일 (macOS 의 /usr/bin/java 는 껍데기일 수 있어 실행해서 확인)
  local c m
  for c in "${JAVA_HOME:+$JAVA_HOME/bin/java}" "$(command -v java 2>/dev/null)" "$KIT/jdk/Contents/Home/bin/java" "$TH/jdk/bin/java"; do
    [ -n "$c" ] && [ -x "$c" ] && [ -x "$(dirname "$c")/javac" ] || continue   # javac 도 있어야 함(JadxDump.java 컴파일)
    m="$(java_major "$c" 2>/dev/null)"
    case "$m" in ''|*[!0-9]*) continue ;; esac
    [ "$m" -ge 21 ] && { echo "$c"; return; }
  done
}
java_home_of() {
  local j="$1"
  if [ "$OS" = Darwin ] && [ "$j" = /usr/bin/java ]; then /usr/libexec/java_home -v 21 2>/dev/null; return; fi
  dirname "$(dirname "$(readlink -f "$j" 2>/dev/null || echo "$j")")"
}
node_ok() { local v="${1#v}"; case "${v%%.*}" in 22) ver_ge "$v" 22.23.4 ;; 24) ver_ge "$v" 24.22.1 ;; 2[6-9]|[3-9][0-9]) ver_ge "$v" 26.12.1 ;; *) return 1 ;; esac; }
find_node() {
  local c
  for c in "$(command -v node 2>/dev/null)" "$KIT/node/bin/node" "$TH/node/bin/node"; do
    [ -n "$c" ] && [ -x "$c" ] && node_ok "$("$c" --version 2>/dev/null)" && { echo "$c"; return; }
  done
}
find_rea_bin() { have rea && { command -v rea; return; }; first_file "$KIT/npm/bin/rea" "$TH/npm/bin/rea"; }
find_ghidra() {
  local d
  for d in "${GHIDRA_INSTALL_DIR:-}" "$KIT/ghidra" "$TH/ghidra"; do
    [ -n "$d" ] && [ -x "$d/support/analyzeHeadless" ] && { echo "$d"; return; }
  done
}
find_jadxjar() { first_file "${REA_JADX_MCP_JAR:-/nonexistent}" "$KIT"/jadx/jadx-headless-mcp-*.jar "$TH"/jadx/jadx-headless-mcp-*.jar; }
find_apktool() { have apktool && { command -v apktool; return; }; first_file "$KIT/apktool/apktool" "$TH/apktool/apktool"; }
find_rea_registered() { have claude && claude mcp get rea 2>/dev/null | grep -q '^rea:' && echo "Claude Code 에 등록됨"; }
find_chrome() {
  [ -d "/Applications/Google Chrome.app" ] && { echo "/Applications/Google Chrome.app"; return; }
  for c in google-chrome google-chrome-stable chromium chromium-browser; do command -v "$c" && return; done
}
find_fonts() { fc-list 2>/dev/null | grep -qi -E "Noto Sans CJK|Noto Sans KR|NanumGothic|Apple SD Gothic" && echo "한글 글꼴 있음"; }
find_imgcrop() { command -v sips || command -v magick || command -v convert; }
find_drawio() { [ -d "/Applications/draw.io.app" ] && { echo "/Applications/draw.io.app"; return; }; command -v drawio || command -v draw.io; }

# ---------- 점검 ----------
TODO=(); NOTES=()
row() { printf "  %-28s %-8s %s\n" "$1" "$2" "$3"; }
check() { # 이름 사유 경로 설치키
  if [ -n "$3" ]; then row "$1" "있음" "$3"; else row "$1" "없음" "($2)"; [ -n "$4" ] && TODO+=("$4"); fi
}
want() { printf '%s\n' "${TODO[@]}" | grep -qx "$1"; }
add() { want "$1" || TODO+=("$1"); }

echo "== 분석 도구 점검 (SDK: $SDK / 사용자 도구: $TH) =="
echo "[기본 도구]"
check "adb"                 "필수" "$(find_adb)"     adb
check "dexdump"             "필수" "$(find_dexdump)" buildtools
check "llvm-objdump"        "필수" "$(find_objdump)" clt
if have python3; then check "python3" "필수" "$(command -v python3) ($(python3 --version 2>&1))" ""; else check "python3" "필수" "" python; fi
if [ "$OS" = Darwin ]; then
  for t in strings sips unzip; do check "$t (macOS 기본)" "필수" "$(command -v $t)" ""; done
else
  check "strings (binutils)" "필수" "$(command -v strings)" binutils
  check "unzip"              "필수" "$(command -v unzip)"   unzip
  check "ImageMagick"        "도면 확인용" "$(find_imgcrop)" imagemagick
  check "한글 글꼴"          "없으면 도면의 한글이 네모로 나옴" "$(find_fonts)" fonts
fi
check "Chrome/Chromium"     "도면 PNG 내보내기" "$(find_chrome)" chrome
check "draw.io 데스크톱"    "도면 편집·CLI 내보내기" "$(find_drawio)" drawio
echo "[REA 도구 묶음]"
check "JDK 21 이상"         "Ghidra·sdkmanager 에 필요" "$(find_jdk)" jdk
check "Node.js"             "REA 실행에 필요" "$(find_node)" node
check "REA (rea-agents)"    "리버스 엔지니어링 MCP" "$(find_rea_bin)" rea
check "Ghidra 12.1.x"       "네이티브 디컴파일(REA)" "$(find_ghidra)" ghidra
check "JADX 어댑터 jar"     "Java 분석(REA)" "$(find_jadxjar)" jadxjar
check "apktool"             "리소스 디코딩" "$(find_apktool)" apktool
check "jadx"                "Java/Kotlin 디컴파일" "$(command -v jadx)" jadxcli
if [ "$NOREG" = 0 ]; then
  check "REA → Claude Code 등록" "claude mcp 에 rea 서버" "$(find_rea_registered)" reareg
fi
[ "$OS" = Darwin ] && { echo "[Homebrew]"; if have brew; then row brew "있음" "$(command -v brew)"; else row brew "없음" "(설치에 필요)"; NOTES+=("Homebrew 가 없습니다. https://brew.sh 에서 설치하세요(스크립트가 대신 실행하지 않음)."); fi; }
have claude || NOTES+=("Claude Code(claude)가 없어 REA 를 등록할 수 없습니다. 먼저 Claude Code 를 설치하세요: https://claude.ai/install.sh")

# 의존 항목을 계획에 같이 넣는다
for k in apktool jadxcli; do want $k && [ -z "$(find_jdk)" ] && add jdk; done
want buildtools && { [ -z "$(find_sdkmanager)" ] && add cmdtools; [ -z "$(find_jdk)" ] && add jdk; }
for k in ghidra apktool; do want $k && [ -z "$(find_jdk)" ] && add jdk; done
want reareg && { [ -z "$(find_rea_bin)" ] && add rea; [ -z "$(find_ghidra)" ] && add ghidra; [ -z "$(find_jadxjar)" ] && add jadxjar; [ -z "$(find_jdk)" ] && add jdk; }
want rea && [ -z "$(find_node)" ] && add node
[ "$OS" = Linux ] && want ghidra && [ -z "$(command -v unzip)" ] && add unzip

echo
if [ "${#TODO[@]}" -eq 0 ]; then echo "빠진 도구가 없습니다."; else echo "빠진 항목: ${TODO[*]}"; fi
for n in "${NOTES[@]}"; do echo "※ $n"; done
if [ -n "$(find_dexdump)" ] && ! have dexdump; then
  echo "※ dexdump 는 PATH 에 없습니다. 스킬 스크립트는 자동으로 찾아 쓰지만, 직접 쓰려면: export PATH=\"$(dirname "$(find_dexdump)"):\$PATH\""
fi

# ---------- 설치 ----------
sha256_of() { if have shasum; then shasum -a 256 "$1" | cut -d' ' -f1; else sha256sum "$1" | cut -d' ' -f1; fi; }
fetch() { # url sha256 dest [헤더]
  local url="$1" sha="$2" dest="$3" hdr="${4:-}"; mkdir -p "$(dirname "$dest")"
  echo "  내려받는 중: $url"
  if [ -n "$hdr" ]; then curl -fL --retry 3 --connect-timeout 20 -H "$hdr" -o "$dest.part" "$url" || return 1
  else curl -fL --retry 3 --connect-timeout 20 -o "$dest.part" "$url" || return 1; fi
  if [ "$(sha256_of "$dest.part")" != "$sha" ]; then echo "!! 체크섬 불일치: $url"; rm -f "$dest.part"; return 1; fi
  mv "$dest.part" "$dest"
}
apt_install() { sudo apt-get install -y "$@"; }
brew_do() { have brew || { echo "Homebrew 가 없어 설치할 수 없습니다."; return 1; }; brew "$@"; }

install_node() {
  local tag ext; if [ "$OS" = Darwin ]; then tag="darwin-$ARCH"; ext=tar.gz; else tag="linux-$ARCH"; ext=tar.xz; fi
  local sha
  case "$tag" in
    darwin-arm64) sha=d38bd5e5a2ddce6bbb5ce45e46e208337da4d51fffe611e567fd32073d6439f6 ;;
    darwin-x64)   sha=525c9b29bb0263d687de60a4cec0e2a6db876a8eb032369e5795eca71e7c358e ;;
    linux-x64)    sha=d28a96af6c38596f6d9d97c0ee531c13d238d757742387d1928de822d959e997 ;;
    linux-arm64)  sha=406fe3fbde1c054adff8b297c16fdb5af6659db327c1ac8acd46b56ef1af9a92 ;;
    *) echo "이 CPU 용 Node.js 를 준비하지 못했습니다($tag)."; return 1 ;;
  esac
  [ "$ext" = tar.xz ] && ! have xz && apt_install xz-utils
  local f="$TH/_dl/node-v$NODE_VERSION-$tag.$ext"
  fetch "https://nodejs.org/dist/v$NODE_VERSION/node-v$NODE_VERSION-$tag.$ext" "$sha" "$f" || return 1
  rm -rf "$TH/node.tmp"; mkdir -p "$TH/node.tmp"; tar -xf "$f" -C "$TH/node.tmp" --strip-components=1 || return 1
  rm -rf "$TH/node"; mv "$TH/node.tmp" "$TH/node"
}
install_rea() {
  local n; n="$(find_node)"; [ -n "$n" ] || { echo "Node.js 가 없어 REA 를 설치하지 못했습니다."; return 1; }
  PATH="$(dirname "$n"):$PATH" npm install -g --prefix "$TH/npm" --cache "$TH/npm-cache" --ignore-scripts --omit=optional --no-audit --no-fund "rea-agents@$REA_VERSION"
}
install_jadxjar() { fetch "$JADX_URL" "$JADX_SHA" "$TH/jadx/jadx-headless-mcp-0.7.1-all.jar"; }
install_apktool() {
  fetch "$APKTOOL_URL" "$APKTOOL_SHA" "$TH/apktool/apktool.jar" || return 1
  cat > "$TH/apktool/apktool" <<'EOS'
#!/bin/bash
# JAVA_HOME 이 있으면 그 java, 없으면 PATH 의 java 로 apktool.jar 를 실행한다
d=$(cd "$(dirname "$0")" && pwd)
exec "${JAVA_HOME:+$JAVA_HOME/bin/}java" -jar "$d/apktool.jar" "$@"
EOS
  chmod +x "$TH/apktool/apktool"
}
install_ghidra() {
  if [ "$OS" = Darwin ]; then
    local major; major="$(sw_vers -productVersion | cut -d. -f1)"
    if [ "$ARCH" != arm64 ] || [ "$major" -lt 26 ]; then echo "※ 자동 설치되는 Ghidra(맥용 디컴파일러 포함 빌드)는 Apple Silicon + macOS 26 이상용입니다. 이 환경에서는 건너뜁니다."; return 1; fi
    local f="$TH/_dl/ghidra-12.1.4.arm64_tahoe.bottle.tar.gz"
    fetch "$GHIDRA_MAC_URL" "$GHIDRA_MAC_SHA" "$f" "Authorization: Bearer QQ==" || return 1
    rm -rf "$TH/ghidra.tmp"; mkdir -p "$TH/ghidra.tmp"; tar -xzf "$f" -C "$TH/ghidra.tmp" || return 1
    rm -rf "$TH/ghidra"; mv "$TH/ghidra.tmp/ghidra/12.1.4/libexec" "$TH/ghidra"; rm -rf "$TH/ghidra.tmp"
  else
    local f="$TH/_dl/ghidra_12.1.4_PUBLIC.zip"
    fetch "$GHIDRA_LINUX_URL" "$GHIDRA_LINUX_SHA" "$f" || return 1
    rm -rf "$TH/ghidra.tmp"; mkdir -p "$TH/ghidra.tmp"; unzip -q "$f" -d "$TH/ghidra.tmp" || return 1
    rm -rf "$TH/ghidra"; mv "$TH/ghidra.tmp"/ghidra_12.1.4_PUBLIC "$TH/ghidra"; rm -rf "$TH/ghidra.tmp"
  fi
  [ -x "$TH/ghidra/support/analyzeHeadless" ] || { echo "Ghidra 설치 확인 실패"; return 1; }
}
install_reareg() {
  have claude || { echo "Claude Code(claude)가 없어 등록하지 못했습니다."; return 1; }
  local rea j g jar n; rea="$(find_rea_bin)"; j="$(find_jdk)"; g="$(find_ghidra)"; jar="$(find_jadxjar)"; n="$(find_node)"
  [ -n "$rea" ] && [ -n "$j" ] && [ -n "$jar" ] || { echo "REA·JDK·JADX 어댑터 중 빠진 것이 있어 등록을 건너뜁니다."; return 1; }
  echo "  Claude Code 설정에 rea MCP 서버와 REA 스킬을 등록합니다."
  JAVA_HOME="$(java_home_of "$j")" GHIDRA_INSTALL_DIR="$g" REA_JADX_MCP_JAR="$jar" PATH="$(dirname "$n"):$PATH" "$rea" setup --client claude_code --yes
}
install_buildtools() {
  local sm; sm="$(find_sdkmanager)"
  [ -n "$sm" ] || { echo "sdkmanager 를 찾지 못해 build-tools 를 설치하지 못했습니다."; return 1; }
  local j; j="$(find_jdk)"; [ -n "$j" ] || { echo "JDK 가 없어 build-tools 를 설치하지 못했습니다."; return 1; }
  export JAVA_HOME="$(java_home_of "$j")"; mkdir -p "$SDK"
  if [ "$ACCEPT_LIC" = 1 ]; then yes | "$sm" --sdk_root="$SDK" --licenses >/dev/null 2>&1
  else echo "※ Android SDK 라이선스에 동의해야 설치됩니다. 내용을 읽어 본 뒤 --accept-android-licenses 를 붙이거나 직접 'sdkmanager --licenses' 를 실행하세요."; fi
  "$sm" --sdk_root="$SDK" "build-tools;$BUILD_TOOLS_VERSION"
}
install_item() {
  case "$1" in   # 사용자 범위로 직접 설치하는 항목 (반환값을 그대로 돌려줌)
    node) install_node; return $? ;; rea) install_rea; return $? ;; jadxjar) install_jadxjar; return $? ;;
    apktool) install_apktool; return $? ;; ghidra) install_ghidra; return $? ;;
    reareg) install_reareg; return $? ;; buildtools) install_buildtools; return $? ;;
  esac
  if [ "$APT" = 1 ]; then
    case "$1" in
      clt) apt_install llvm ;; python) apt_install python3 ;; adb) apt_install android-tools-adb ;;
      binutils) apt_install binutils ;; unzip) apt_install unzip ;; imagemagick) apt_install imagemagick ;;
      fonts) apt_install fonts-noto-cjk ;; jdk) apt_install openjdk-21-jdk-headless ;; jadxcli) apt_install jadx ;;
      drawio) echo "※ draw.io 데스크톱은 apt 로 깔 수 없습니다. https://github.com/jgraph/drawio-desktop/releases 에서 .deb 를 받아 'sudo apt install ./파일.deb' 로 설치하세요."; return 1 ;;
      chrome) echo "※ Chrome 은 apt 로 깔 수 없습니다. https://www.google.com/chrome/ 의 .deb 를 설치하거나 'sudo snap install chromium' 을 쓰세요."; return 1 ;;
      cmdtools) echo "※ Android 명령줄 도구는 https://developer.android.com/studio#command-line-tools-only 에서 받아 $SDK/cmdline-tools/latest/ 에 풀어 주세요(라이선스 동의 필요). 그 뒤 이 스크립트를 다시 실행하면 build-tools 를 설치합니다."; return 1 ;;
    esac
  else
    case "$1" in
      clt) echo "→ Xcode Command Line Tools 설치 창을 엽니다(설치는 창에서 직접 진행)"; xcode-select --install ;;
      python) brew_do install python@3.13 ;; adb) brew_do install --cask android-platform-tools ;;
      chrome) brew_do install --cask google-chrome ;; drawio) brew_do install --cask drawio ;;
      jdk) brew_do install --cask temurin@21 ;; jadxcli) brew_do install jadx ;;
      cmdtools) brew_do install --cask android-commandlinetools ;;
    esac
  fi
}

FAIL=0
if [ "$INSTALL" = 1 ] && [ "${#TODO[@]}" -gt 0 ]; then
  ORDER=(clt python adb binutils unzip imagemagick fonts jdk node chrome drawio cmdtools jadxcli apktool jadxjar ghidra rea reareg buildtools)
  PLAN=()
  for k in "${ORDER[@]}"; do
    want "$k" || continue
    [ -n "$ONLY" ] && ! printf ',%s,' "$ONLY" | grep -q ",$k," && continue
    PLAN+=("$k")
  done
  echo; echo "설치 계획: ${PLAN[*]}"
  echo "  사용자 범위($TH): node rea ghidra jadxjar apktool / 시스템($( [ "$APT" = 1 ] && echo 'apt, sudo 필요' || echo 'Homebrew')): 나머지"
  want reareg && [ "$NOREG" = 0 ] && echo "  ※ reareg: Claude Code 설정에 rea MCP 서버와 REA 스킬이 추가됩니다."
  [ "${#PLAN[@]}" -eq 0 ] && { echo "계획이 비어 있습니다."; exit 0; }
  if [ "$YES" != 1 ]; then
    read -r -p "이대로 설치할까요? [y/N] " ans
    case "$ans" in y|Y|yes) ;; *) echo "취소했습니다."; exit 0 ;; esac
  fi
  [ "$APT" = 1 ] && { echo "(apt 패키지 목록 갱신)"; sudo apt-get update -qq; }
  for k in "${PLAN[@]}"; do
    echo "---- 설치: $k"
    install_item "$k" || { echo "!! $k 설치 실패 또는 건너뜀"; FAIL=1; }
  done
  rm -rf "$TH/_dl" 2>/dev/null
  echo; echo "== 설치 후 다시 점검 =="
  exec "$0" $([ "$EXTRAS" = 1 ] && echo --extras) $([ "$NOREG" = 1 ] && echo --no-register)
elif [ "$INSTALL" = 0 ] && [ "${#TODO[@]}" -gt 0 ]; then
  echo "설치하려면: $0 --install   (확인 없이: --install --yes)"
fi

if [ "$SKILL" = 1 ]; then
  SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"; DEST="$HOME/.claude/skills/app-flow-analysis"
  if [ -e "$DEST" ] && [ "$FORCE_SKILL" != 1 ]; then echo "스킬이 이미 있습니다: $DEST (덮어쓰려면 --force-skill)"
  else mkdir -p "$HOME/.claude/skills"; rm -rf "$DEST"; cp -R "$SKILL_SRC" "$DEST" && echo "스킬을 설치했습니다: $DEST (새 Claude Code 세션부터 적용)"; fi
fi
exit $FAIL
