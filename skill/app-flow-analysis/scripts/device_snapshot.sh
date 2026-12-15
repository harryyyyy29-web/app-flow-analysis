#!/usr/bin/env bash
# 실기기 상태 스냅샷 (읽기 전용: dumpsys / content query / logcat 덤프만, 기기 설정 변경 없음)
#
# 사용: SERIAL=<시리얼> bash device_snapshot.sh <라벨> ["<logcat grep 패턴>"]
#   환경변수
#     SERIAL     adb 시리얼 (기기 1대면 생략 가능)
#     OUT_DIR    결과 상위 폴더 (기본 ./runtime_logs)
#     PREFS_URI  앱이 공개한 설정 ContentProvider URI (선택, 예: content://com.example.preferences)
#     PREF_KEYS  위 URI 뒤에 붙일 키 목록, 공백 구분 (선택)
# 결과: $OUT_DIR/<시각>_<라벨>/ 아래 dumpsys별 파일 + logcat + SUMMARY.txt
# 주의: logcat·dumpsys에는 계정·기기 정보가 섞일 수 있음 → 공유·커밋 전에 확인
set -u
SERIAL=${SERIAL:-$(adb devices | awk 'NR>1 && $2=="device"{print $1}' | head -1)}
LABEL=${1:-snapshot}
PATTERN=${2:-"camera|audio|focus|bluetooth|virtual|projection|hotword"}
OUT=${OUT_DIR:-./runtime_logs}/$(date +%Y%m%d_%H%M%S)_$LABEL
mkdir -p "$OUT"
A=(adb -s "$SERIAL")
for svc in audio media.audio_policy media.camera virtualdevice "activity activities" display bluetooth_manager connectivity wifi; do
  f=$(echo "$svc" | tr ' .' '__')
  "${A[@]}" shell dumpsys $svc > "$OUT/$f.txt" 2>&1
done
if [ -n "${PREFS_URI:-}" ]; then
  for k in ${PREF_KEYS:-}; do
    printf "%s = " "$k" >> "$OUT/prefs.txt"
    "${A[@]}" shell content query --uri "$PREFS_URI/$k" >> "$OUT/prefs.txt" 2>&1
  done
fi
"${A[@]}" logcat -d -v threadtime > "$OUT/logcat_full.txt" 2>&1
grep -iE "$PATTERN" "$OUT/logcat_full.txt" > "$OUT/logcat_filtered.txt"
{
  echo "### 지금 재생 중인 소리 (state:started) — deviceIds 번호의 타입은 media_audio_policy.txt"
  grep "AudioPlaybackConfiguration" "$OUT/audio.txt" | grep "state:started" | sed -E 's/ FormatInfo.*//' | head -15
  echo; echo "### 통화 장치";      grep -i "communication device" "$OUT/audio.txt" | head -5
  echo; echo "### 오디오 포커스";  grep -iA12 "Audio Focus stack" "$OUT/audio.txt" | head -20
  echo; echo "### 가상 기기";      grep -iE "VirtualDevice|display|camera" "$OUT/virtualdevice.txt" | head -30
  echo; echo "### 열린 카메라";    grep -iE "Camera ID|Client|open|PID" "$OUT/media_camera.txt" | head -30
  echo; echo "### 디스플레이";     grep -iE "mDisplayId|Display " "$OUT/display.txt" | head -15
  [ -f "$OUT/prefs.txt" ] && { echo; echo "### 앱 설정값"; cat "$OUT/prefs.txt"; }
} > "$OUT/SUMMARY.txt"
echo "saved: $OUT"
