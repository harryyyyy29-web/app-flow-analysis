# 실기기 확인표 — Google AI 안경 (Gemini · Bixby)

> 정적 분석으로 풀지 못한 것(서버 플래그 값, 실제 연결 규격, 기기 쪽 동작)을 안경을 연결해 확인하는 표입니다.
> 아래 명령은 모두 **읽기 전용**입니다. `$SERIAL`은 `adb devices`로 확인한 시리얼입니다.
> 상태 저장: `SERIAL=$SERIAL bash tools/glasses_snapshot.sh <라벨>` → `runtime_logs/<시각>_<라벨>/SUMMARY.txt`
> ⚠️ logcat·dumpsys에는 계정·기기 정보가 섞일 수 있습니다. `runtime_logs/`는 저장소에 올리기 전에 반드시 확인하세요.

## 1. 확인 순서 (권장)

1. **연결 직후**: `tools/glasses_snapshot.sh 00_connected` → 질문 5·6(기종, 가상 기기 생성)
2. **Gemini 대화**: 질문 4 → 2 → 3 → 9 (카메라 시작 시점 → 카메라 방식·가상 기기 → 소리 통로 → 업로드 형식·목소리 검사)
3. **번역**: 질문 8
4. **Bixby**: 질문 1 → 3(Bixby 부분) → 6(투명 창)
5. **음악·통화**: 질문 7
6. 마지막에 `adb -s $SERIAL bugreport ./runtime_logs/bugreport.zip`을 하나 남깁니다.

각 단계를 시작하기 전에 `adb -s $SERIAL logcat -c`로 로그를 비우면 결과 보기가 쉽습니다.
실시간으로 보고 싶으면 다른 터미널에서 이렇게 띄워 둡니다.
```
adb -s $SERIAL logcat -v time | grep -iE "glass|projection|hotword|bixby|camera|PlaybackStreamer|HostPlayback|AudioPolicy|CameraArbiter|focus"
```

---

## 2. 질문별 확인 방법

각 질문은 같은 순서로 정리했습니다: **질문 → 코드상 현재 결론 → 안경에서 할 행동 → 캡처 시점 → 판정 기준**

### Q1. Bixby는 안경 카메라를 쓰는 경로가 없는 것이 맞는가
- **현재 결론**: 없습니다. wakeup·agent 모두 안경 카메라 코드가 없고, 카메라 기능은 폰 후면 카메라(CameraX)를 씁니다.
- **행동**: 안경에서 "Hi Bixby" → "카메라 켜줘", "이거 뭐야?", "사진 찍어"를 각각 말합니다.
- **캡처**: 말한 직후 `tools/glasses_snapshot.sh q1_bixby_camera`
- **판정**
  | 관찰 | 뜻 |
  |---|---|
  | `media_camera.txt`의 열린 카메라가 폰 카메라(보통 id 0·1)이고, 클라이언트가 Bixby 계열 패키지 | 결론 맞음 |
  | 안경 촬영 표시등이 켜짐, 또는 Glasses Core 카메라 로그 | 안경 카메라 사용 → 결론 수정 |
  | "사진 찍어"에서 표시등이 켜지고 갤러리에 사진이 생김 | C 경로(ARManager). Bixby 자체 카메라와는 구분합니다. |

### Q2. Gemini는 가상 기기(Virtual Device)를 쓰는가
- **현재 결론 (코드)**: Google 앱은 카메라 연결 방식 4개 중 하나를 **서버 플래그(`glasses_ai_sdk`)로만** 고릅니다. 화면 유무나 버전은 보지 않습니다 (gsa1 `xos.java:731-753`).
  | 플래그 (기본값) | 선택 |
  |---|---|
  | 45776892 = true (기본 false) | **B 가상 카메라** (`Ma-Ar-VirtualCamera`) |
  | 위가 false이고 45845409 = true (기본 true) → 45856938 (기본 false) | false면 **A 전용 기능 v1 (DirectSdkCameraImpl) ← 기본**, true면 A 전용 기능 v2 |
  | 둘 다 false | 구형(Legacy) 방식 |
  - 그래서 **기본은 A(v1)**이고, B는 서버가 플래그를 켤 때만 씁니다. 소리는 일부 설정에서 ②일 수 있습니다.
- **행동**: "Hey Google" → Gemini Live 시작 → 앞에 있는 물건을 보며 "이거 뭐야?" → 답변을 끝까지 듣습니다.
- **캡처**: 카메라가 켜진 상태(표시등 켜짐)에서 `tools/glasses_snapshot.sh q2_gemini_camera`
- **판정**
  | 관찰 | 뜻 |
  |---|---|
  | `virtualdevice.txt`에 ProjectionDevice 없음 | B·② 불가능. A만 사용 |
  | 가상 기기는 있으나 `media_camera.txt`에 가상 카메라 열림 없음 + logcat에 `CameraArbiter`/`ICameraProjectedService`/`Projected` | **A (전용 기능)** |
  | `media_camera.txt`에 가상 기기 카메라(Projection Camera)가 Google 앱 클라이언트로 열림 | **B (가상 카메라)** |
  | 답변 중 `audio.txt`의 Google 앱 재생 장치가 `REMOTE_SUBMIX` | 소리 ② 사용 |
  | `logcat_filtered.txt`의 `Camera stream started with params width: …, height: …, frameRate: …` | 실제 카메라 해상도·초당 장수. 코드 기본값은 1024×768, 1장/초 |
  | `logcat_filtered.txt`의 `GlassesCameraConfig(requestedImageSize=…, frameRate=…)` | Google 앱이 요청한 값(서버 플래그 반영 후) |
  | logcat `takeProjectedSnapshot: calling SDK captureImage` / `Failed to prewarm camera` | A 전용 기능 **v1** (기본) |
  | logcat `Timed out waiting for the camera stream session` / `Camera device already prewarmed` / `isRecalledFrame` | A 전용 기능 **v2** |
  | logcat `Calling legacy camera startStreaming` | 구형 방식 |
  | logcat `Starting virtual camera` (태그 `Ma-Ar-VirtualCamera`) | **B 가상 카메라** |

### Q3. 답변 소리는 어떤 통로로 나가는가 (HFP / A2DP / LE Audio / ②)
- **현재 결론**
  - Gemini: "통화 장치"(communication device)가 안경 SCO면 HFP, 아니면 일반 재생(보통 A2DP). LE Audio만 있으면 미디어. 일부 설정에서는 ②.
  - Bixby: 안경 BT 주소의 SCO 장치를 출력으로 직접 지정 → HFP. SCO 장치가 없으면 일반 재생.
  - **누가 통화 장치를 안경 SCO로 만드나 (코드 추가 분석)**
    - **Glasses Core: 아무것도 안 함.** `setCommunicationDevice`, `startBluetoothSco`, `setMode`를 호출하지 않고 읽기만 합니다. 할 수 있는 건 `BluetoothAdapter.setActiveDevice`(어느 기기를 활성 A2DP/HFP 기기로 할지)뿐이고, SCO를 열지는 않습니다.
    - **Google 앱:** SCO를 여는 코드는 "일반 블루투스 헤드셋 마이크" 경로에만 있습니다. 마이크 우선순위가 AR(안경) → … → 블루투스 → 내장이라 안경이 붙어 있으면 안경 마이크가 선택되고 SCO를 열지 않습니다(추정).
    - **Bixby: 직접 SCO를 엽니다.** 블루투스 음성인식 시작(`startVoiceRecognition`) 또는 `setCommunicationDevice`를 씁니다(wakeup·agent 모두).
    - **ARManager:** 테스트 화면에만 있습니다.
    - → **Gemini 답변은 A2DP로 나갈 가능성이 큽니다.** 예외는 Bixby가 열어 둔 SCO가 아직 살아 있을 때입니다.
- **행동**: 긴 답변이 나오는 질문을 합니다(예: "오늘 날씨랑 내일 날씨 자세히 알려줘"). Gemini와 Bixby 각각.
- **캡처**: **답변 소리가 나오는 도중에** `tools/glasses_snapshot.sh q3_gemini_answer` / `q3_bixby_answer`
- **판정** (`audio.txt` / `SUMMARY.txt`)
  | 장치 타입 | 통로 |
  |---|---|
  | `BLUETOOTH_SCO` | ① HFP(통화용) |
  | `BLUETOOTH_A2DP` | ① A2DP(음악용) |
  | `BLE_HEADSET` / `BLE_SPEAKER` / `BLE_BROADCAST` | ① LE Audio |
  | `REMOTE_SUBMIX` | ② 가상 기기 소리 → gRPC |
  - "communication device" 줄이 안경 SCO인지도 적어 둡니다. 누가 통화 장치를 설정했는지 실마리가 됩니다.
  - `bluetooth.txt`: 안경이 어떤 규격(A2DP/HFP/LE Audio)으로 연결됐는지
  - 귀로 들은 느낌도 기록합니다. 전화 같은 좁은 소리면 HFP입니다.
  - `audio.txt`의 통화 장치 설정 기록(Communication route clients / setCommunicationDevice 이벤트)에서 **설정한 패키지**를 확인합니다.
  - logcat 확인 줄
    | 로그 | 뜻 |
    |---|---|
    | `ALT.OutputPolicyUtils` `selecting … as preferred`, `glassesAvailable: …` | Google 앱이 고른 답변 출력 장치 |
    | `ALT.RobinInputPolicy` `selecting AR source` (vs `selecting Bluetooth source`) | Google 앱 마이크가 안경(AR)인지. Bluetooth면 SCO를 열 수 있음 |
    | `ALT.BtScoAudioCtrl` / `ALT.BtVCAudioCtrl31` `starting sco` | Google 앱이 SCO를 엶 |
    | Bixby `startVoiceRecognition SUCCESS` / `USE CALL PATH` | Bixby가 SCO를 엶 |
    | `HostPlaybackAudioPolicy` `Set currentHfpConfigDeviceId`, `onPlaybackConfigChanged` | Glasses Core가 본 A2DP/HFP 재생 상태 |

### Q4. Gemini 카메라는 대화 시작 때 바로 켜지는가
- **현재 결론**: 코드에 "대화 시작 시 켜기"(이 폰 설정 켜짐)와 "TinyGemma 시각 질문 감지 시 켜기"가 모두 있습니다. 실제 동작은 서버 설정에 따라 달라집니다.
- **행동**
  1. "Hey Google"로 Live 시작 → **10초간 아무 말도 하지 않음** → 표시등 관찰
  2. "오늘 몇 시야?" 같은 비시각 질문 → 표시등
  3. "이거 뭐야?" → 표시등
- **캡처**: 1번 직후 `q4_live_silent`, 3번 직후 `q4_visual`
- **판정**: 1번에서 켜지면 "시작 시 켜기"가 동작하는 것이고, 3번에서야 켜지면 "시각 질문 감지 시 켜기"가 동작하는 것입니다. logcat에서 `updateShouldStartCamera`, `visual_intent`, `startCamera`를 검색합니다.

### Q5. 마이크·카메라 전송은 블루투스인지 Wi-Fi인지, 안경 기종은 무엇인지
- **현재 결론**: 기본은 블루투스 데이터 채널이고, 대역폭이 부족하면(카메라 등) Wi-Fi로 넘어갑니다. 기종 프로필(MICROXR/NANOXR 등)에 따라 마이크 경로가 다를 수 있습니다(NANOXR은 LE Audio 마이크 가능성).
- **행동**: 연결 직후 한 번, Gemini 카메라를 켠 상태에서 한 번
- **캡처**: `00_connected`, `q2_gemini_camera`의 `glasses_prefs.txt`, `wifi.txt`, `connectivity.txt`
- **판정**
  - `pref_last_connected_device_type`, `pref_last_known_glasses_product_name` → 기종
  - 카메라를 켤 때 `wifi.txt`/`connectivity.txt`에 Wi-Fi Direct/P2P/새 네트워크가 생기면 Wi-Fi로 전환된 것
  - logcat에서 `transport`, `wifi`, `p2p`, `l2cap`, `rfcomm`을 검색합니다.

### Q6. 디스플레이 없는 안경에서도 가상 기기·Bixby 투명 창이 생기는가
- **현재 결론**: 화면은 폰에 뜹니다(디스플레이 없음). 가상 기기 생성 여부는 모릅니다(`streaming_mode`=4라 생길 수 있음). Bixby 투명 창(`GlassProjectedActivity`)은 ProjectionDisplay가 없으면 띄우지 않을 것으로 봅니다.
- **행동**: 연결 직후 / Bixby 대답 중
- **캡처**: `00_connected`, `q3_bixby_answer`
- **판정**
  - `virtualdevice.txt`에 `ProjectionDevice-…`가 있는지, 있다면 디스플레이·카메라·오디오 구성
  - `display.txt`에 `ProjectionDisplay`가 있는지
  - `activities.txt`에 `GlassProjectedActivity`가 있는지, 어느 display id에 있는지
  - 가상 기기가 없으면 ②·B는 이 안경에서 쓰이지 않는다고 결론 냅니다.

### Q7. 음악 재생 중·통화 중 호출
- **현재 결론**: Gemini는 음악 중 호출되고 음악이 멈춥니다 ✔ (일시적 독점 포커스). Bixby도 같은 포커스를 요청하므로 멈출 것으로 예상합니다. 통화 중은 모릅니다.
- **행동**
  1. 폰에서 음악을 재생해 안경으로 듣기 → "Hi Bixby" → 질문 → 답변 후 음악이 다시 나오는지
  2. Gemini도 같은 방식으로 → 답변 후 재개 여부
  3. 안경으로 전화 통화 중 "Hey Google" / "Hi Bixby"
- **캡처**: 각 호출 직후 `q7_music_bixby`, `q7_music_gemini`, `q7_call`
- **판정**
  - `audio.txt`의 Audio Focus stack 또는 최근 포커스 로그: 누가 어떤 GAIN(4 = TRANSIENT_EXCLUSIVE, 3 = MAY_DUCK)을 요청했는지
  - 음악이 멈춤/작아짐/음질 저하(A2DP→HFP 전환 신호) 중 무엇이었는지
  - 통화 중: 반응 여부, 답변이 들리는지, 상대방에게 AI 목소리가 들리는지
- **추가 (코드)**: 안경에서 **재생 버튼(제스처)**을 누르면 Glasses Core가 안경을 활성 A2DP 기기로 바꾼 뒤 재생합니다(설정 `pref_enable_glasses_audio_routing_on_play_or_answer`, 기본 켜짐). 음악이 폰 스피커에서 나오다가 안경으로 넘어오는지 확인합니다.
  - logcat `handlePlayPauseGesture`, 실패 시 `Failed to initiate active audio device switch to glasses` / `Timeout waiting for active device switch`
  - `bluetooth.txt`의 A2DP Active Device가 안경 주소로 바뀌는지
  - "answer"(전화 받기) 쪽: logcat `setProjectedDeviceAsActiveAudioCallsDevice`, HFP Active Device

### Q8. 번역
- **현재 결론**: "보고 있는 거 번역해줘"는 Gemini가 카메라(A)로 처리하고 직접 말로 답합니다. "대화 통역해줘"는 구글 번역 앱이 음성 모드로 열립니다. 번역 앱은 카메라를 쓰지 않습니다.
- **행동**: 외국어 표지판이나 글자를 보며 "이거 번역해줘" / "영어 통역해줘"
- **캡처**: `q8_visual_translate`, `q8_conversation_translate`
- **판정**: 첫 번째에서 표시등이 켜지고 Gemini가 답하면 결론이 맞습니다. 두 번째에서 `activities.txt`에 `com.google.android.apps.translate`가 있고 logcat에 `googletranslate:///open/speech`가 찍히면 결론이 맞습니다.

### Q9. 서버 업로드 오디오 형식 · 내 목소리 검사 (코드 분석 완료 → 실제 값 확인)
- **업로드 오디오 형식 (코드)**: Opus를 쓸지는 `azqk.d()`(gsa13 `azqk.java:2215-2308`, 태그 `Ma-Robin-ASR-S3`)가 정합니다.
  - 플래그 **45858943**(기본 false)이 꺼져 있으면 → `OPUS_FALLBACK_REASON_FLAG_DISABLED` → **PCM16 16 kHz**
  - 켜져 있어도 마이크 형식이나 네이티브 라이브러리 상태에 따라 PCM으로 돌아갑니다.
  - 안경 전용 분기는 없습니다. → **기본은 무압축 PCM 16 kHz로 추정**합니다. 다만 이 함수가 Live `ProcessSession`에 쓰이는지는 증명하지 못했습니다.
- **내 목소리 검사 (코드)**
  - 헤드폰 호출어 경로는 기본으로 목소리 검사를 켭니다(gsa9 `fndh.java`).
  - 안경 경로(gsa12 `adih.java`)는 검사 설정(`ghum`)을 만들지 않습니다. 그러면 기본값인 "검사 안 함"이 쓰입니다.
  - → **안경 호출어는 기본으로 목소리 검사를 하지 않을 것으로 추정**합니다. Glasses Core 쪽에서 켜서 보낼 가능성만 남아 있습니다.
- **행동**: Gemini 호출 → 짧은 질문 1회. 가능하면 **다른 사람이 "Hey Google"**을 말해서 반응하는지도 봅니다.
- **캡처**: `q9_gemini_encoding`
- **판정 (logcat)**
  | 로그 | 뜻 |
  |---|---|
  | `Ma-Robin-ASR-S3` `ASR audio encoding: …, Opus fallback reason: …` | 실제 업로드 형식과 이유. 이 줄이 안 나오면 Live가 다른 경로라는 뜻 |
  | `HDM.HotwordDetectorMgr` `enforceSpeakerId for external mode: true/false` | 안경 호출어에 목소리 검사를 적용하는지 |
  | `HDM.ExtHwDetCallback` `getEnforceSpeakerId() = …`, `TRG.HotwordSource` `Starting external hotword verification` | 위와 같음, 누가 요청했는지 |
  | 다른 사람 목소리에도 Gemini가 반응 | 목소리 검사 안 함 |
- 참고 근거 파일: gsa8 `eqdn.java`, `eqaw.java` / gsa13 `azqk.java`, `azov.java` / gsa12 `adih.java` / gsa9 `fndh.java`, `fnjf.java` / gsa10 `gibr.java` / gsa1 `xos.java`

---

## 3. 자주 쓰는 명령 (모두 읽기 전용)

```
adb -s $SERIAL shell dumpsys audio                 # 재생 장치, 통화 장치, 포커스
adb -s $SERIAL shell dumpsys media.camera          # 열린 카메라
adb -s $SERIAL shell dumpsys virtualdevice         # 가상 기기
adb -s $SERIAL shell dumpsys activity activities   # 화면(Activity)과 display id
adb -s $SERIAL shell dumpsys display               # ProjectionDisplay 존재 여부
adb -s $SERIAL shell dumpsys bluetooth_manager     # 블루투스 규격
adb -s $SERIAL shell content query --uri content://com.google.android.glasses.core.preferences/<키>
```

---

## 4. 결과 기록 (확인하면서 채우기)

| # | 질문 | 결과 | 근거(스냅샷 폴더 / 로그 줄) | 코드 결론과 일치? |
|---|---|---|---|---|
| 1 | Bixby 안경 카메라 미사용 | | | |
| 2 | Gemini 가상 기기 사용 (카메라 A/B, 소리 ②) | | | |
| 3 | 답변 소리 통로 (Gemini / Bixby) | | | |
| 4 | Gemini 카메라 시작 시점 | | | |
| 5 | 전송 방식 · 기종 | | | |
| 6 | 가상 기기 · 투명 창 생성 | | | |
| 7 | 음악 · 통화 중 호출 (Bixby, 통화) | | | |
| 8 | 번역 (시각 / 통역) | | | |
| 9 | 업로드 오디오 형식 · 내 목소리 검사 | | | |
| 7+ | 재생 버튼 시 안경으로 음악 전환 | | | |
