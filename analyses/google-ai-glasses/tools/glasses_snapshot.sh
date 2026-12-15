#!/usr/bin/env bash
# 안경 연동 확인용 상태 스냅샷 (읽기 전용: dumpsys / content query / logcat 덤프만 실행, 기기 설정 변경 없음)
# 사용법: SERIAL=<adb 시리얼> bash glasses_snapshot.sh <라벨>   예) SERIAL=XXXX bash glasses_snapshot.sh q3_gemini_answer
#         (기기가 1대면 SERIAL 생략 가능)  결과: $OUT_DIR(기본 ./runtime_logs)/<시각>_<라벨>/
# 주의: logcat·dumpsys에는 계정·기기 정보가 섞일 수 있음 → 저장소에 올리기 전에 확인
set -u
SERIAL=${SERIAL:-$(adb devices | awk 'NR>1 && $2=="device"{print $1}' | head -1)}
LABEL=${1:-snapshot}
OUT=${OUT_DIR:-./runtime_logs}/$(date +%Y%m%d_%H%M%S)_$LABEL
mkdir -p "$OUT"
A=(adb -s "$SERIAL")

"${A[@]}" shell dumpsys audio                         > "$OUT/audio.txt"          2>&1
"${A[@]}" shell dumpsys media.audio_policy            > "$OUT/audio_policy.txt"   2>&1
"${A[@]}" shell dumpsys media.camera                  > "$OUT/media_camera.txt"   2>&1
"${A[@]}" shell dumpsys virtualdevice                 > "$OUT/virtualdevice.txt"  2>&1
"${A[@]}" shell dumpsys activity activities           > "$OUT/activities.txt"     2>&1
"${A[@]}" shell dumpsys display                       > "$OUT/display.txt"        2>&1
"${A[@]}" shell dumpsys bluetooth_manager             > "$OUT/bluetooth.txt"      2>&1
"${A[@]}" shell dumpsys connectivity                  > "$OUT/connectivity.txt"   2>&1
"${A[@]}" shell dumpsys wifi                          > "$OUT/wifi.txt"           2>&1

for k in pref_last_connected_device_type pref_last_known_glasses_product_name pref_streaming_mode \
         pref_agent_launch_mode pref_use_protocol_v1_audio_playback pref_audio_playback_encoding_mime \
         pref_transport_audio_type_over_bluetooth pref_transport_default_bluetooth_endpoint \
         pref_enable_glasses_audio_routing_on_play_or_answer; do
  printf "%s = " "$k" >> "$OUT/glasses_prefs.txt"
  "${A[@]}" shell content query --uri "content://com.google.android.glasses.core.preferences/$k" >> "$OUT/glasses_prefs.txt" 2>&1
done

"${A[@]}" logcat -d -v time                           > "$OUT/logcat_full.txt"    2>&1
grep -iE "glass|projection|hotword|bixby|camera|PlaybackStreamer|HostPlayback|AudioPolicy|CameraArbiter|focus|robin" \
  "$OUT/logcat_full.txt" > "$OUT/logcat_filtered.txt"

# 핵심 줄만 요약
{
  echo "### 지금 재생 중인 소리 (state:started) — deviceIds 번호는 audio_policy.txt의 장치 목록에서 타입 확인"
  grep "AudioPlaybackConfiguration" "$OUT/audio.txt" | grep "state:started" | sed -E 's/ FormatInfo.*//' | head -15
  echo; echo "### 연결된 출력 장치 (타입 · id)"
  grep -iE "TYPE_BLUETOOTH|BLUETOOTH_SCO|BLUETOOTH_A2DP|BLE_|REMOTE_SUBMIX|- id:|Device [0-9]+:" "$OUT/audio_policy.txt" | head -25
  echo; echo "### 통화 장치"; grep -i "communication device" "$OUT/audio.txt" | head -5
  echo; echo "### 오디오 포커스"; grep -iA12 "Audio Focus stack" "$OUT/audio.txt" | head -20
  echo; echo "### 가상 기기"; grep -iE "ProjectionDevice|VirtualDevice|display|camera" "$OUT/virtualdevice.txt" | head -30
  echo; echo "### 열린 카메라"; grep -iE "Camera ID|Client|open|PID" "$OUT/media_camera.txt" | head -30
  echo; echo "### 디스플레이"; grep -iE "ProjectionDisplay|mDisplayId|Display " "$OUT/display.txt" | head -15
  echo; echo "### 안경 설정"; cat "$OUT/glasses_prefs.txt"
} > "$OUT/SUMMARY.txt"
echo "saved: $OUT"
