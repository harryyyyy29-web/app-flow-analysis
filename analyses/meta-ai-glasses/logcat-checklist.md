# 안경이 생겼을 때의 확인 체크리스트 (logcat)

정적 분석에서 '분석에서 못 찾음'으로 남은 것과 '서버에서 내려오는 값'을 안경으로 직접 확인하기 위한 목록입니다. 아래 로그 문자열은 앱 안에서 모두 존재를 확인했습니다(실제 logcat 태그·로그 레벨은 미확인).

## 준비

```
adb logcat -c   # 이전 로그 비우기
adb logcat -v threadtime | tee run.log   # 시나리오 하나를 하고 Ctrl+C
grep -n -E '찾을 문자열1|찾을 문자열2' run.log   # {} 자리는 값이므로 문자열 앞뒤 고정 부분만 검색
adb logcat --pid=$(adb shell pidof com.facebook.stella)   # 앱 프로세스만 보기(서비스가 다른 프로세스면 빠질 수 있음)
```

- 문자열의 {}는 실제 로그에서는 값으로 바뀝니다. 아래 문자열은 앱 안에 있는 형식 문자열이며, 실제 logcat 태그와 로그 레벨은 확인하지 못했습니다.
- 로그가 릴리스 빌드에서 꺼져 있거나 Android 로그가 아닌 자체 로거로 가면 logcat에 안 나올 수 있습니다. 그래서 첫 시나리오(S0)로 먼저 확인합니다.
- 서버에서 내려오는 값(후속 질문 창, 재생 유지, keep-alive 등)은 로그에 찍힌 값이 곧 서버가 내려준 값입니다. 계정·국가·시점에 따라 달라질 수 있어 조건을 함께 적어 두세요.
- 휴대폰 번호·계정 정보가 로그에 섞일 수 있으니 run.log를 공유하기 전에 확인하세요.

## 시나리오

| ID | 이름 | 할 일 |
|---|---|---|
| S0 | 로그가 나오는지 확인 | 호출을 한 번 하고, 아래 문자열이 하나라도 나오는지 봅니다. 하나도 안 나오면 릴리스 빌드에서 로그가 꺼져 있을 수 있으니 다른 방법(bugreport 등)을 씁니다. |
| S1 | 정상 질문 | 서버가 답하는 질문(예: 보고 있는 것 설명)을 하고 답이 끝날 때까지 기다립니다. |
| S2 | 호출 후 침묵 | 호출만 하고 아무 말도 하지 않고 기다립니다. |
| S3 | 응답 중 말로 끼어들기 | AI가 길게 답하는 중에 말로 끼어듭니다. 웨이크워드 없이 한 번, 웨이크워드를 붙여서 한 번. |
| S4 | 응답 중 소리만 내기 | AI가 답하는 중에 기침이나 짧은 소리만 내고 말은 하지 않습니다(오탐 유도). |
| S5 | 응답 후 침묵 | 답이 끝난 뒤 아무 말 없이 기다립니다. |
| S6 | 폰 처리 vs 서버 처리 | 폰이 처리하는 명령(예: 볼륨)과 서버가 답하는 질문 각각에서 응답 중 끼어듭니다. |
| S7 | 오탐 반복 | S4를 여러 번 연속으로 반복하고, 중간에 정상 대화를 한 번 넣어 봅니다. |
| S8 | 말 도중 끊기 | 말을 시작하다 멈추거나 네트워크가 불안정한 상태에서 질문합니다(ASR 타임아웃 유도). |
| S9 | 웨이크워드 없이 소리만 | 호출어 없이 비슷한 소리만 내서 오감지를 유도합니다(웨이크워드 검증 확인). |
| S10 | Live AI 영상 품질 확인 | Start Live AI 후 한동안 가만히 두었다가(영상이 안정된 뒤) 말을 시작해 봅니다. 같은 안경으로 Live AI 없이 단발 질문(예: 지금 보이는 게 뭐야)도 한 번 합니다. |

## 항목별 확인

### Q1. 침묵 타이머가 몇 초인가

- 지금까지 아는 것: 코드에 6000 상수가 있음(ms로 보면 6초). 설정이 덮어쓰는지는 분석에서 못 찾음.
- 시나리오: S2
- 볼 로그:
  - `Arming silence timer: {}`
  - `Silence timeout reached, injecting IN:SILENCE turn for interaction {}`
- 읽는 법: 두 줄의 시각 차이와 {} 안의 값이 6000인지 봅니다. 값이 다르면 설정이 덮어쓰는 것입니다.
- 결과: (여기에 기록)

### Q2. 끼어들기 직후에도 같은 침묵 타이머가 다시 걸리나, 언제 걸리나

- 지금까지 아는 것: SpeechDetected가 오면 타이머가 취소됨. 끊은 뒤 다시 거는 시점은 분석에서 못 찾음.
- 시나리오: S4
- 볼 로그:
  - `SpeechDetected received, cancelling silence timer`
  - `sent TtsControl to interrupt interaction: {}, speechDetectedMethod: {}, bargeInLatencyMs: {}, bargeInInteractionId: {}`
  - `Arming silence timer: {}`
  - `Silence timeout reached, injecting IN:SILENCE turn for interaction {}`
- 읽는 법: TtsControl 줄 뒤에 Arming 줄이 나오는지, 나온다면 몇 ms 뒤이고 값이 얼마인지 봅니다.
- 결과: (여기에 기록)

### Q3. 연속 오탐이 몇 번이면 세션이 끝나나

- 지금까지 아는 것: 횟수는 SubInteractionManager가 셈. 기준 횟수를 비교하는 코드는 분석에서 못 찾음.
- 시나리오: S7
- 볼 로그:
  - `False barge-in detected, consecutive count: {}`
  - `Non-false-barge-in close, resetting consecutive count from {}`
  - `Cancelling session due to consecutive silence false barge-ins`
- 읽는 법: Cancelling 줄 직전의 count 값이 기준입니다. 정상 대화를 끼웠을 때 reset 줄이 나오는지도 봅니다.
- 결과: (여기에 기록)

### Q4. 오탐 뒤 끊긴 답변이 이어서 재생되나

- 지금까지 아는 것: 종료 사유에 PREVIOUS_TTS_RESUMED가 있음. 이를 내는 코드는 분석에서 못 찾음.
- 시나리오: S4
- 볼 로그:
  - `False barge-in: Silence`
  - `TtsPlaybackController TTS interrupted {}for interactionId: {}`
  - `TtsController TTS completed for interactionId: {}`
- 읽는 법: 끊긴 답변이 이어서 들리는지 직접 듣고 확인하고, 오탐 줄 뒤에 TTS 재생·완료 줄이 다시 나오는지 시각을 맞춰 봅니다.
- 결과: (여기에 기록)

### Q5. ASR 타임아웃 값은 얼마인가

- 지금까지 아는 것: 코드 상수가 아니고 호출자가 넘기는 값으로 읽힘. 어느 설정 키인지는 분석에서 못 찾음.
- 시나리오: S8
- 볼 로그:
  - `asr timeout {}, cancelling`
  - `asr finalize timeout {}, cancelling`
  - `sgserver ASR timed out after {}`
- 읽는 법: {} 안의 값이 제한 시간입니다. 줄이 안 나오면 이 시나리오로는 타임아웃에 안 걸린 것입니다.
- 결과: (여기에 기록)

### Q6. 끼어들기 감지 지연과 확인 대기 시간

- 지금까지 아는 것: 후보 → 확정 두 단계이고 낮은 확신이면 ASR로 확인. 대기 시간은 분석에서 못 찾음. VAD 임계값은 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S3
- 볼 로그:
  - `Potential barge-in detected: bargeInTimeMs = `
  - `Barge-in detected: bargeInTimeMs = `
  - `VAD barge-in detection returned {}`
  - `VAD barge-in detection not enabled, returning false`
- 읽는 법: Potential과 Detected 줄의 간격, bargeInLatencyMs 값을 봅니다. 'not enabled'가 나오면 이 언어에서는 감지기가 꺼져 있는 것입니다.
- 결과: (여기에 기록)

### Q7. 어떤 턴에서 웨이크워드 없이는 끼어들 수 없나

- 지금까지 아는 것: 서버 중심 세션의 최종 PLLM 턴과 응답 전 턴으로 보임. 그 밖의 턴 규칙은 분석에서 못 찾음.
- 시나리오: S3 S6
- 볼 로그:
  - `Gating barge-in {}: no wakeword detected`
  - `Passing barge-in gate {}: final result is a bare stop keyword`
  - `Final PLLM turn {} requires a wakeword to barge in`
- 읽는 법: 턴 종류(짧은 답, 긴 답, 처리 중)별로 Gating·Passing 줄이 나오는지 표로 기록합니다.
- 결과: (여기에 기록)

### Q8. 폰 턴과 서버 턴의 끼어들기 경로, StartOfUserSpeech는 누가 보내나

- 지금까지 아는 것: 진입점이 다름. 발신자는 분석에서 못 찾음.
- 시나리오: S6
- 볼 로그:
  - `Ignoring SpeechDetected: no playing phone turn TTS to interrupt`
  - `send StartOfUserSpeech for interaction {}`
  - `Received StartOfUserSpeech for interaction {}`
  - `sent TtsControl to interrupt interaction:: {}`
- 읽는 법: 두 경우에 어떤 줄이 나오는지 비교합니다. send가 Received보다 먼저 나오면 폰이 보내고 폰이 받는 구조입니다.
- 결과: (여기에 기록)

### Q9. 후속 질문 창은 몇 초인가

- 지금까지 아는 것: 안경이 세션을 쥠. 길이는 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S5
- 볼 로그:
  - `Follow-up window of {} requested for interactionId: {}, awaitsPlaybackEnd: {}`
  - `Follow-up window of {} starts for interactionId: {}; the glasses hold the session for {}; no keep-alive of its own until new activity`
  - `Follow-up window of interactionId: {} ended by {}`
- 읽는 법: requested의 {} 값과 starts~ended의 시각 차를 비교합니다. 이 값이 서버가 실제로 내려준 값입니다.
- 결과: (여기에 기록)

### Q10. 재생 유지의 상한과 임대 시간

- 지금까지 아는 것: 사용 여부·상한·임대 시간은 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S1
- 볼 로그:
  - `Playback hold #{} started for interactionId: {}, source: {}, lease: {}, cap: {}`
  - `Playback hold #{} for interactionId: {} ended: {}`
- 읽는 법: lease와 cap 값이 서버가 내려준 값입니다. 긴 답변에서 cap에 닿는지 ended 사유로 봅니다.
- 결과: (여기에 기록)

### Q11. keep-alive 임대의 시간과 사유

- 지금까지 아는 것: 폰이 안경에 세션 유지를 요청. 시간은 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S1
- 볼 로그:
  - `Publishing KeepWearableAirSessionAlive, reason: {}, interactionId: {}, timeout: {}, replacesDeadline: {}, seqNo: {}`
  - `WearableKeepAliveLease created, interactionId: {}, reason: {}, maxTimeout: {}`
  - `WearableKeepAliveLease timed out, interactionId: {}, maxTimeout: {}`
- 읽는 법: reason별 timeout 값을 모읍니다. 처리가 오래 걸리는 질문에서 timed out이 나오는지도 봅니다.
- 결과: (여기에 기록)

### Q12. 응답을 서버 TTS와 폰 TTS 중 어느 쪽으로 내보냈나

- 지금까지 아는 것: 어느 쪽을 쓰는지는 서버에서 내려오는 값이라 앱에서 확인 불가. 실제로 탄 경로는 로그로 볼 수 있음.
- 시나리오: S1 S6
- 볼 로그:
  - `Using TtsController for frame streaming TTS for interactionId: {}`
  - `[TtsController] Merged flow: playing device TTS through existing audio session for {}`
  - `Interrupted server tts: {}`
- 읽는 법: 질문 종류와 언어별로 어떤 줄이 나오는지 기록하면 '언제 폰 TTS를 타나'에 대한 실제 표가 됩니다.
- 결과: (여기에 기록)

### Q13. 웨이크워드 재검증과 오감지 처리

- 지금까지 아는 것: 폰은 세션마다 확인함. 없으면 스트림을 닫음.
- 시나리오: S9
- 볼 로그:
  - `Wake word not found, closing stream.`
  - `ASR keyword not verified, end session`
- 읽는 법: 소리만 낸 경우에 두 줄 중 무엇이 나오는지, 그때 서버로 간 오디오가 있었는지 함께 봅니다. 첫 줄은 자바 쪽 문자열이고 같은 클래스 이름 StellaAssistantStreamManager가 로그 태그로 쓰이는 것으로 보여 태그로 걸러 볼 수 있습니다(추정).
- 결과: (여기에 기록)

### Q14. 세션이 끝난 최종 사유

- 지금까지 아는 것: 종료 사유 열거형이 앱에 있음(이름만). 어느 쪽이 어떤 사유를 내는지는 분석에서 못 찾음.
- 시나리오: S2 S5 S7
- 볼 로그:
  - `[Event][OnDeviceSessionStop][sessionId:{}][errorType:{}][errorSource:{}]`
  - `Received consecutive silence, stopping session`
  - `Server turn {} is the second consecutive CFC rejection, stopping session {}`
- 읽는 법: errorType·errorSource 값이 종료 사유 열거형(SESSION_TIMEOUT, SILENCE_TRIGGERED 등)의 이름과 맞는지 대조합니다.
- 결과: (여기에 기록)

### Q15. 판별기들이 실제로 어떤 순서로 겹쳐 도나

- 지금까지 아는 것: RBC·FLLM 병렬 후 조건부 NLU, 확정본이 투기 결과를 대체한다고 읽음.
- 시나리오: S1
- 볼 로그:
  - `on-phone PLLM speculative pass superseded by the committed final`
  - `PLLM turn {} superseded by {}: skipped its {}`
  - `Retiring phone ASR turn {} superseded by external resolved intent`
- 읽는 법: 한 발화에서 이 줄들이 나오는 순서와 시각을 적어 두면 시간 순서도의 ⑧ 단계를 실측으로 바꿀 수 있습니다.
- 결과: (여기에 기록)

### Q16. Live AI 영상의 해상도·fps·비트레이트는 얼마이고 말할 때 올라가나

- 지금까지 아는 것: 폰이 안경에 영상 형식(코덱·가로·세로·프레임레이트·비트레이트)을 지정하는 코드와, 말 시작 시 720·960·200000으로 올리는 상수가 있음. 기본값과 품질 단계표는 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S10
- 볼 로그:
  - `updateVideoFormat videoFormat param is null!`
  - `Start of user speech received, increasing video resolution.`
  - `requestHigherResFrame using `
  - ` and highResBitrate 200000`
  - `Received ACF / remote action `
  - `MMAILiveSessionId: `
- 읽는 법: 태그 StartMmaiSessionCallback으로 거릅니다. 말 시작 직후 requestHigherResFrame 줄의 비트레이트·네트워크 속도 값을 보고, 줄이 안 나오면 이 조건(현재 비트레이트 250000 미만)에 안 걸린 것입니다. 영상 형식 값 자체가 로그에 찍히는지는 미확인이고, 안 찍히면 다른 방법(화면 녹화 분석 등)이 필요합니다. 이 항목의 문자열은 자바(dex) 쪽에서 확인했습니다.
- 결과: (여기에 기록)

### Q17. 단발 질문 사진은 어떤 크기·방식으로 오나

- 지금까지 아는 것: 요청에 mid-res·high-res 플래그가 있고 사진 해상도는 서버에서 내려오는 값이거나 안경 쪽이라 앱에서 확인 불가.
- 시나리오: S10
- 볼 로그:
  - `Attempting to notify image file received from frame`
  - `Bridged image to RemoteImageCaptureHandler`
  - `Remote MMAI image capture failed or timed out for interaction {}`
  - `Skipping on-device visual understanding because capture is server-owned`
- 읽는 법: 사진 수신 줄의 시각과 앞뒤 줄 사이 간격으로 전송 시간을 재고, 크기는 로그에 찍히지 않으면 앱 밖 방법이 필요합니다. 서버가 캡처를 소유한 경우는 폰 시각 이해를 건너뜁니다.
- 결과: (여기에 기록)

### Q18. 안경이 보내는 마이크 소리의 샘플레이트·채널·코덱은 무엇인가

- 지금까지 아는 것: 형식 이름(Opus 멀티스트림, 코 마이크+raw, 말한 사람 표시)만 확인. 샘플레이트·채널 수는 스트림 시작 때 오는 헤더 값이라 앱 코드에 없음.
- 시나리오: S1
- 볼 로그:
  - `Getting AudioInputStreamDesc: type {} and sampling rate {} and streamId {}`
  - `received streamDesc, encoding: {}, sampleRate: {}`
  - `ServerAudioSink created. sampleRate: {}, numChannels: {}, kFrameTime: {}ms`
  - `SessionConnectionHub: Setting up audio stream handler. Sampling rate: {}, Encoding: {}`
- 읽는 법: 앞 두 줄이 안경이 보내는 형식, 세 번째 줄이 서버로 보내는 채널 수와 프레임 길이입니다. type 값이 앱 안 형식 이름(opus-multistream 등) 중 무엇인지 적어 두세요. 로그가 안 나오면 릴리스 빌드에서 꺼진 것일 수 있습니다.
- 결과: (여기에 기록)

### Q19. 노이즈 제거와 '말한 사람' 판별이 어시스턴트 소리에 실제로 적용되나

- 지금까지 아는 것: 폰 앱에 노이즈 억제 모델 로더와 말한 사람 판별 모듈이 있으나 어시스턴트 경로에서 도는지는 분석에서 못 찾음. 판별 조건은 서버에서 내려오는 값이라 앱에서 확인 불가.
- 시나리오: S1 S4
- 볼 로그:
  - `Loaded Noise Suppression Lib`
  - `Side talk enabled, using active speaker input type`
  - `ActiveSpeaker NOT_VERIFIED: spvad REJECT (silence too short)`
- 읽는 법: 첫 줄은 모델이 로드됐다는 뜻일 뿐 적용 여부는 아닙니다. 질문 한 번 동안 이 줄들이 나오는지 보고, 주변 소음 환경과 함께 적어 두세요.
- 결과: (여기에 기록)

### Q20. 소리·영상이 블루투스와 Wi-Fi Direct 중 어느 길로 가나

- 지금까지 아는 것: BLE→L2CAP·블루투스 클래식 소켓 위의 DataX와, 대역이 필요할 때 Wi-Fi Direct로 옮기는 링크 전환 코드가 있음. 어느 데이터가 어느 길인지는 못 찾음.
- 시나리오: S1 S10
- 볼 로그:
  - `Creating L2CAP socket (secure=`
  - `requestConnection: resolved psm=`
  - `Requesting switch to wifi direct`
  - `Wifi Direct not enabled for Live AI.`
  - `LIVE_AI_WIFI_DIRECT_SWITCH_SUCCESSFUL`
- 읽는 법: 일반 질문 중에는 L2CAP 줄만, Live AI를 켠 뒤에는 Wi-Fi Direct 전환 줄이 나오는지 비교합니다. 안 나오면 이 문구가 로그로 안 찍히는 것일 수 있어 폰의 Wi-Fi Direct 연결 상태(설정 화면)도 같이 봅니다.
- 결과: (여기에 기록)
