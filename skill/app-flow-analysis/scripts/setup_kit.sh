#!/bin/bash
# app-flow-analysis 분석 키트 설치 (휴대용, 관리자 권한 불필요)
#
# 이번까지의 정적 분석(Meta AI, Google AI 안경)에 실제로 쓴 도구를 버전·체크섬을 고정해 한 폴더에 받는다.
# - 기본 위치: ~/app-flow-kit  (KIT_DIR 로 바꿈). ~/.zshrc, 기존 Node·JDK·환경 변수를 건드리지 않는다.
# - 두 번 실행해도 안전하다. 받은 파일은 체크섬이 맞으면 다시 받지 않는다.
# - 다른 곳에 이미 받아 둔 파일이 있으면 KIT_DOWNLOAD_CACHE=<폴더> 로 재사용(체크섬 맞을 때만).
# - macOS(arm64/x86_64), Linux(x86_64/arm64). bash 3.2 호환. curl, tar, unzip, shasum|sha256sum 만 사용.
# 버전·체크섬 출처: REA 강의 설치 스크립트(2026-11-19 확인) + nodejs.org SHASUMS256, Adoptium .sha256.txt,
#                  Google repository2-3.xml (Linux 항목, 2026-12-15 확인)
#
# 사용: bash setup_kit.sh [--yes] [--accept-android-licenses] [--with-ghidra] [--client=codex|claude_code|both] [--no-rea-register] [--plan]
#   --yes                       확인 없이 진행
#   --accept-android-licenses   Android SDK 라이선스에 동의(직접 읽어 본 뒤). 없으면 실행 중에 묻는다
#   --with-ghidra               Ghidra 12.1.4 도 설치(네이티브 .so 깊은 분석용. macOS 는 Apple Silicon + macOS 26 이상, Linux 는 공식 배포본)
#   --client=<codex|claude_code|both>  REA 를 MCP 로 등록할 AI 도구. 생략하면 설치된 것(codex, claude)을 모두
#   --no-rea-register           REA MCP 등록 단계를 건너뜀
#   --plan                      무엇을 받을지 보여 주기만 함
# 설치 후: source ~/app-flow-kit/env.sh  (그 창에서만 키트 도구가 잡힘)

main() {
  local YES=0 LIC=0 GHIDRA_ON=0 NO_REG=0 PLAN=0 CLIENT_OPT= a
  for a in "$@"; do
    case "$a" in
      --yes) YES=1 ;; --accept-android-licenses) LIC=1 ;; --with-ghidra) GHIDRA_ON=1 ;;
      --no-rea-register|--no-register) NO_REG=1 ;; --plan) PLAN=1 ;;
      --client=*) CLIENT_OPT=${a#--client=} ;;
      -h|--help) sed -n '2,22p' "$0"; return 0 ;;
      *) echo "모르는 옵션: $a (도움말: -h)"; return 2 ;;
    esac
  done

  # ---------------- 고정 버전과 체크섬 ----------------
  local OS ARCH; OS=$(uname); ARCH=$(uname -m)
  [ "$OS" = Darwin ] && [ "$(sysctl -n sysctl.proc_translated 2>/dev/null)" = 1 ] && ARCH=arm64
  [ "$ARCH" = aarch64 ] && ARCH=arm64
  local NODE_URL NODE_SHA JDK_URL JDK_SHA CMD_URL CMD_SHA1 JHOME_SUB
  local NV=v26.13.0 JV='jdk-21.0.13%2B9' JF=21.0.13_9
  case "$OS/$ARCH" in
    Darwin/arm64)
      NODE_URL=https://nodejs.org/dist/$NV/node-$NV-darwin-arm64.tar.gz
      NODE_SHA=d38bd5e5a2ddce6bbb5ce45e46e208337da4d51fffe611e567fd32073d6439f6
      JDK_URL=https://github.com/adoptium/temurin21-binaries/releases/download/$JV/OpenJDK21U-jdk_aarch64_mac_hotspot_$JF.tar.gz
      JDK_SHA=bf036b35b071bfb2f54f2c0af8ee8d88afa95ee6eb3dce02c0f94cfc2524d04a
      CMD_URL=https://dl.google.com/android/repository/commandlinetools-mac_arm64-16111833_latest.zip
      CMD_SHA1=ad03dc49bfacfd52c110b14104ea548b8a07e830
      JHOME_SUB=Contents/Home ;;
    Darwin/x86_64)
      NODE_URL=https://nodejs.org/dist/$NV/node-$NV-darwin-x64.tar.gz
      NODE_SHA=525c9b29bb0263d687de60a4cec0e2a6db876a8eb032369e5795eca71e7c358e
      JDK_URL=https://github.com/adoptium/temurin21-binaries/releases/download/$JV/OpenJDK21U-jdk_x64_mac_hotspot_$JF.tar.gz
      JDK_SHA=9aa1d1c17ae5467a022679e7e0af5c00797d94ac462ed1a46f4db07a8a34a6dd
      CMD_URL=https://dl.google.com/android/repository/commandlinetools-mac_x86_64-16111833_latest.zip
      CMD_SHA1=112cf9618794a997ff273537d55bee02c22abffe
      JHOME_SUB=Contents/Home ;;
    Linux/x86_64)
      NODE_URL=https://nodejs.org/dist/$NV/node-$NV-linux-x64.tar.gz
      NODE_SHA=5848553868b402d3fabb5b09270649977780a390f832155721025a08b5104455
      JDK_URL=https://github.com/adoptium/temurin21-binaries/releases/download/$JV/OpenJDK21U-jdk_x64_linux_hotspot_$JF.tar.gz
      JDK_SHA=d7f5d5cf865a2902b70ff549b97586a7d3f234e016f041ab447ea740c7d66d1c
      CMD_URL=https://dl.google.com/android/repository/commandlinetools-linux-16111833_latest.zip
      CMD_SHA1=e025545c62a8e64c7559119566a569fb1dec5f60
      JHOME_SUB= ;;
    Linux/arm64)
      NODE_URL=https://nodejs.org/dist/$NV/node-$NV-linux-arm64.tar.gz
      NODE_SHA=439e9c438acdf6a6ffe47418da709153d66c4bed812e30a473faacb107dd2791
      JDK_URL=https://github.com/adoptium/temurin21-binaries/releases/download/$JV/OpenJDK21U-jdk_aarch64_linux_hotspot_$JF.tar.gz
      JDK_SHA=e3522e707fc7dbe2a72c30746b1e7068301a0213ecd213d4491f35a14eb55578
      CMD_URL=https://dl.google.com/android/repository/commandlinetools-linux-16111833_latest.zip
      CMD_SHA1=e025545c62a8e64c7559119566a569fb1dec5f60
      JHOME_SUB=
      echo "※ Linux arm64: Google 이 배포하는 platform-tools/build-tools 는 x86_64 용이라 adb·dexdump 가 동작하지 않을 수 있습니다(apt 의 adb 를 대신 쓰세요)." ;;
    *) echo "지원하지 않는 환경: $OS/$ARCH"; return 1 ;;
  esac
  local JADX_URL=https://github.com/1013503897/jadx-headless-mcp/releases/download/v0.7.1/jadx-headless-mcp-0.7.1-all.jar
  local JADX_SHA=6e5eacf500b64292bfb73c49797c1958f6ee44646e43e868039ae7feb573ff75
  local APKTOOL_URL=https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar
  local APKTOOL_SHA=dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423
  # Ghidra: Homebrew 가 빌드한 12.1.4 병(Apple Silicon, macOS 26 이상용). REA 는 12.1.x 만 받는다
  local GHIDRA_URL=https://ghcr.io/v2/homebrew/core/ghidra/blobs/sha256:d2a6222389d18d32d48e55079407c1d877d90f86d692911b0399a6ff5e440a9a
  local GHIDRA_SHA=d2a6222389d18d32d48e55079407c1d877d90f86d692911b0399a6ff5e440a9a
  local GHIDRA_LINUX_URL=https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.1.4_build/ghidra_12.1.4_PUBLIC_20260921.zip
  local GHIDRA_LINUX_SHA=ddac49f903da9d5bac833e5cc79395098b9c33cfd3279be5f31bd00387d2d4db
  local REA_VERSION=6.8.0 BTV=36.1.0

  # ---------------- 경로 ----------------
  local KIT="${KIT_DIR:-$HOME/app-flow-kit}"
  local DL="${KIT_DOWNLOAD_CACHE:-$KIT/_downloads}" LOG="$KIT/setup-log.txt"
  local JDK="$KIT/jdk" SDK="$KIT/android-sdk"
  local JHOME="$JDK${JHOME_SUB:+/$JHOME_SUB}"
  local BT="$SDK/build-tools/$BTV" SDKMGR="$SDK/cmdline-tools/latest/bin/sdkmanager"
  local JADX_JAR="$KIT/jadx/jadx-headless-mcp-0.7.1-all.jar" GHIDRA="$KIT/ghidra"
  local HERE; HERE=$(cd "$(dirname "$0")" && pwd)
  local MAJOR_OS=0; [ "$OS" = Darwin ] && MAJOR_OS=$(sw_vers -productVersion | cut -d. -f1)

  echo "== app-flow-analysis 분석 키트 =="
  echo "위치: $KIT   (환경: $OS/$ARCH)"
  echo "받을 것 (이미 있으면 건너뜀):"
  echo "  JDK 21.0.13 (Temurin)          jadx·apktool·sdkmanager 실행"
  echo "  Android cmdline-tools → platform-tools(adb) + build-tools $BTV(dexdump)"
  echo "  jadx-headless-mcp 0.7.1 jar    JadxDump 디컴파일 엔진 + REA Android 분석 엔진"
  echo "  apktool 3.0.3                  리소스·매니페스트 디코딩"
  echo "  Node.js ${NV#v} + REA $REA_VERSION      리버스 엔지니어링 MCP (rea-agents)"
  echo "  jadx-dex (JadxDump 래퍼)       dex 하나씩 headless 디컴파일"
  if [ "$GHIDRA_ON" = 1 ]; then echo "  Ghidra 12.1.4                  네이티브(.so) 디컴파일 (약 440 MB)"; fi
  local CLIENTS="" c
  case "$CLIENT_OPT" in
    codex|claude_code) CLIENTS=$CLIENT_OPT ;; both) CLIENTS="codex claude_code" ;;
    "") command -v codex >/dev/null && CLIENTS="codex"; command -v claude >/dev/null && CLIENTS="$CLIENTS claude_code" ;;
    *) echo "--client 는 codex, claude_code, both 중 하나"; return 2 ;;
  esac
  if [ "$NO_REG" = 0 ]; then
    if [ -n "${CLIENTS// /}" ]; then echo "  + REA 를 MCP 로 등록:$(for c in $CLIENTS; do printf ' %s' "$c"; done)  (rea setup --client …)"
    else echo "  + REA MCP 등록: codex/claude 명령이 없어 건너뜀 (설치 후 다시 실행하거나 --client= 지정)"; fi
  fi
  echo "용량: 약 1 GB (Ghidra 포함 시 약 1.5 GB)"
  [ "$PLAN" = 1 ] && return 0
  if [ "$YES" != 1 ]; then
    printf "진행할까요? [y/N] "; read -r a; case "$a" in y|Y|yes) ;; *) echo "취소했습니다."; return 0 ;; esac
  fi
  if [ "$LIC" != 1 ]; then
    echo "Android SDK 를 받으려면 Google 의 Android SDK 라이선스에 동의해야 합니다."
    echo "(내용: https://developer.android.com/studio/terms  — 설치 중 sdkmanager --licenses 로도 볼 수 있음)"
    if [ "$YES" = 1 ]; then echo "--yes 만으로는 동의하지 않습니다. --accept-android-licenses 를 붙여 다시 실행하세요."; return 1; fi
    printf "라이선스에 동의합니까? [y/N] "; read -r a; case "$a" in y|Y|yes) LIC=1 ;; *) echo "동의하지 않아 중단합니다."; return 1 ;; esac
  fi

  mkdir -p "$KIT" "$DL" || return 1
  local T0; T0=$(date +%s)
  say() { local l; l="$(date +%H:%M:%S) $*"; echo "$l"; echo "$l" >> "$LOG"; }
  die() { say "실패: $*"; say "기록: $LOG"; exit 1; }
  sum256() { if command -v shasum >/dev/null; then shasum -a 256 "$1" | cut -d' ' -f1; else sha256sum "$1" | cut -d' ' -f1; fi; }
  sum1() { if command -v shasum >/dev/null; then shasum -a 1 "$1" | cut -d' ' -f1; else sha1sum "$1" | cut -d' ' -f1; fi; }
  fsize() { stat -f %z "$1" 2>/dev/null || stat -c %s "$1"; }
  fetch() { # url 알고리즘(256|1) 체크섬 [저장이름] [curl 헤더]  → GOT
    local url="$1" algo="$2" want="$3" name dest got
    name=${4:-$(basename "$url" | sed 's/%2B/+/g')}; dest="$DL/$name"
    if [ -f "$dest" ]; then
      if [ "$algo" = 1 ]; then got=$(sum1 "$dest"); else got=$(sum256 "$dest"); fi
      if [ "$got" = "$want" ]; then say "  이미 받음: $name"; GOT="$dest"; return 0; fi
    fi
    say "  내려받는 중: $name"
    if [ -n "${5:-}" ]; then curl -fL --retry 3 --connect-timeout 20 -H "$5" -o "$dest.part" "$url" 2>>"$LOG" || die "$name 내려받기"
    else curl -fL --retry 3 --connect-timeout 20 -o "$dest.part" "$url" 2>>"$LOG" || die "$name 내려받기"; fi
    if [ "$algo" = 1 ]; then got=$(sum1 "$dest.part"); else got=$(sum256 "$dest.part"); fi
    if [ "$got" != "$want" ]; then rm -f "$dest.part"; die "$name 체크섬 불일치: $got"; fi
    mv -f "$dest.part" "$dest"; GOT="$dest"; say "  받음 $(($(fsize "$dest") / 1048576)) MB"
  }
  untar_strip() { rm -rf "$2.tmp"; mkdir -p "$2.tmp"; tar -xzf "$1" -C "$2.tmp" --strip-components 1 || die "압축 풀기 $1"; rm -rf "$2"; mv "$2.tmp" "$2"; }
  step() { STEP_T=$(date +%s); say "[$1] 시작"; }
  done_step() { say "[$1] 끝 ($(($(date +%s) - STEP_T))초)"; }

  export JAVA_HOME="$JHOME" ANDROID_HOME="$SDK" REA_JADX_MCP_JAR="$JADX_JAR" REA_APKTOOL_COMMAND="$KIT/apktool/apktool"
  export PATH="$KIT/bin:$KIT/node/bin:$KIT/npm/bin:$JAVA_HOME/bin:$KIT/apktool:$SDK/platform-tools:$BT:$SDK/cmdline-tools/latest/bin:$PATH"

  step 'JDK 21'
  if [ -x "$JAVA_HOME/bin/javac" ]; then say '  이미 있음'; else fetch "$JDK_URL" 256 "$JDK_SHA"; untar_strip "$GOT" "$JDK"; fi
  [ -x "$JAVA_HOME/bin/javac" ] || die "JDK 가 없다: $JAVA_HOME"
  done_step 'JDK 21'

  step 'Android cmdline-tools'
  if [ -x "$SDKMGR" ]; then say '  이미 있음'; else
    fetch "$CMD_URL" 1 "$CMD_SHA1"
    rm -rf "$SDK/cmdline-tools/_tmp"; mkdir -p "$SDK/cmdline-tools/_tmp"
    unzip -q "$GOT" -d "$SDK/cmdline-tools/_tmp" || die 'cmdline-tools 압축 풀기'
    rm -rf "$SDK/cmdline-tools/latest"; mv "$SDK/cmdline-tools/_tmp/cmdline-tools" "$SDK/cmdline-tools/latest"; rm -rf "$SDK/cmdline-tools/_tmp"
  fi
  [ "$LIC" = 1 ] && { yes 2>/dev/null | "$SDKMGR" "--sdk_root=$SDK" --licenses >/dev/null 2>&1; }
  done_step 'Android cmdline-tools'

  step 'platform-tools(adb), build-tools(dexdump)'
  if [ -x "$SDK/platform-tools/adb" ] && [ -x "$BT/dexdump" ]; then say '  이미 있음'; else
    "$SDKMGR" "--sdk_root=$SDK" platform-tools "build-tools;$BTV" > "$KIT/sdkmanager-log.txt" 2>&1
    [ -x "$BT/dexdump" ] || die "sdkmanager 실패. $KIT/sdkmanager-log.txt 확인"
  fi
  done_step 'platform-tools(adb), build-tools(dexdump)'

  step 'Node.js'
  if [ -x "$KIT/node/bin/node" ]; then say '  이미 있음'; else fetch "$NODE_URL" 256 "$NODE_SHA"; untar_strip "$GOT" "$KIT/node"; fi
  done_step 'Node.js'

  step 'jadx-headless-mcp (jadx 엔진)'
  fetch "$JADX_URL" 256 "$JADX_SHA"; mkdir -p "$(dirname "$JADX_JAR")"; cp -f "$GOT" "$JADX_JAR"
  done_step 'jadx-headless-mcp (jadx 엔진)'

  step 'apktool'
  fetch "$APKTOOL_URL" 256 "$APKTOOL_SHA"; mkdir -p "$KIT/apktool"; cp -f "$GOT" "$KIT/apktool/apktool.jar"
  cat > "$KIT/apktool/apktool" <<EOS
#!/bin/bash
# 키트의 java 로 apktool.jar 를 실행한다
exec "$JHOME/bin/java" -jar "$KIT/apktool/apktool.jar" "\$@"
EOS
  chmod +x "$KIT/apktool/apktool"
  done_step 'apktool'

  step 'jadx-dex (JadxDump)'
  mkdir -p "$KIT/tools" "$KIT/bin"
  cp -f "$HERE/JadxDump.java" "$KIT/tools/JadxDump.java" || die "JadxDump.java 가 스크립트 옆에 없다"
  "$JAVA_HOME/bin/javac" -cp "$JADX_JAR" -d "$KIT/tools" "$KIT/tools/JadxDump.java" 2>>"$LOG" || die 'JadxDump 컴파일'
  cat > "$KIT/bin/jadx-dex" <<EOS
#!/bin/bash
# dex(또는 apk) 하나를 jadx 로 headless 디컴파일한다. 큰 앱은 dex 를 하나씩.
# 사용: jadx-dex <입력.dex|apk> <출력폴더> [스레드=4]     메모리: JADX_XMX=6g jadx-dex ...
[ \$# -ge 2 ] || { echo "사용: jadx-dex <입력> <출력폴더> [스레드]"; exit 2; }
in=\$(cd "\$(dirname "\$1")" && pwd)/\$(basename "\$1"); out=\$(mkdir -p "\$2" && cd "\$2" && pwd)
exec "$JHOME/bin/java" -Xmx\${JADX_XMX:-4g} -cp "$JADX_JAR:$KIT/tools" JadxDump "\$in" "\$out" "\${3:-4}"
EOS
  chmod +x "$KIT/bin/jadx-dex"
  done_step 'jadx-dex (JadxDump)'

  step "REA $REA_VERSION"
  if [ "$("$KIT/npm/bin/rea" --version 2>/dev/null)" = "$REA_VERSION" ]; then say '  이미 있음'; else
    "$KIT/node/bin/npm" install -g --prefix "$KIT/npm" --cache "$KIT/npm-cache" --ignore-scripts --omit=optional --no-audit --no-fund "rea-agents@$REA_VERSION" >> "$LOG" 2>&1 || die 'REA 설치'
  fi
  done_step "REA $REA_VERSION"

  if [ "$GHIDRA_ON" = 1 ]; then
    step 'Ghidra 12.1.4'
    if [ -x "$GHIDRA/support/analyzeHeadless" ]; then say '  이미 있음'
    elif [ "$OS" = Linux ]; then
      fetch "$GHIDRA_LINUX_URL" 256 "$GHIDRA_LINUX_SHA" ghidra_12.1.4_PUBLIC.zip
      rm -rf "$GHIDRA.tmp"; mkdir -p "$GHIDRA.tmp"; unzip -q "$GOT" -d "$GHIDRA.tmp" || die 'Ghidra 압축 풀기'
      rm -rf "$GHIDRA"; mv "$GHIDRA.tmp/ghidra_12.1.4_PUBLIC" "$GHIDRA"; rm -rf "$GHIDRA.tmp"
    elif [ "$ARCH" != arm64 ] || [ "$MAJOR_OS" -lt 26 ]; then
      say "  건너뜀: 고정된 맥용 Ghidra 병은 Apple Silicon + macOS 26 이상용입니다. Ghidra 12.1.x 를 직접 설치하고 GHIDRA_INSTALL_DIR 를 지정하세요."
    else
      fetch "$GHIDRA_URL" 256 "$GHIDRA_SHA" ghidra-12.1.4.arm64_tahoe.bottle.tar.gz 'Authorization: Bearer QQ=='
      rm -rf "$GHIDRA.tmp"; mkdir -p "$GHIDRA.tmp"; tar -xzf "$GOT" -C "$GHIDRA.tmp" || die 'Ghidra 압축 풀기'
      rm -rf "$GHIDRA"; mv "$GHIDRA.tmp/ghidra/12.1.4/libexec" "$GHIDRA"; rm -rf "$GHIDRA.tmp"
    fi
    done_step 'Ghidra 12.1.4'
  fi
  [ -d "$GHIDRA/support" ] && export GHIDRA_INSTALL_DIR="$GHIDRA"

  # env.sh: source 하면 그 창에서만 키트 도구가 잡힌다
  {
    echo "# source 하면 이 창에서만 app-flow-analysis 키트 도구가 잡힌다. 전역 설정은 바꾸지 않는다"
    echo "export APP_FLOW_KIT=\"$KIT\""
    echo "export JAVA_HOME=\"$JHOME\""
    echo "export ANDROID_HOME=\"$SDK\""
    echo "export REA_JADX_MCP_JAR=\"$JADX_JAR\""
    echo "export REA_APKTOOL_COMMAND=\"$KIT/apktool/apktool\""
    [ -d "$GHIDRA/support" ] && echo "export GHIDRA_INSTALL_DIR=\"$GHIDRA\""
    echo "export PATH=\"$KIT/bin:$KIT/node/bin:$KIT/npm/bin:$JHOME/bin:$KIT/apktool:$SDK/platform-tools:$BT:$SDK/cmdline-tools/latest/bin:\$PATH\""
  } > "$KIT/env.sh"

  if [ "$NO_REG" = 0 ] && [ -n "${CLIENTS// /}" ]; then
    step 'REA MCP 등록'
    for c in $CLIENTS; do
      "$KIT/npm/bin/rea" setup --client "$c" --dry-run > "$KIT/rea-setup-plan-$c.txt" 2>&1
      say "  [$c] 등록 계획: $KIT/rea-setup-plan-$c.txt (그 도구의 설정 파일과 REA 스킬이 바뀝니다)"
      local go=$YES
      if [ "$YES" != 1 ]; then printf "  [$c] 이 계획대로 REA 를 등록할까요? [y/N] "; read -r a; case "$a" in y|Y|yes) go=1 ;; esac; fi
      if [ "$go" != 1 ]; then say "  [$c] 등록하지 않음"; continue; fi
      if ! "$KIT/npm/bin/rea" setup --client "$c" --yes > "$KIT/rea-setup-log-$c.txt" 2>&1; then
        say "  [$c] 경고: rea setup 실패. $KIT/rea-setup-log-$c.txt 확인"; continue; fi
      # rea setup 은 apktool 경로를 기록하지 않으므로 등록 항목의 env 에 REA_APKTOOL_COMMAND 만 추가한다(백업 후)
      "$KIT/node/bin/node" "$HERE/rea_add_apktool_env.js" "$c" "$KIT/apktool/apktool" 2>&1 | tee -a "$LOG"
      say "  [$c] 등록함. $([ "$c" = codex ] && echo Codex || echo 'Claude Code') 를 다시 열어야 적용됩니다."
    done
    done_step 'REA MCP 등록'
  fi

  say "설치 끝. 총 $((($(date +%s) - T0) / 60))분"
  echo
  echo "== 확인 =="
  printf '  %-22s %s\n' "java"     "$("$JAVA_HOME/bin/java" -version 2>&1 | head -1)"
  printf '  %-22s %s\n' "adb"      "$("$SDK/platform-tools/adb" version 2>/dev/null | head -1)"
  printf '  %-22s %s\n' "dexdump"  "$([ -x "$BT/dexdump" ] && echo "$BT/dexdump")"
  printf '  %-22s %s\n' "apktool"  "$("$KIT/apktool/apktool" --version 2>/dev/null)"
  printf '  %-22s %s\n' "jadx-dex" "$([ -x "$KIT/bin/jadx-dex" ] && [ -f "$KIT/tools/JadxDump.class" ] && echo "$KIT/bin/jadx-dex")"
  printf '  %-22s %s\n' "node"     "$("$KIT/node/bin/node" --version 2>/dev/null)"
  printf '  %-22s %s\n' "rea"      "$("$KIT/npm/bin/rea" --version 2>/dev/null)"
  echo "  REA 엔진 점검: $KIT/npm/bin/rea doctor   (source $KIT/env.sh 후)"
  echo "다음: source \"$KIT/env.sh\"   — 그 창에서 codex(또는 claude)를 실행하면 키트 도구가 잡힙니다."
  return 0
}

main "$@"
