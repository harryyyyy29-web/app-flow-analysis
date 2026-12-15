# 코드 근거 (E1~E40)

- 형식: `E번호 | 무엇을 보여 주나 | 위치 | 확인한 문자열·상수 | 판정`
- 판정 표기
  - **관찰**: 코드나 문자열로 직접 확인함
  - **추정**: 구조나 이름으로 짐작함
  - **서버 값**: 기본값은 앱 코드에서 확인했지만 서버가 덮어쓸 수 있음
- 위치 표기
  - `gc/`: Glasses Core jadx 출력. 대부분 `defpackage/`(난독화된 클래스)이고, 원래 클래스 이름은 Flogger 로그 호출에 남은 경로로 복원했습니다.
  - `gsaN/`: Google 앱 `classesN.dex`의 jadx 출력. `gsa1`은 `classes.dex`입니다.
  - `bxa/`: bixby.agent, `bxw/`: bixby.wakeup, `arm/`: ARManager, `tr/`: Google 번역
- 줄 번호는 jadx 1.5 계열(headless, deobfuscation 끔) 출력 기준이며, 다시 디컴파일하면 조금 달라질 수 있습니다.

## A. 호출 · 어시스턴트 배정 · 대화 시작 (Glasses Core)
| E | 내용 | 위치 | 문자열·상수 | 판정 |
|---|---|---|---|---|
| E1 | 안경 ↔ 폰은 gRPC이며 서비스는 AudioCapture · AudioPlayback · Camera · AssistantController입니다. 안경이 서버 역할입니다. | gc/ proto 패키지 | `projection.shared.protocol.v1.*` | 관찰 |
| E2 | 어시스턴트 배정: 이름이 google이면 GOOGLE, 그 외는 VENDOR(Bixby) | gc/ `AssistantSessionManager`(nat) | `GOOGLE` / `VENDOR` | 관찰 |
| E3 | 프리롤: 호출어 직전 오디오 1600 또는 2000 ms, 아니면 안경 타임스탬프로 계산해 실시간 스트림과 한 큐에 이어 붙입니다. 읽는 쪽이 3초 안에 없으면 버립니다. | gc/ HotwordBuffer(msi), pxp.java:89-101 | 1600 / 2000 / 3 s | 관찰 |
| E4 | Gemini용은 SeaNet 잡음 제거 후 16 kHz 1채널 파이프, Vendor용은 4채널 원본 | gc/ AudioCapture 처리부 | SeaNet, PFD | 관찰 |
| E5 | 세션 시작 시 카메라 켜기 플래그는 안경 설정 리스너 → `agent_launch_mode`에서 옵니다. | gc/ fzf.java:46-50 → fpv.java:183-186 (`LiveAgentSessionImpl.updateShouldStartCamera`) | `pref_agent_launch_mode` (분석한 폰 = 1) | 관찰 |
| E6 | TinyGemma 시각 의도를 카메라 명령으로 바꿉니다. | gc/ gmp.java:241-311, mym.java:144 `onCommandProposed` | `visual_intent_explicit/implicit/off` | 관찰 |
| E7 | 세션 시작 시 오디오 포커스: GAIN_TRANSIENT_EXCLUSIVE, usage ASSISTANT | gc/ fqp.java:21, fph.java:185 (`VideoPreemptionAudioFocusBridge.onSessionStarting`), fql.java:206 (`LocalAgentSessionImpl.requestAudioFocus`) | `AudioFocusRequest.Builder(4)`, `setUsage(16)` | 관찰 (음악 일시정지는 사용자가 실제로 확인) |
| E8 | 기본 어시스턴트 값(0 = Gemini, 1 = Bixby)은 ARManager가 설정합니다. | arm/ 설정 화면 · gc/ 설정 동기화 | 0/1 | 관찰 |

## B. 마이크 · 업로드 (Google 앱 / Bixby)
| E | 내용 | 위치 | 문자열·상수 | 판정 |
|---|---|---|---|---|
| E9 | Google 앱은 안경 마이크를 16 kHz 1채널 PCM16 파이프로 읽습니다. | gsa9/ `ALT.PFDAudioSource` (frok/frox) | source 1999(호출어) | 관찰 |
| E10 | 호출어 앞부분을 자르지 않고, 호출어 위치·점수를 서버로 보냅니다. | gsa12/ adhi.java:58, adhs.java:280 | `VerifiedHotwordEvent`(preambleDuration, score) | 관찰. 서버 재확인은 추정 |
| E11 | Live 서버 연결: gRPC 양방향 스트림 | gsa8/ eqdn.java:54 → gsa2/ hfls.java:630 | `assistant.mobile.robin.RobinService/ProcessSession` | 관찰 |
| E12 | 서버 호스트 | gsa2/ hhcv.java:329-339 | `robinfrontend-pa.googleapis.com` (+mtls/autopush/staging) | 관찰 |
| E13 | 업로드 형식: PCM16 또는 raw Opus만 받고, 16 kHz로 리샘플합니다. | gsa8/ eqaw.java:74,91,159; epwq.java:163-190 | `audio/pcm;rate=16000` | 관찰 |
| E14 | Opus 사용 결정: 플래그가 꺼져 있으면 `OPUS_FALLBACK_REASON_FLAG_DISABLED` → PCM | gsa13/ azqk.java:2215-2308 (태그 `Ma-Robin-ASR-S3`), 플래그 gsa1/ xui.java:5349 | 플래그 45858943 기본 false (gsa12/ iedj.java:141) | 서버 값. Live에 이 함수가 쓰이는지는 추정 |
| E15 | Google 앱 마이크 우선순위: AR(안경) → Wearable → Bisto → Bluetooth → 내장 | gsa2/ fteo.java:55-130 (`RobinInputPolicy`) | `selecting AR source` | 관찰. 안경이 붙어 있으면 AR이 선택된다는 것은 추정 |
| E16 | 안경 호출어 외부 검증 연결 | gsa12/ adih.java:61-69, 753, 1225-1289 | `EXTERNAL_HOTWORD_SOURCE_GLASSES` | 관찰 |
| E17 | 목소리 검사(enforceSpeakerId): 헤드폰 경로만 설정을 만듭니다. 안경 경로는 기본값(검사 안 함)을 씁니다. | gsa9/ fndh.java:49-81; gsa9/ fnjf.java:42-45; gsa10/ gibr.java:47 | `ghum.d`, 플래그 45418244 | 관찰. 안경 경로가 실제로 검사 안 함은 추정 (Glasses Core가 켜서 보낼 가능성 있음) |
| E18 | Bixby: agent가 wakeup의 UtteranceRecordService에 녹음을 요청합니다. 소켓쌍 파이프를 쓰고, ARManager DSS를 거친 1채널 16 kHz입니다. | bxa/ startServices, bxw/ UtteranceRecordService | `useGlasses`, `enforceDSS`, `source=7` | 관찰 |
| E19 | Bixby wakeup이 폰에서 호출어·목소리를 재확인합니다. | bxw/ 재검증 모듈 | | 관찰 |
| E20 | Bixby 진입: 화면 없는 반투명 Activity가 BixbyController를 `fromArGlass`로 시작합니다. | bxa/ GlassReceiver, GlassProjectedActivity | `ArGlassTouchPad` | 관찰. 실제 화면이 폰에 뜬다는 것은 추정 |

## C. 답변 소리 출력
| E | 내용 | 위치 | 문자열·상수 | 판정 |
|---|---|---|---|---|
| E21 | Google 앱 TTS: usage ASSISTANT. 통화 장치가 SCO일 때만 그 장치를 출력으로 지정하고, BLE만 있으면 MEDIA로 재생합니다. | gsa9/ ftfo.java:97-118, fter.java:161-191, 740-790 (`ALT.RobinOutputPolicy`, `ALT.OutputPolicyUtils`) | ROBIN_GLASSES=51 (gsa2/ frtm.java) | 관찰 |
| E22 | Google 앱도 안경 클라이언트용 포커스는 GAIN_TRANSIENT_EXCLUSIVE이고, 처리 중에는 MAY_DUCK를 추가로 요청합니다. | gsa9/ fter.java:265-415, frmb.java:62-66, 629-658 | gain 4 / 3 | 관찰 |
| E23 | **Glasses Core는 통화 장치·SCO를 설정하지 않습니다.** 읽기만 하고, `setActiveDevice`만 씁니다. | gc/ nsx.java:144,160, nsj.java:41(읽기); lmu.java:367-386; ndd.java:489-500; nly.java:130-160 | `setCommunicationDevice`/`startBluetoothSco` 호출 없음 | 관찰 (호출이 없다는 것은 범위 한정 검색 결과) |
| E24 | Bixby는 직접 SCO를 엽니다. 방법은 `startVoiceRecognition` 또는 `setCommunicationDevice`(첫 SCO 장치)입니다. | bxa/ xk0/i.java:493-529, HeadSetAudioSessionImpl.java:250-262, AudioMicInput.java:76-87; bxw/ d9/l0.java:33 | `CALL_SCO_MIC` | 관찰 |
| E25 | Bixby TTS: 안경 BT 주소와 맞는 SCO 장치를 preferred device로 지정합니다. | bxa/ phoebus audio output | TYPE_BLUETOOTH_SCO(7) | 관찰 |
| E26 | 출력 ② 가상 기기 소리 캡처: AudioPolicy mix(세션 ID 규칙, LOOP_BACK) → Opus → gRPC AudioPlayback | gc/ nta.java:72, PlaybackStreamerImpl | `addMixRule(16)`, `ROUTE_FLAG_LOOP_BACK` | 관찰 |
| E27 | Glasses Core 재생 관찰: A2DP(8) · SCO(7) 재생을 감시해 안경에 알립니다. 라우팅은 하지 않습니다. | gc/ nsv.java:33, nsx.java:199-214 (`HostPlaybackAudioPolicy`) | | 관찰 |
| E28 | 출력 대상 확인: USAGE_ASSISTANT 출력이 안경 BT 주소가 아니면 명령을 넘깁니다(punt). | gc/ myq.java:39-72, mym.java:342-343 | `Glasses are not the active audio output, punting` | 관찰 |
| E29 | 출력 ③ 직접 넣기 API와 ④ 효과음 | gc/ `AudioProjectedService.createAudioTrackSession`; mfo.java:536 `playSound` | | 관찰 (③을 쓰는 앱은 못 찾음) |
| E30 | 재생 제스처 시 안경을 활성 A2DP 기기로 전환합니다. | gc/ gvy.java:10,31, gvt.java:16,50,165, gvu.java | `pref_enable_glasses_audio_routing_on_play_or_answer` 기본 true (noa.java:528) | 관찰. 실제 호출 경로 일부는 추정 |
| E31 | 블루투스 전송 설정은 Glasses Core 데이터 채널(저대역 BT vs Wi-Fi)용이고, HFP/A2DP와는 무관합니다. | gc/ noa.java:1812-1846, mfo.java:83-88, lnp.java:1029-1047 | `pref_transport_audio_type_over_bluetooth` | 관찰 |

## D. 카메라
| E | 내용 | 위치 | 문자열·상수 | 판정 |
|---|---|---|---|---|
| E32 | Google 앱 카메라 방식은 플래그로만 고릅니다. 45776892 → 가상 카메라, 45845409 → 전용 SDK(45856938이면 v2), 그 외는 Legacy | gsa1/ xos.java:731-753; gsa4/ xor.java:123-133 | 기본값: false / true / false → **전용 SDK v1** (gsa2/ iehc.java) | 서버 값 |
| E33 | 카메라 설정 기본값: 초당 1장, 1024×768, HEIC 꺼짐, 첫 장면 관심영역 대기 1.8 s | gsa1/ xuh.java:1247 ← akho; gsa2/ iebo.java:14,93-94 | 플래그 45694062 / 45720172·3 / 45761844 / 45855773 | 서버 값 |
| E34 | Google 앱이 요청한 fps를 그대로 안경 스트림 요청에 넣습니다. | gsa7/ eazh.java:92 | `builder.setFps(eatv.b)` (`LocalGlassesCameraStreamConfig`) | 관찰 |
| E35 | Glasses Core는 상한만 적용합니다(최대 30, 발열 시 낮춤). 초당 5장 이하면 키프레임 간격은 0입니다. | gc/ mji.java:200-232; GlassesCameraStreamConfigDefaults | `pref_camera_max_fps`=30, `DEFAULT_I_FRAME_INTERVAL = 10`, `LOW_FPS_THRESHOLD = 5` | 관찰 |
| E36 | 서버로는 JPEG 낱장을 보냅니다(폰 카메라 대체 경로는 JPEG 품질 80). | gsa12/ akky.java:35, akli.java:162; gsa8/ eqaw.java:159 | `Bitmap.compress(JPEG, 80)` | 관찰 |
| E37 | Bixby 카메라는 CameraX 기본 후면 카메라입니다. 안경 카메라 코드는 없습니다. | bxa/ 카메라 모듈 | `DEFAULT_BACK_CAMERA` | 관찰 (없다는 것은 범위 한정 검색 결과) |
| E38 | 가상 기기 카메라 "Projection Camera"는 가상 기기 소속 앱 전용이고, 약 1024×768을 넘는 요청은 버립니다. | gc/ VirtualDevice 카메라 설정 | | 관찰 |

## E. 가상 기기 · 번역
| E | 내용 | 위치 | 문자열·상수 | 판정 |
|---|---|---|---|---|
| E39 | 스트리밍 모드 기본값은 시스템 앱이면 4(디스플레이 있는/없는 안경 모두)입니다. 분석한 폰도 4였습니다. | gc/ 설정 정의 | `NONE, ALL_APPS, GLASSES, GLASSES_DISPLAYLESS, GLASSES_DISPLAY_DISPLAYLESS` | 관찰. 디스플레이 없는 안경에서 가상 기기가 생성되는지는 실기기 확인 필요 |
| E40 | Glasses Core가 번역 앱을 여는 경로는 모두 음성 통역 모드입니다. 번역 앱은 카메라 코드가 없고, 안경 화면이 있으면 자막 Activity를 ProjectionDisplay에 띄웁니다. | gc/ mnm.java:96 (`ExperienceHandoffDataServiceProtocol.launchTranslation`), hjv.java:723, lbt.java:46, gmh.java:945; tr/ stg.java:70-95, gml.java:56 | `googletranslate:///open/speech?referrer=gemini_live&audioMode=listening` | 관찰 |
