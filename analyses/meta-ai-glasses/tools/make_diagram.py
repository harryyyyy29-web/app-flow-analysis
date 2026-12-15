#!/usr/bin/env python3
"""Generate .drawio + .svg + evidence.md for the Meta AI glasses flow diagram."""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
from rev import H as HL

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

W, H = 2060, 1470
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"

# ---------- evidence ----------
EV = [
 ("E1", "안경↔폰 컴패니언 연결·세션", "관찰(존재) / 전송 방식 미확인", [
   "libwearablemerged.so, libxplat_wearable_pb_impl_service_serviceAndroid.so, libxplat_wearable_pb_impl_transport_transportAndroid.so (split_config.arm64_v8a.apk)",
   "dex: classes7.dex  com/facebook/wearable/mediastream/sessionx/session/jni/SessionHybrid (native 27개)",
   "스키마: assistant/common/c9a9acc75277773ce1ea6b0a62d6d4ed.meta  KeepWearableAirSessionAlive, MwaInteractionStateUpdate",
 ]),
 ("E2", "웨이크워드: 글래스 1차 감지 + 폰에서 사용자 지정 웨이크워드 등록", "관찰(UI 문구·구조) / '감지가 글래스에서 일어난다'는 추정", [
   "리소스 문구(resources.arsc): \"\\\"Hey Meta\\\" is off to save battery. To use Meta AI, touch and hold the touchpad.\", \"Your glasses will make a sound after you say 'Hey Meta' or 'OK Meta'\", \"Meta AI will listen for 'Hey Meta' or 'OK Meta', or you can tap and hold the touchpad on the right arm\" → 배터리 절약으로 꺼지는 쪽은 글래스",
   "dex: settingsv2/repo/pages/assistant/customwakeword/* (CustomWakewordCaptureCoordinator, CustomWakewordBatterySaverSource), PhoneCwwWakewordEnrollmentClient, 문자열 custom_wakeword_firmware_update_icon, customWakewordArtifactVersions= → 폰에서 등록, 결과물이 글래스로 전달되는 구조",
   "libcustomwakewordmerged.so 0x63a3 LunaCalibratedWfst.cpp, 0x6493 WfstCalibrator.cpp, 0x62d1 scoreTakes, 0x73a8 PhoneCwwEnrollment, 0x5f37 \"WFST does not verify\" → 폰에서 녹음 샘플을 점수화하고 WFST 임계값을 보정",
   "폰에 상시 핫워드 감지 API 흔적 없음: dex 전체 문자열에서 AlwaysOnHotwordDetector, SoundTrigger, HotwordDetectionService 참조가 발견되지 않음. VoiceInteractionService는 AssistantOverlayVoiceInteractionService 하나(어시스턴트 오버레이, 수동 호출용)",
   "스키마: assistant/sdk/thrift/7223d6c5…meta  WakewordActivationDesc",
 ]),
 ("E3", "VAD → ASR(로컬/서버 라우팅) → 끝점 → 중간 전사", "관찰 / 라우팅 기준 미확인", [
   "liboacrair_accounts.so 0x308a4a  \"ASR request cannot force both local and server routing\"",
   "liboacrair_accounts.so 0x1f17a1  \"ASR ExecuTorch model load: useMmapPackedWeights=…\"",
   "liboacrair_accounts.so 0x1f156f  \"Applied endpointer locale thresholds for {}\"",
   "스키마: assistant/common/c9a9…meta  PartialTranscriptionFulfillmentRequest, MwaPartialTranscriptionFulfillmentRequest",
   "스키마: assistant/thrift/f06b…meta + dex classes.dex  ServerAsrInteractionContext (서버 ASR 문맥)",
   "문자열 AipcVadGatedAsrInFollowupM2 (VAD 게이트), asrModelDownload* (dex: ASR 모델 별도 다운로드)",
 ]),
 ("E4", "호출 요청 구성", "관찰", [
   "스키마: assistant/thrift/f06b82dd…meta  InteractionRequest, InvocationData (invocationMethod, isMultimodalCapturePrepared, showMultimodalCaptureImmediately, isMwaAirNewInteractionStartEnabled, isServerUnderstandingEnabled)",
   "스키마: assistant/thrift/78bf9eb4…meta  AssistantMultiModalContext, VideoFrameBox",
   "dex: classes6.dex  com/meta/air/MultimodalApi (native 11개)",
 ]),
 ("E5", "영상 확보: 단발 캡처(look and ask)와 Live AI 프레임 선택", "관찰(플래그·스키마 존재) / 실제 켜짐 여부 미확인", [
   "단발 캡처: 스키마 assistant/common/c9a9…meta  RemoteImageCaptureRequest/Response; messenger/assistant/thrift/c0eab90c…meta  ImageRequest; AndroidManifest provider com.facebook.stella.assistant.mediacaptureprovider",
   "리소스 문구: \"Hey Meta, look and tell me how long I should cook this?\", \"Ask Meta AI without saying 'look and'\" → 한 번 찍어 묻는 기능이 따로 있음",
   "Live AI 프레임 선택(이름상): liboacrair_multimodal_mwa.so 0x47ef1 (Ghidra VA 0x147ef1) ArLiveAiEnableFullFramePatch; 0x47f97 ArLiveAiFoveatedOncePerUtterance; 0x47ff8 ArLiveAiOnDeviceFaceBlurHapticPatch; VA 0x148057 ArOcrLiveAiRecognizerV10",
   "스키마: assistant/common/c9a9…meta  LiveAiClientFrameInfo, ImageStreamMetadata",
 ]),
 ("E6", "서버 연결(RP)과 Live AI 브리지", "관찰", [
   "liboacrair_multimodal_mwa.so 0x12ac1 (VA 0x112ac1)  _ZN8facebook4oacr28AssistantRpConnectionFactory6createE… — 인자: OacrInitParams, NetEventsPublisher, MobileConfig, optional<shared_ptr<RpLiveAiHandlerBridge>>, optional<AuthProvider>. 브리지가 optional 인자임",
   "liboacrair_multimodal_mwa.so 0x8dd5 (VA 0x108dd5)  RpLiveAiHandlerBridgeImpl 생성자 (__RSVideoFrame을 돌려주는 콜백을 받음)",
   "liboacrair_accounts.so 0x317904  \"AssistantRpConnectionFactory::startSession rpLiveAiHandlerBridge has no value\" → 브리지 없이도 연결 자체는 존재하는 구조",
 ]),
 ("E7", "서버 장면 이해·응답 생성", "추정 (스키마 이름 기반, 서버 내부는 앱에서 볼 수 없음). 온디바이스 VLM 경로도 별도로 있음(E15)", [
   "스키마: assistant/common/c9a9…meta  MwaLlmContext",
   "스키마: assistant/thrift/ux/a7ff9dee…meta  SceneUnderstandingImagePayload;  ObjectInPhoto, PersonInPhoto (assistant/oacr/aum)",
 ]),
 ("E8", "서버 메시지 수신·처리", "관찰", [
   "스키마: messenger/assistant/thrift/c0eab90c…meta  AssistantServerMessage, ImageRequest",
   "스키마: assistant/common/c9a9…meta  TtsStartInfo, TtsUpdate, TtsControl, TtsStreamConsumed; dex classes.dex TtsStartInfo",
   "스키마: assistant/thrift/ux/58abcfed…meta  FollowUpActions",
 ]),
 ("E9", "TTS 재생 경로(서버 스트림/폰 엔진/시스템/저장 음원)와 안경 재생", "관찰 / 어느 경로를 쓰는지(조건) 미확인", [
   "서버 Opus: liboacrair_multimodal_mwa.so 0x2e845 \"Incoming TTS Stream expects audio/opus-demo or audio/opus-celt mimeType\";  0x3107d \"Creating TTS audio output stream - InteractionId…MimeType\"",
   "서버 TTS 포기: liboacrair_accounts.so 0x2004ea \"Abandoning server TTS source of an unowned accepting generation…\"",
   "폰 엔진: liboacrair_accounts.so 0x202800 \"[kotoba] streaming TTS audio, generated {} in {}\";  mwa.so 0x33494 \"JarvisTTSEngine::speak requires ttsContent…\";  NGTTS 로그(\"NGTTS speak request: locale=…\") 및 ExecuTorch ngtts 클래스",
   "저장 음원: liboacrair_accounts.so 0x626232 \"Canned TTS audio is enabled on this device\";  0x57b7e9 \"Falling back to regular TTS synthesis for canned audio eligible TTS content\"",
   "실패 시 대체: liboacrair_accounts.so 0x212e1d \"Jarvis TTS failed before any audio, falling back to phone TTS\";  dex classes7.dex android/speech/tts/TextToSpeech",
   "안경 재생 쪽: liboacrair_companion.so 0x38e09 CompanionTtsAudioChunk, 0x11899 TtsPlaybackStarted, 0xe9dd UnifiedTtsPlaybackGate, 0x11aa1 ServerAudioCutoffMeasured",
   "외부 TTS 제공자 클래스: dex classes5.dex ElevenLabsStreamingTTSProvider (호출 경로 미확인)",
   "언어별 라우팅 설정 키(값은 서버): on_phone_nextgen_tts_2.always_use_ngtts_locales / route_to_phone_tts_locales / pre_buffer_locales (dex classes6.dex)",
 ]),
 ("E10", "온디바이스 의도 처리(예: 볼륨) — 이 질문의 경로는 아닐 것으로 추정", "관찰(구조 존재) / 이 질문에 쓰이는지는 추정", [
   "liboacrair_accounts.so 0x3728e7 \"IN:INCREASE_VOLUME\" (외 DECREASE/SET/MUTE/GET 등);  0x326082 \"Executing AgentGetVolume\";  0x22894e \"Fulfillment request has no on-device intent…\"",
   "스키마: assistant/common/c9a9…meta  OnDeviceIntent;  messenger/assistant/thrift  OnDeviceSlot, OndeviceMatcherConfig, VolumeControlResponseAction",
 ]),
 ("E11", "폰 측 웨이크워드 검증과 세션 수락", "관찰 / 검증이 항상 켜져 있는지는 플래그에 달림(미확인)", [
   "dex classes6.dex  Lcom/meta/assistant/StartSession;  필드 bootstrapRequestId_, deviceContext_(McuDeviceContext), enablePhoneWakewordVerification_, interactionId_, invocationMethod_, orchestrator_, sessionId_",
   "dex classes6.dex  LX/E2N;.Bu9  \"StellaAssistantStreamManager\", \"Can't accept the stream, not the active device\", \"maybeValidateWakeWord\", \"Wake word validation not required.\", \"sendAssistantState: ASSISTANT_EVENT_PRELISTENING\"",
   "dex classes6.dex  LX/FdM;.onSuccess  \"Wake word not found, closing stream.\" (StellaAssistantStreamManager)",
   "dex classes8.dex  LX/LqF;.emit  \"WakeWordManager\", \"wake word within cooldown; ignoring\" (기준 3000ms)",
   "liboacrair_accounts.so 0x217256 \"ASR keyword not verified, end session\"; 0x2e5e52 \"wakeword model for verification\"; 0x78f931 AsrWwRejectAudioMaxDurationMs; 0x78f94f AsrWwVerificationDisabledLocales",
   "스키마: assistant/thrift/f06b…meta keywordVerificationRequired, keywordConfidenceScore; assistant/common/c9a9…meta KeywordVerificationResponse",
   "마이크 유형 포그라운드 서비스(AndroidManifest foregroundServiceType 0x80): SilverstoneVoiceService, HomerForegroundService, VoiceMemoLiveForegroundService(0x90) — 용도 미확인",
 ]),
 ("E12", "Live AI는 별도 세션 모드", "관찰 / 프레임레이트·해상도·서버 처리는 미확인", [
   "의도 라벨: liboacrair_accounts.so 0x36d670 IN:START_LIVE_AI, 0x36d681 IN:STOP_LIVE_AI, 0x36d691 IN:RESUME_LIVE_AI, 0x36ad64 IN:LIVE_AI_PROACTIVE_ON(/OFF), 0x36b6ff IN:PAUSE_SESSION, 0x36b6d4 IN:START_MMAI_SESSION (자동캡처·실시간 번역 등 다른 세션 의도와 별개)",
   "세션 생명주기: liboacrair_accounts.so 0x2172c9 \"Audio stream required for Live AI session\"; 0x21715b \"Another session based intent, stopping paused live ai session\"; 0x201747 \"Ending Live AI session after reply playback\"; 0x1f5a68 inLiveAISessionMode; 0x21477c \"Getting template for live ai dialog act\"",
   "스키마 assistant/common/c9a9…meta: LiveAiInitiationComplete, LiveAiStateUpdate/Response, SessionModeUpdate, SessionMediaModeUpdate, LiveAiSilentInput, LiveAiClientFrameInfo, FrameKeepAliveEvent/Response, KeepWearableAirSessionAlive, NetworkPing/Pong, RpReconnectedNotify, LiveaiSessionDiagnosticSample, VideoStreamingTopic, ImageStreamingTopic, OcrStreamingTopic, VideoSessionMetadata",
   "InvocationData 플래그: isLiveAI, isLiveAiStreaming, isLiveAiVideoSupported, isLiveAiVoiceOnly, isLiveAiRp, isLiveAIOverSCIEnabled, isLiveAiDynamicHighResEnabled",
   "전송: dex 문자열 LIVE_AI_WIFI_DIRECT_SWITCH_SUCCESSFUL, \"Wifi Direct not enabled for Live AI.\", liveAiVideoCodecReceivedForDevice, isLiveAiBluetoothReconnectionEnabled; rsys LiveaiProxy; CallControllerImpl::startLiveAiSession; liboacrair_accounts.so 0x1ff7db \"AssistantRpConnection destroyed without an explicit endCall, deferring endLiveAISession\"",
   "시작 경로: 음성(IN:START_LIVE_AI), 글래스 액션 버튼(ASSIGNABLE_ACTION_BUTTON_LIVE_AI), 앱 화면(VOICE_LIVE_AI_SCREEN, VOICE_LIVE_AI_VIDEO_BUTTON), 터치패드 탭으로 일시정지·재개",
   "리소스 문구: \"Live AI continuously uses the camera and microphone within the session…\", \"During a live AI session, you don't need to say …\", \"Tap the touchpad to pause live AI and tap again to resume\", 일시정지 후 자동 종료, 배터리·과열 시 중단, 세션 중 미디어 가져오기·업데이트·자동캡처 불가",
 ]),
 ("E13", "의도 판별·중재: RBC → FLLM → PLLM → NLU, 이후 처리 주체 선택", "관찰(문자열) / 각 약어의 정확한 뜻과 어느 모델이 어떤 라벨을 내는지는 미확인", [
   "RBC: liboacrair_accounts.so 0x2d65d4 \"Load RBC frozen mmap\"; \"Failed to load frozen RBC model; using legacy\"; \"No RBC matched\" (직렬화된 모델 파일을 mmap으로 로드)",
   "FLLM: 0x229b51 \"FLLM model ID: {}\"; \"FLLM {} metrics: prompt_tokens, reused_tokens, inference_us, prefill_threads, decode_threads\"; \"Error decoding FrameLLM classification result\"; FLLMV2_NI_THRESHOLDS; natural_invocation_vocab head → 로컬 LLM 추론으로 의도 프레임 분류",
   "비전 중재: 0x202cf3 \"Override {} to {}, because FLLM Arbiter vision score is {} smaller than {}\"; \"Found vision arbitration result in allTokenProbs/extraData\"",
   "PLLM: 0x273582 \"Consuming on-phone PLLM arbitration as primary\"; \"PLLM gate: ... isPhoneCompanion, isCompanionFirstTurn\"; \"It's On-phone LLM Comms task\"; \"speculative shadow pass, debounced to final\" (통화·메시지 작업용 폰 LLM으로 보임)",
   "NLU·대화 모델: \"AIR NLU decoupled model inference\"; \"AirDialogModel::loadModel loaded mobile module/model\"; \"DialogActionModels: loaded model on demand for task={} locale={}\"",
   "처리 주체 선택: 0x20a08e \"Checking if task can be fulfilled on-server, canFulfill = {}, reason = {}\"; \"LocalFulfillmentCenter::canFulfill\"; \"onMWALLMFulfillmentCenter::canFulfill\"; 0x315ce4 DeviceCentricWithAllServerFulfillment_PrivateSensitive; NanoCentric_ServerFulfillmentDisabled",
   "의도 라벨 표: liboacrair_accounts.so 0x36a900~0x36e100 구간에 'IN:' 라벨 89개 (IN:TAKE_PHOTO, IN:START_VOICE_MEMO, IN:START_LIVE_CAPTION, IN:START_LIVE_TRANSLATION, IN:START_LIVE_AI 0x36d670 …)",
   "서버가 온디바이스 명령을 내려보내는 경로: messenger/assistant/thrift/c0eab90c…meta  AssistantServerMessage, LiveAiOnDeviceCommand, AutoCaptureOnDeviceCommand, TeeHandleOnDeviceCommand",
 ]),
 ("E14", "마이크 스트림 처리 (디코드, 프리롤, VAD, ASR 라우팅, 로깅)", "관찰(문자열) / 오프셋 미수집(문자열 존재 기준)", [
   "수신: liboacrair_accounts.so 문자열 AUDIO_OPUS_MULTISTREAM, \"audio/opus-multistream\", \"audio/opus-mbr-multistream\", OpusMetadataToRaw, \"Drop audio chunk before stream descriptor is set\", \"Did not receive any audio chunk within {}\"; 스키마 assistant/common/c9a9…meta MicArrayMetadata, StreamingMeta",
   "디코드: \"DecodeAction: raw PCM stream, bypassing Opus decoder\", \"Failed to decode opus audio: {}, dropping {} bytes\", \"AudioSourceInputWrapper cannot change encoded-audio format: requested sampleRate…channels…encoding…\", \"AudioSourceInputWrapper::onStart, streamId={}\"",
   "프리롤·VAD: \"Fixed preroll length set to {} ms ({} bytes)\", \"VAD reset requested and APPLIED (replayPreroll={}): barge-in state is SPEECH_NOT_STARTED\", \"armAsrFromSpeechDetection: armed live turn from run {} … preroll {}\", \"Bursting buffered audio frames\", AipcVadGatedAsrInFollowupM2",
   "ASR 분기: 0x308a4a \"ASR request cannot force both local and server routing\"; 로컬: \"AudioStreamProcessor worker-thread inference failed\", N8facebook8langtech6mobile20AudioStreamProcessorE; 서버: \"RemoteServerAsrRequest requires raw PCM audio input\", DgwAudioStreamSender::connect/sendStreamRequest/write, RpAudioStreamSender::sendStreamRequest, \"Streaming raw PCM for interaction {}\"",
   "로깅: AudioLoggingActionPlan, AudioLoggingRingBufferMaxBytes, AudioLoggingInteractionAudioMaxBytes, \"[AudioLogger] LOCAL_ONLY + redaction enabled, discarding audio for: {}\", \"AudioStreamCoordinator: IsRedactionDisabled=true, ignoring LOCAL_ONLY mode change\", \"Cleared audio buffers from memory after processing\"; 스키마 InvocationData isAudioRecordingRequested",
 ]),
 ("E15", "온디바이스 VLM·LLM (오프라인·범위 밖 라우팅)", "관찰(코드 존재) / 사용 조건의 정확한 분기식과 이 폰의 모델 보유 여부는 미확인. 상세는 E16", [
   "liboacrair_accounts.so 0x1f2f5c \"Creating Omni VLM runner: model_path, tokenizer_path, temperature, topp, ml_accelerator_lib_type\"; 같은 구간에 \"Creating VLM runner\", \"Creating MultiHead runner\"",
   "0x2008c2 \"OMNI visual: starting visionGenerate for interaction {}\"; \"OMNI perf: prefill(vision+text) {} ms, {} tokens\"; \"Vision prefill consumes RGB images with 3 channels\"; \"No compatible resources for {}, OMNI_VLM cannot load\"",
   "라우팅: 0x1f26e2 \"Offline visual routing: store={} network={} route={}\" (여기서 store는 모델 저장소가 아니라 OfflineVisualQueryStore, 즉 촬영 이미지 보관소; 이전 설명을 정정); \"Offline chatbot routing: network={} route={}\"; 0x308b7c \"OnMWALLMFulfillmentCenter claiming describe-image turn for on-device visual routing\"; \"…claiming out-of-domain turn for on-device chatbot routing\"; 플래그 visualOnDeviceRouting, chatbotOnDeviceRouting",
   "가속기: \"Executorch: model is offloaded to CPU / HTP / Vulkan\", COREML_ANE_MWA(iOS용 이름), LlmApi::visionPrefill, LlmApi::visionGenerate",
 ]),

 ("E16", "온디바이스 모델의 포함 여부와 경로 D 진입 조건", "관찰(문자열·기기 상태) / 정확한 분기식은 미확인(디컴파일 전). 이 폰의 모델 보유는 간접 증거만", [
   "APK 내용: base.apk의 .bin은 최대 647KB(assets/companion-ar_pando_flatbuffer_data.bin 등)이고 .pte/.gguf/.safetensors 같은 모델 가중치 파일은 없음. split_config.arm64_v8a/en/ko에도 없음. 대형 모델은 설치 후 받는 구조로 보임",
   "모델 로드: liboacrair_accounts.so 0x1f9c6f \"[CriaHost] Loading OMNI_VLM cria for resource key {}\"; 0x34ffd0 \"No compatible resources for {}, OMNI_VLM cannot load\"; 0x34be14 \"No valid resource key found, none of the MCs for LLM is enabled\"; \"No mapping for resource key\"; \"Resource key {} not found in resources, skipping\"; SgrLlmOmniVision::getModelBudgetConfig(…, MobileConfig*); 설정 이름 source/mwa/llm_omni_vlm.cconf, mwa_omni_vlm",
   "Java 쪽 모델 받기: classes.dex RemoteAIModelDownloadWorker, classes11.dex MwaMLModelDownloader (Omni VLM을 받는 것인지는 미확인), classes6.dex ON_DEVICE_LLM_PREDICTION 등",
   "이 폰 관찰(adb): com.facebook.stella는 2026-12-15 10:19:38 신규 설치(firstInstallTime=lastUpdateTime). /sdcard/Android/data/com.facebook.stella/files·cache는 비어 있음. 내부 데이터는 비루팅이라 접근 불가(Permission denied, run-as 불가). dumpsys diskstats 캐시가 12/13 것이라 앱 용량 없음",
   "netstats(uid 10032): 설치 이후 수신 합계 약 36MB(Wi‑Fi). GB급 VLM이 앱 자체 연결로 받아졌다면 훨씬 클 것이므로 받아지지 않았을 가능성이 높음. 한계: 시스템 다운로더나 Play 경유 수신은 이 uid에 안 잡힘",
   "D 진입 정책 이름: 0x309a8c DeviceCentricWithAllServerFulfillment_NetworkStatusAndNotOnDeviceOnlyProcessing; NoDeviceCentric_NetworkStatusAndNotOnDeviceOnlyProcessing; 0x309b16 NanoCentricWithRemoteFulfillment_NotOnDeviceOnlyProcessing; 0x309b51 canLocalFulfillOrOnDeviceOnlyProcessing; AssistantRequest::getOnDeviceOnlyProcessing; 0x2192a5 \"network status: {}, connectivityMonitor: {}, onDeviceOnlyProcessing: {}\"",
   "게이트: 0x671087 \"Offline visual: gate closed (knobLatched={}, network={}, intent={})\"; \"Offline visual: deposit arm={} network={}\"; \"deposit unavailable (store={} networkStatus={})\"; OfflineVisualQueryStore.cpp(\"timed out waiting for a capture\" 0x2009d2, \"evicting abandoned entry\"); OfflineImageDecoder; \"Offline visual fulfill entered: aiPhoneCall={} workflow={}\"",
   "서버가 캡처를 소유하면 건너뜀: 0x346df7 \"Skipping on-device visual understanding because capture is server-owned\"; 0x309898 \"Skipping phone visual intent because of server processing\"",
   "답변 재생: 0x2ddfd3 \"OMNI on-device: sending pre-TTS keepalive (isFinal=false) to hold the frame turn\" → 온디바이스 답은 폰 쪽 TTS로 읽히는 것으로 보임(추정)",
 ]),
 ("E17", "Live AI 지원 판정과 지역·언어 게이트", "관찰(Java 디스어셈블 + 문자열) / 국가 목록은 서버 설정이라 앱에서 못 봄. enum 상수 짝은 <clinit> 순서 기반", [
   "classes.dex com.facebook.wearable.companion.metaai.gating.MetaAIGating: 지역 enum LX/0mn {UNKNOWN, UK, NOT_IMPLEMENTED, KR}, 개인정보 enum LX/0mw {UNKNOWN, ROW, EU}, 자격 enum LX/0nm {UNKNOWN, VOICE, CHATBOT, MULTIMODAL}",
   "지역은 국가 코드 비교가 아니라 설정 플래그 두 개(LX/0mZ.A03, A01)로 결정(A03 → UK, A01 → KR, 둘 다 아니면 NOT_IMPLEMENTED). A0B: isConsentRequiredRegion = 지역이 UK 또는 KR이거나 개인정보 상태가 EU; region_enabled = (앱 사용 가능 ∧ ¬동의필요) ∨ US 영토 동의 플래그",
   "자격: MULTIMODAL = is_chatbot_eligible ∧ is_april_ga_enabled ∧ is_mm_llm_enabled(모두 서버 설정). 하나라도 빠지면 CHATBOT 또는 VOICE로 내려감",
   "StellaAssistantSettings$create$1.BP3 (classes6.dex, 로그 태그 DeviceSpecificMetaAIGating, \"Should support Live AI: \"): 자격 == MULTIMODAL ∧ 언어(B7X: 어시스턴트 Locale → SupportedLocales) == \"en\" ∧ 기기 종류·SoC 빌드 조건 ∧ 설정 플래그 LX/0nK.A08. 언어가 en이 아니면 SoC 빌드 비교값이 Long.MAX로 들어가 항상 실패(이 빌드 기준)",
   "서버로 보내는 컨텍스트 맵(LX/Dsn.A00): live_ai_queries_eligible(=BP3 결과), live_ai_queries_enabled, live_ai_ble_only, chatbot_region_expansion_reconsent_tts_enabled_mc, chatbot_region_enter_reconsent_tts_enabled_mc, AI_LENS_USER_ENABLED",
   "네이티브: ClientDeviceContext::isLiveAiEnabled; 0x20f375 \"Invoking createStartLiveAiTask for intent\"; 0x20f3c9 \"New orchestrator enabled and Live AI MC disabled; returning unavailable response for Live AI session intent\"; 0x22507e \"Live AI not enabled, returning empty tasks. Intent: {}, liveAiEnabled: {}, isAutocaptureEnabled: {}\"; live_ai_not_enabled; wearables_hatch.live_ai_enabled_when_hatch_is_selected",
   "사용자 문구(res): \"You can turn off live AI anytime in Early Access settings\", \"Enable live AI?\"(동의 화면, 학습 사용 문구가 두 종류), \"Glasses camera unavailable. Unable to start Live AI\", \"The capture LED is blocked. Unable to start Live AI\"",
 ]),
 ("E18", "단발 질문에서 카메라 요청: 의도 분석, 캡처 요청, 사진 수신", "관찰(문자열·Java 디스어셈블) / 캡처를 실제로 시작하는 조건식과 안경 내부 동작은 미확인", [
   "옵트인: dex 설정 키 camera_use_enabled, cloud_ai_understanding_enabled; ClientDeviceContext::isCloudAiUnderstandingEnabled; 0x22b130 \"MMAI not executed since user did not opt in cloud_ai_understanding\"; res \"To ask about what you see, turn on camera use under Meta AI in device settings.\"; res \"For requests like asking about what you see, an image may be captured to help provide a response.\"",
   "카메라 없는 안경: 0x35b221 \"Audio glasses unsupported intent: {}, returning unsupported_no_camera\"; air::device::hasCamera",
   "시각 의도 분석(말하는 중, 추측성): 0x2e46c2 \"[Speculative][{}] Running optimistic-nlu MMAI speculation\", tryRunOneStepMmaiSpeculation, MmaiSpeculationUtils.cpp; 0x202f4a \"Detected speculative intent that requires visual context from {}\"; 0x21ea73 \"VisualIntentDetected received for interaction {}, requestType: {}, speculationSource: {}\"; 0x215ae3 handleAipcVisualIntent; handleRemoteCaptureIntent; 0x360f2c \"[isTakingSpeculativeCaptureAction:{}]\"; 0x27dd81 \"Fetch speculative visual context\"",
   "의도 분석(최종 단계): 0x209f66 \"UnderstandingModuleImpl : multimodalInvocationType, isOneStepMMLLMInvocation, shouldConfirmNaturalInvocation, isMkwMmai, isReminderRequest, isImageModRequest\"; \"MMAI intent check\"; 0x1fb12e \"[MMAI confirm] FLLM running in parallel with intent {}\"; \"Not a one step mmai intent\"; shouldRunTwoStepMmaiAfterNlu; \"Reminders arbiter vision score\"",
   "스키마(c9a9…meta, 필드 이름 순서 기반 추정): RemoteImageCaptureRequest ≈ {interactionId, topIntent, invocationType, useMidResForOffloadOpt, imageGlobalId, isSpeculativeWithBlurredFaces, requestType, speculationSource}; 별도 구조에 requiresOcr, requiresImageCapture, transferHighResImage; 응답 쪽에 imageUuid, captureHandle, faceBlurredImage, sanitizedImage, imageHighResUuid; 컨텍스트에 isCameraRecording, isServerUnderstandingEnabled",
   "캡처 요청 처리: RemoteImageCaptureHandler.cpp; 0x2ddbb5 \"No need to send remote image capture request to frame on first turn\" (frame은 안경을 가리키는 것으로 보임: \"image file received from frame\"); \"Already handled remote MMAI capture request, skip\"; \"Different sub interaction, skip remote MMAI capture request\"; 0x201f5f \"Remote MMAI image capture failed or timed out for interaction {}, stopping session {}\"; MC wearables_duet.mmai_image_capture_wait_timeout 0x27f95d, mmai_image_ocr_wait_timeout; \"[Image Streaming] getImage has timed out for visual context\"",
   "사진 수신(Java): classes6.dex LX/DjM.A0X \"Attempting to notify image file received from frame\" → AssistantSGClientPlatform.onImageFileReceived → MultimodalApi.onImageMetadataReceived / onImageFrameReceived(ByteBuffer, 기본 mime image/jpeg) → \"Bridged image to RemoteImageCaptureHandler\"; 매니페스트 ContentProvider com.facebook.stella.assistant.mediacaptureprovider.PendingCapturesContentProvider",
   "카메라 상태 가드: 0x21a741 \"Camera not ready for MMAI with state: {}\" 근처에 \"Glasses power not normal\", \"Glasses thermal not normal\", \"operation not executed since device is overheating\"; \"Camera is recording. Skip TAR event notification!\"; res \"The capture LED is blocked…\"",
 ]),

 ("E19", "ASR의 로컬/서버 선택, 그리고 끝점·N-best·중간 전사의 뜻", "관찰(문자열·심볼) / 선택 규칙의 정확한 분기식은 미확인(디컴파일 전)", [
   "N-best: \"ASR N-best size: {}\", \"Request to get transcript for n={}, but n-best size is {}\", \"ASR result empty nbest\", sort_nbest_list, correctNBest → 한 발화에 대해 점수순 후보 문장 여러 개를 받고, 연락처 이름 맞추기 등에 뒤쪽 후보도 씀(\"Contact-aware ASR N-best Reply decision\")",
   "중간 전사: \"Received IntermediateTranscription for interaction {}\", \"onResult: transcription='{}' durationInMs={} isIntermediate={}\", createIntermediateAsrResult, shouldProcessAsrIntermediateResult → 말하는 도중 계속 갱신되는 임시 결과(isIntermediate=true)와 확정 결과(false)",
   "끝점(endpoint): KeywordAwareTunaEndpointer(numSpeculativeEndpoints, numConfirmedEndpoints, lastSpeculativeEndpointMs, lastConfirmedEndpointMs); \"[Partial Transcription] … isSpeculativeEndpoint: {}; isConfirmedEndpoint: {}\"; \"Neural: endpointing: neuralScore, endpointScore, resetScore\"; \"VAD : Endpointing: vadScore, endpointScore, resetScore, trailingSilenceFrames\"; \"Endpointing timed out\" → 말이 끝났다고 판단하는 지점. 확정 전에 먼저 내는 '추측성 끝점'과 확정 끝점이 구분됨",
   "언어별 끝점 기준: EndpointerLocaleThresholds.cpp, rbm_asr_endpointer.locale_thresholds(서버 설정), 0x1f156f \"Applied endpointer locale thresholds for {}: abTestFeatures, eosLogPThresholdStrong, eosLogPThresholdWeak\", \"Ignoring malformed endpointer locale thresholds\"",
   "로컬/서버 선택(강제): 0x308a4a \"ASR request cannot force both local and server routing\", \"…both STITO and server routing\"; 키 use_server_asr, use_local_asr; \"Remote server ASR was requested but is not registered in this runtime\"",
   "로컬/서버 선택(설정·준비 상태): 0x1f1cd9 \"Companion processing dials for locale {}: experiment, localeList, stito, legacyRouting\"; \"Companion processing is disabled\"; 0x287148 \"Required resources are not ready, companion processing pipeline cannot start\"; \"no ASR models for locale {} found, falling back to {}\"; \"no ASR models for locale {} or fallback {}, creating disabled module\"; \"ASR resources are unavailable\"",
   "예외: 0x28c83c \"Server ASR is restricted to custom-wakeword enrollment\" (MC mwa_custom_wakeword.use_server_asr_for_enrollment, classes6.dex에도 같은 키)",
   "서버 중심 세션: ServerCentricSessionWrapper.cpp, ServerCentricArbitrationActionPlan.cpp(process SpeechDetected, publishUnderstanding(CompanionUnderstandingResult), recoverRejectedTurn(CompanionProcessingRejected, RemoteFallbackReason)); 0x1fd52b \"Received server ASR result for {}\"; \"Companion processing paused, ignoring server ASR result / on-device ASR result\"; \"Already received final, dropping ASR result\"; 스키마 companionAsrResult, useCompanionAsrResult → 폰 ASR 결과를 서버에 보내고 서버가 쓸지 정하는 구조로 보임(추정)",
   "STITO: 또 하나의 온디바이스 엔진(\"[STITO_ENDPOINT]\", stitoEos, StitoLlmApi, STITO_RTF). ASR과 의도 판별을 겸하는 것으로 보이나 약어와 정확한 역할은 미확인",
   "주의: classes6.dex의 LOCAL_ASR·SERVER_ASR_* 열거형은 음성 메모(live notes) 기능의 오류 코드라 메인 어시스턴트 근거로 쓰지 않음",
 ]),
 ("E20", "폰↔안경 메시지와 추측성 시각 의도·촬영 요청", "관찰(문자열·심볼·Java 디스어셈블) / 안경이 받은 의도 이름으로 무엇을 하는지, 첫 턴에 누가 촬영을 결정하는지는 미확인", [
   "폰 → 안경(문자열): \"send StartRemoteInteractionRequest to frame\", \"Sent FinalTranscription to frame\", 0x21ab1d \"Sent OnPhoneUnderstandingResult to Frame, interactionId, shouldApplyLogRedaction, intentName, isIntermediate\"(sessionModeId도 같은 메시지로 보냄), \"Sending PartnerFulfillmentUXMessage to Frame via IDNM\", \"VARM sent to frame\", \"Sending wake word earcon request to frames\", \"Sent LiveAiStreamInitiationAck to Frames\"; 촬영 요청은 RemoteImageCaptureRequest(E18)",
   "안경 → 폰: \"Processing MwaVoiceInteractionFulfillmentRequest from frame\", 이미지 파일(Java LX/DjM.A0X → onImageFileReceived, E18)",
   "안경의 첫 턴 처리: handleFrameFirstTurn; \"Ignoring Frame first-turn intent {} because phone owns turn zero\"; \"Dropping late frame first-turn intent {} after companion advanced beyond it\"; \"Frame first-turn {} completed, opening speech detection gate\"; \"No need to send remote image capture request to frame on first turn\"(E18) → 첫 턴 의도는 안경이 먼저 처리하는 경우가 있고, 그때는 폰이 촬영 요청을 따로 보내지 않는 것으로 보임(추정)",
   "추측성 감지 코드(모두 폰 앱의 liboacrair_accounts.so): RbcActionSpeculator.cpp, RbcActionSpeculationEngine.cpp, MmllmSpeculationHandler, MmaiSpeculationUtils.cpp, UnderstandingModuleImpl(0x202f4a 로그가 속한 함수는 UnderstandingModuleImpl 데이터 근처); \"[Speculative][{}] Handle speculative endpoint.\", \"Running optimistic-nlu MMAI speculation\", \"Stop speculative NLU process because of the multimodal intent\", \"Reusing intent from speculative understanding for the same transcription\", 0x2f300c \"Skipping speculative handling because resolvedIntent is null\", 0x345525 \"Multimodal triggered via speculation or double-press, no confirmation required\"",
   "VisualIntentDetected는 서버와 주고받는 스키마가 아니라 폰 런타임 내부 이벤트: facebook::air::engine::VisualIntentDetected(채널 메시지), UnderstandingAction::process(VisualIntentDetected const&)가 소비",
 ]),

 ("E21", "의도 판별·중재 상세: 층별 역할, 모드, 최종 처리 주체 선택", "관찰(문자열·심볼) / 약어 풀이(RBC·STITO)와 층 사이의 정확한 호출 순서는 미확인", [
   "RBC: \"Using RBC rules for language {}\", \"Successfully loaded RBC rules, number of rules\", \"[RBC_DEBUG] Tokenization / Automaton: {} matches / Scoring {} RBC matches / {} matches dropped by constraints\", createClassifierFromRbcText, 예측기(rbc::Predictor, BIO 태깅)와 주석기(Annotator); 0x211c2e 규칙을 굳힌 frozen 모델을 mmap으로 로드; 0x1fb399 \"RBC matched for ASR {} best hypo, intent {}\"; isOneStepRbcIntent; 언어별 번들(\"no RBC models for locale {} found, falling back to {}\", \"SgrRbc::classify called on disabled SgrRbc … returning empty result\"); RbcOodBypassPolicy.cpp(설정 JSON 배열의 발화를 OOD 등으로 다시 매핑: \"RBC OOD bypass remapped intent\")",
   "FLLM = Frame LLM: 0x2f574c \"Running Frame LLM and RBC for NLU task in parallel\", \"Frame LLM Task Created\", \"Error decoding FrameLLM classification result\"; 폰 앱 안에서 로드·실행(CriaHost, \"Attempting to load HTP FLLMv2\", libQnnHtpV75Skel); 결과에 vision score 포함; \"FLLM intent is {}, rbcDetectsCommsOrTar is {}, fllmDetectsCommsOrTar is {}\"; \"replacing FLLM intent with NLU intent {}\"; FLLMV2_NI_THRESHOLDS(자연 호출 임계값)",
   "vision score와 임계값 3구간: \"[Reminders] … keeping or changing it to IN:CAPTURE_REMEMBER because FLLM arbiter vision score {} exceeds high threshold\" / \"…overriding intent to IN:CAPTURE_REMEMBER with confirmation flag because … score is between thresholds\" / \"Downgrading NLU predicted {} to {} because … at or below low threshold\"; \"Skipping MultiModal arbitration because the length of the utterance is shorter than the threshold\" (0x21f6ad); \"Skipping MultiModal arbitration for golf intent\"",
   "PLLM(폰 LLM): 0x273582 \"Consuming on-phone PLLM arbitration as primary\"; MC wearables_smart_comms.phone_llm_arbitration_enabled / _primary / _primary_optimistic_on / _ni_thresholds / _ood_thresholds / _context_window_size / _kv_prefix_reuse_enabled; \"arbitration_comms_reply\" · \"arbitration_comms_no_reply\"(자기 중재 토큰); SmartReplyHandler; \"[PLLM] Contact call overridden to OOD: score={}, cutoff={}\"; 프롬프트에 Llama 3 채팅 템플릿 문자열(모델 계열은 추정)",
   "STITO: StitoArbitrationMode {FllmOnly, StitoOnly, StitoPrimary, StitoFllmNlu}; MC wearables_smart_comms.stito_arbitration_mode; 0x20d6e0 \"Stito Arbitration Mode: {}, runStito, runFllm, useStitoAsPrimary, useStitoPrimaryAndFllmNlu\"; \"[STITO] Built arbitration intent frame: intent, domain, comms, vision\"; \"Decoded comms tool call: tool, intent, domain\"; 오디오 스트림을 직접 받음(StitoAudioStreamHandler) → 음성에서 의도 프레임·툴콜까지 만드는 엔진으로 보임(추정)",
   "주연 교체: \"[PLLM] FllmV2 primary: consuming PLLM NLU intent frame\"; \"PLLM-primary produced no frame, FLLM fallback disabled -- resolving via RBC-or-OOD (expected)\"; \"FLLM-v2 fallback disabled in primary mode -- terminating to OOD (mimics FLLM deprecation)\"; 열거값 FLLM_PRIMARY, STITO_PRIMARY → FLLM에서 PLLM·STITO 쪽으로 옮겨 가는 중으로 보이며 어느 모드가 켜지는지는 서버 설정",
   "NLU·대화 모델: \"OD-NLU intent {}\"(온디바이스 NLU), \"AIR NLU decoupled model inference\", \"DialogActionModels: resolving MBD configs for locale {}\", \"Resolving nluxmbd models for locale {}\", \"Disabling NLU delegation since alarms and reminders are not supported in i18n OD NLU\"; 마지막 대비: 0x28b7be \"RBC and NLU/FLLM returned null intent, returning OOD intent\"; \"Fulfilling intent {} goes to OOD, remote fulfillment\"; OnMWALLMFulfillmentCenter가 OOD 턴을 온디바이스 챗봇으로 가져가는 경우(E15)",
   "N-best 연동: ContactAwareNBestDecision {KeepOriginal, Promote, Ambiguous}; \"Arbitration Classification for ASR best: {}. Score: {}\"",
   "폰 중재 전체의 on/off: \"Phone companion arbitration off for locale {}\"; \"Phone companion arbitration for interaction {}: resourcesReady: {}, locale: {}\"; \"Phone companion arbitration failed for interaction {}, keeping the session's route\"",
   "처리 주체 선택: 0x219187 \"handleAipcArbitrationFinish: interactionId, intent, shouldFulfillOnServer, shouldFulfillOnWearable, isCurrentTurnUsingHandwriting\"(서버·웨어러블 선택); \"Checking if task can be fulfilled on-server, canFulfill = {}, reason = {}\"; \"task {} can {}be fulfilled on-device, returning LocalFulfillmentCenter::canFulfill\"; 정책 이름은 E16",
 ]),

 ("E22", "ASR 로컬·서버 병행 가능성과 로컬 ASR 리소스 다운로드 경로", "관찰(문자열·디스어셈블리) / 병행 시 어느 결과를 채택하는지, 리소스의 정확한 구성은 추정·미확인", [
   "병행 처리 흔적: \"Received server ASR result for {}\", \"Already received final, dropping ASR result for {}\", \"Companion processing paused, ignoring server ASR result / ignoring on-device ASR result\"(둘 다 같은 처리기로 들어옴); \"Sending CompanionProcessingRejected event\"; ServerCentricArbitrationActionPlan::recoverRejectedTurn; \"Server-centric arbitration started for session {}, useCase {}\"; 0x1fd54d",
   "오디오를 서버로 보내는 쪽: \"sending asr data to server via BufferedAudioStore\", RemoteServerAsrRequest(원본 PCM 필요), \"[Server Asr] send failure because of: {}\"; 로컬 ASR은 OnDeviceAsrSession(별도 경로)",
   "단독 강제 제약: \"ASR request cannot force both local and server routing\"; \"Server ASR and Stito do not support ASR capture acknowledgements\"; \"Server ASR is restricted to custom-wakeword enrollment\"",
   "리소스 단위 = '기능(feature)': com.meta.constellation.feature.air.language_<로캘> (한국어는 language_ko_kr, live_mode_ko_kr, llm_comms_ko_kr), 그 밖에 translation_*, ngtts_tiso_*, stito_*, phone_wakeword_en_us, llm_omni_vlm 등 약 198개 ID(classes10.dex와 native 문자열); native에 로캘별 기능 ID 표(예: 0x1de0c6)",
   "다운로드 관리자(Java): com.facebook.wearable.companion.air.resourcecontroller.AirResourceController — 단계(stage) 리소스 조회 실패 시 프로덕션을 확인(\"Stage resource query failed … checking production\"), 리소스마다 everstore 핸들(Meta 파일 저장소)로 .zip을 받아 풀고, 내구성 있는 WorkManager 작업으로 재시도, \"Insufficient storage for AIR resource download\", \"Failed to read available storage; deferring AIR downloads\", 완료·실패·취소 상태와 소요 시간을 로그, 안 쓰는 리소스는 정리(\"AIR resource cleanup deleted {} resource entries and {} download-cache entries\"; 페어링 상태가 바뀌었거나 다운로드 중이면 정리 건너뜀)",
   "native 사용 측: \"[prefetch][start] Prefetching ASR\" / \"[prefetch][done] Prefetching ASR done\"(\"Prefetching ASR failed due to {}\"), \"Updating ASR model to isEager=true, prewarming ASR model\", \"no ASR models for locale {} found, falling back to {}\", \"No ASR models found for locale '{}'. Available resources: {}\", \"Required resources are not ready, companion processing pipeline cannot start\", \"Resources not ready for {}: notifying the user\", \"Missing ASR resource manager\"; 자원 GC: wearables_air_resource_download.resource_gc_delete_enabled, \"resource GC tracked/expired/deleted\"",
   "사용자 화면 문자열: \"On-phone download\", \"Your phone must be connected to the internet to download new languages.\", \"There was a problem downloading the language you selected. You can try again or continue in English.\", \"You're not on Wi-Fi. This language download can be large and may use a lot of mobile data…\", \"To continue, download the required resources in Meta AI glasses updates page.\" (언어 다운로드는 안경 쪽과 폰 쪽 둘 다 있음)",
   "다른 배포 경로(별개): MwaMLModelDownloader(캐시 폴더 mwa_ml_hub_models)와 RemoteAIModelDownloadWorker(Edge ML Hub, MD5 검증, \"Insufficient disk space\")는 별도 모델 배포 경로이며 ASR 리소스 경로와는 다른 기능용으로 보임(추정). 반면 커스텀 웨이크워드 화면의 CustomWakewordViewModel.ensureAsrModel은 AirResourceController를 호출함(디스어셈블리로 확인: 이미 있음 already_present / 셀룰러 차단 cellular_blocked / 다운로드 실패 download_failed 분기, 진행률 표시)",
 ]),

 ("E23", "서버와 폰의 턴 경쟁: 폰 판별이 서버 전송을 막는가", "관찰(문자열) / 어느 모드에서 어느 쪽이 쓰이는지, 서버 전송을 건너뛰는 조건은 미확인", [
   "폰이 '선점(claim)'하는 구조: \"Cannot claim unknown phone turn {}\", \"Keeping correlated server turn {} for phone claim {}\", \"Keeping newer server turn {} over stale phone claim {}\", \"Keeping active phone turn {} over superseded phone claim {}\", \"Retiring turn [server]{}, the active phone turn owns it\", [Event][CompanionPhoneTurnClaimResult]…claimed:{}, phone_claim_retained_server_turn / phone_claim_activated_phone_turn / phone_claim_discarded_as_stale; 0x290fdc ; MC wearables_duet_sci_arbitration.phone_claim_blocklisted_intents(폰이 선점할 수 없는 의도 목록)",
   "중재자: xplat/air/session/arbitration/ActiveTurnArbitrator.cpp; \"Phone turns not admitted, dropping the response message for {}\", \"Dropping TTS for turn [{}]{}, server turns not admitted\", \"Dropping recovery {} because its server turn was not admitted\", \"Active turn arbitrator is not ready, drop tts for {}\", \"Phone turn {} was not activated, stopping the session\"",
   "서버가 폰을 거절: \"Server turn {} has a CFC rejection\", \"Received CFC rejection, stopping interaction\", \"Server turn {} is the second consecutive CFC rejection, stopping session {}\", \"dropped - server rejected the speech\"(CFC 약어는 코드에 풀이 없음); DDSCScoreHyp \"CFC positive/negative rule … dd_score … threshold\"(규칙과 점수 기반 판정으로 보임)",
   "실행 경쟁: \"Currently already processing server response, dropping local fulfillment response\"(서버가 이미 응답 중이면 로컬 실행 응답을 버림); \"Forwarding server yield after init-turn arbitration timed out for {}\"; \"Skipping phone visual intent because of server processing\"; \"Skip MMLLM confirm: server centric mode\"",
   "서버 오디오 송신: ServerAudioSink(\"ServerAudioSink created. sampleRate, numChannels, kFrameTime, enableBuffering, wakewordAdmission\", \"ServerAudioSink dropped {} audio frames before first byte sent\")",
   "서버 상호작용 시작을 건너뛰는 분기가 존재: NewSubInteractionAction(xplat/air/engine/system/actions/NewSubInteractionAction.cpp)이 \"send StartRemoteInteractionRequest to server for: {}\" / \"send StartRemoteInteractionRequest to frame for: {}\" / \"Skipping server StartRemoteInteractionRequest for interaction: {}\"(0x215aa1) / \"sessionConnectionHubRef is null for interaction {}, skipping server StartRemoteInteractionRequest\" 중 하나로 갈라짐(함수 0x1546ad8, 코루틴이라 조건 변수 의미는 미확인); 별도로 \"OnDeviceSessionStart: passthrough session {} skips the PLLM\"",
   "세션 중심 모드: ServerCentricSessionWrapper / \"Server-centric session {} shouldIgnoreCompanionFirstTurn={} reason={}\" / DeviceCentricWithAllServerFulfillment_* / NoDeviceCentric_* / NanoCentricWithRemoteFulfillment_*(E16) / MC wearables_ai_frame_simplification.phone_arbitration_prefer_passthrough — 어느 세션이 어느 모드가 되는지는 서버 설정",
   "STITO의 입력: StitoAudioStreamHandler(\"prefillAudioChunk failed for chunk\", \"decodeAudioStream started listening for request\"), \"[STITO_ENDPOINT] decodeAudioStream completed\", \"[AsrAction] STITO voice bounds … stitoEos\", \"useStito requested but StitoLlm loader is not available, falling back to regular ASR\", \"STITO comms locale {} not in supported locales\" → 음성에서 받아쓰기·끝점·통화/메시지 툴콜까지 내는 온디바이스 LLM으로 보임(추정, 약어 풀이 없음)",
 ]),

 ("E24", "폰 ASR을 켜는 조건과 서버로 가는 오디오의 제어", "관찰(문자열·스키마 필드명) / 각 제어가 발동하는 조건은 미확인", [
   "폰 처리(컴패니언 처리) 게이트: isSciCompanionProcessingEnabled(xplat/air/interaction_manager/utils/InfraArbitrationUtil.cpp, 0x34c203), 로그 \"Companion processing dials for locale {}: experiment, localeList, stito, legacyRouting\"(0x1f1cd9); MobileConfig wearables_ai_phone_call.sci_companion_processing_locales / sci_companion_processing_experiment_locales / sci_companion_processing_mkw / sci_companion_processing_disable_mkw / sci_enable_<로캘>; \"Companion processing MobileConfig unavailable\", \"Companion processing resource lookup failed\", CompanionProcessingResourceReadiness.cpp → 언어 목록에 들어 있고 리소스가 준비돼야 폰 ASR 파이프라인이 시작됨(기본값 자체는 서버 설정이라 알 수 없음; 설정 접두어 wearables_ai_phone_call은 통화 기능에서 출발한 이름으로 보임)",
   "서버로 보내는 오디오: xplat/assistant/oacr/interaction/audio/ServerAudioSink.cpp — \"ServerAudioSink created. sampleRate, numChannels, kFrameTime, enableBuffering, wakewordAdmission\"(0x216e22), bufferFrame, \"Wakeword audio buffer limit reached; dropping held audio\"(0x2da6ad), \"ServerAudioSink dropped {} audio frames before first byte sent\", \"ServerAudioSink replaced a {}-byte record with {} silent frames\"; 별도로 [AudioLogger] \"Sent {} bytes of audio to server for interactionId\"는 canLogAudioToServer(동의) 조건의 로깅 업로드로 보임",
   "서버 오디오 보류·재개·중지: AudioStreamControlActionPlan(companion_processing/action_plans/AudioStreamControlActionPlan.cpp)이 CompanionProcessingStart · PrivacySensitiveTaskDetected · CompanionProcessingSucceeded를 처리하고 메시지 ServerRecoveryAudioHoldRequested / ServerRecoveryAudioHoldReleased를 씀; \"Paused server audio of relayed turn {} on the frame's {}\", \"Resumed server audio of relayed turn {}: the frame's request kept the session\"; 함수·필드 이름 stopAudioStreamToServer, sendAudioAndTranscriptionToServer, clientDoesNotSendAudioToServer",
   "서버 복구(recovery): \"Dropping recovery {}: no audio control held server audio\"(0x2da439), \"Timed out establishing the recovery connection.\", \"Timed out waiting for the server recovery response.\", admitServerRecoveryTurn, \"Dropping transcription init-turn recovery {}: session is no longer idle\"(오디오가 아니라 전사로 복구하는 경로로 보임, 추정), ServerCentricArbitrationActionPlan::recoverRejectedTurn(…, RemoteFallbackReason) → 폰이 거절·실패한 턴을 서버가 이어받는 경로. 이 보류는 서버 중심 세션이 이미 서버로 오디오를 흘리는 경로와는 별개로 보이며 어느 세션에서 쓰이는지는 미확인",
   "이벤트 스키마(assistant/reasoning_events/2971…meta)에 interactionId, asrTokens, transcriptionLength, transcriptionConfidence, clientDoesNotSendAudioToServer, domain, utterance, onDeviceCureState, rawArbitrationToolCall 같은 필드 → 폰의 전사·판별 결과를 서버 쪽 이벤트로 올리는 구조로 보임(서버가 이를 답변에 쓰는지, 로깅뿐인지는 미확인)",
   "세션이 두 갈래로 공존: (a) 서버 중심 세션 — ServerSessionConnectionActionPlan이 \"Server-centric connection starting for session {}\"(0x201d07)로 세션 연결 허브(SessionConnectionHub)를 만들고, 허브의 setupAudioStreamHandler가 ServerAudioSink를 만들어 오디오를 서버로 스트리밍(0x1b41064 함수); (b) 온디바이스 엔진 세션 — \"AIR Engine is enabled, starting on device session\"(0x2e6778) / \"AIR Engine is disabled\", 직전 로그 \"companionProcessingEnabled: {}, is3pPassthrough: {}\" → 컴패니언 처리가 꺼져 있으면 온디바이스 엔진이 시작되지 않음. 두 세션이 함께 있을 때 ServerCentricArbitrationActionPlan이 CompanionProcessingRejected를 받아 서버 복구를 맡고, \"Retiring turn [server]{}, the active phone turn owns it\"로 서버 턴을 접음(E23). 서버 허브가 없으면 \"sessionConnectionHubRef is null … skipping server StartRemoteInteractionRequest\" 및 복구 실패 사유 no_connection_hub",
   "서버 오디오 일시 중지: pauseServerAudioForFrameComms(0x1fceae) — \"Paused server audio of relayed turn {} on the frame's {}\", \"Not pausing server audio for the frame's {} on turn '{}': finishing={}, hub={}\", \"Frames rejected the wake word before sending audio\", \"Frames rejected the wake word of session {} before its audio arrived\" → 안경이 처리하는 통화·메시지(frame comms) 턴이면 서버 오디오를 멈추고, 웨이크워드 거절 시 오디오를 보내지 않음. 즉 서버 중심 세션에서는 기본적으로 서버로 오디오가 흐르다 특정 턴에서 멈추는 구조로 읽힘(추정)",
   "첫 턴 복구와 '서버에 맡긴 턴' 실패: recoverFirstTurnIfServerSilent — \"Server started no turn for first turn {}, recovering on the server, speech {} to {}\"(0x1fec70) (서버가 첫 턴을 시작하지 않으면 폰이 발화 구간 시작~끝을 들고 서버로 복구); \"Server unavailable for the first turn\", \"Server did not handle a turn left to it\", playErrorOnRejectedTurn, \"Phone turn {} was not activated, stopping the session with {}\" (폰이 서버에 맡긴 턴을 서버가 처리하지 못하면 폰이 대신 처리하지 않고 오류를 안내하는 것으로 읽힘); 서버 연결 준비 전 버퍼링: \"SessionConnectionHub is not ready for interaction {}\", \"Buffered wakeword verification for session {} because no connection hub is ready\", stopped_during_hub_creation, \"RP never connected before ack timeout\". 해석: 서버 복구는 폰 실패 → 서버(recoverRejectedTurn)와 서버 침묵 → 서버 재요청(recoverFirstTurnIfServerSilent) 두 방향이 있고, '오디오 보류'는 서버 연결·웨이크워드 승인 전 버퍼링(ServerAudioSink)이 확인되는 부분이며 ServerRecoveryAudioHold의 정확한 역할은 미확인",
   "입력 종류 구분(관찰+추정): 오디오를 그대로 받는 것 = VAD/끝점, 웨이크워드 재검증의 미니 ASR(KeywordVerificationComponent), 폰 로컬 ASR, STITO(StitoAudioStreamHandler), 서버 전송; ASR 텍스트를 받는 것 = RBC, FLLM, PLLM, NLU(로그가 \"ASR {} best hypo\" 단위, 프롬프트 문자열 입력). STITO는 받아쓰기도 내므로 STITO가 켜진 세션에서는 STITO가 ASR을 대신하는 것으로 보임(\"useStito requested but StitoLlm loader is not available, falling back to regular ASR\")",
 ]),

 ("E25", "판별기들이 겹치는 부분과 세대가 섞여 있다는 단서", "관찰(문자열) / 세대 순서와 현재 켜진 조합은 추정·서버 설정", [
   "자연 호출(NI): \"Natural invocation is rejected, not running visual understanding\"(0x30e494), \"Confirm natural invocation\", \"Multimodal natural invocation confirmation triggered\", MC mmai_natural_invocation, wearables_smart_comms.message_recall_natural_invocation, 임계값 표 FLLMV2_NI_THRESHOLDS(assistant_fllm.fllm_v2_ni_thresholds)와 PhoneLlmArbitrationNiThresholds(wearables_smart_comms.phone_llm_arbitration_ni_thresholds) → FLLM과 PLLM 둘 다 NI 점수를 냄. 웨이크워드·버튼 없이 말을 건 경우로 읽히지만(대조: \"Multimodal triggered via speculation or double-press, no confirmation required\") 정의는 코드에 없음(추정)",
   "TAR: \"TAR event notification\", AgentAddTimeTarPhone / AgentCancelTarPhone / AgentQueryTarPhone, SL:TAR_COUNT_QUERY, IN:GET_TIMER → 타이머·알람·리마인더로 보임(추정, 약어 풀이 없음). RBC·FLLM이 통화 또는 TAR로 판단하면 NLU를 건너뜀(\"Skip running NLU model: mrbcDetectsCommsOrTar, fllmDetectsCommsOrTar, shouldSkipRunningNLU\")",
   "PLLM의 용도: 통화·메시지 중재·실행 외에 \"Share location: PLLM not ready, returning OnDeviceNotReady error\", \"PLLM voice message task admission\", \"[AssignableStoriesPLLM] …structured_media_tool=true\" 흔적; buildIntentFrameFromPhoneLlm, parsePhoneLlmToolCall",
   "겹치는 기능: 의도 프레임 생성(RBC·FLLM·NLU·PLLM·STITO 모두), 통화·메시지 감지(RBC·FLLM·PLLM·STITO), 시각 필요 판단(FLLM vision score, STITO stito_is_vision, 중재 프롬프트의 vision 점수), 슬롯 추출(NLU, STITO의 SL:CONTACT·SL:CONTENT_EXACT, FLLM 프레임), 받아쓰기(ASR, STITO)",
   "세대가 섞여 있다는 단서: \"[PLLM] primary: no frame produced, falling back to classic decoupled NLU\"(0x366579), \"FLLM-v2 fallback disabled in primary mode -- terminating to OOD (mimics FLLM deprecation)\", \"PLLM-primary produced no frame, FLLM fallback disabled -- resolving via RBC-or-OOD (expected)\", \"[STITO] Primary mode but no arbitration data available…, will fall back to RBC/OOD\", StitoArbitrationMode {FllmOnly, StitoOnly, StitoPrimary, StitoFllmNlu}, 열거값 FLLM_PRIMARY·STITO_PRIMARY, MC phone_llm_arbitration_primary, fllm_v2_use_rollout_model, 'experiment' 항목(E24) → 같은 일을 하는 구세대(RBC+NLU 'classic', FLLM)와 신세대(PLLM·STITO primary)가 서버 설정으로 번갈아 켜지거나 폴백으로 공존하는 구조로 보임. 세대 순서는 이름에서 읽은 추정",
 ]),

 ("E26", "판별 모델의 포함 여부·로드 시점·크기 단서·호출 순서", "관찰(APK 파일 목록·문자열) / 모델 크기와 기능 ID 대응은 미확인·추정", [
   "APK에 가중치 없음: base.apk 모델성 자산 중 최대가 assets/companion-ar_pando_flatbuffer_data.bin 647,848B, 그다음 mwa-fb-android_pando_flatbuffer_data.bin 133,944B, pca*.bin 약 82KB, mode_selection_ml_params.bin 47KB, hatchling_phone_offline.bin 11KB 등; split_config.arm64_v8a.apk(172MB)는 liboacrair_accounts.so 46.9MB(코드)와 libexecutorch.so 5.8MB 등 라이브러리; .pte/.gguf/.onnx/.tflite 없음, 파일 이름에 rbc·nlu·fllm·stito·pllm이 들어간 것 없음. 단 .so 안에 작은 모델이 내장됐을 가능성까지는 배제하지 못함",
   "리소스 키로 받아 쓰는 흔적: \"Prefetching RBC model key: {}\", \"no RBC models for locale {} found, falling back to {}\", \"SgrRbc::classify called on disabled SgrRbc (no RBC bundle for device locale or en_US fallback)\", \"Resolving nluxmbd models for locale {}\", \"FLLM model ID: {}\", \"[AB testing] readiness[{}]: resource {} not on disk -> NOT READY\", \"[CriaHost] Loaded resource: {}, sha1hash: {}\", \"baselineLiveModeResource: {}, perLocaleLiveModeMbdResource: {}, pllmResource: {}, stitoPolicy: {}, stitoResource: {}, stitoReady: {}, sciReady: {}\"; 기능 ID 후보(E22): language_<로캘>, llm_comms_<로캘>, stito_comms_*, stito_i18n, llm_minymal, llm_consolidated_experimental, llm_omni_vlm 등(어느 ID가 어느 모델인지는 이름 기반 추정)",
   "실행기(러너): xplat/cria/core/runner/Llama3Runner.cpp — \"Creating LLaMa runner: model_path, tokenizer_path, unknown_token_id, input_pruned_vocab_path, output_pruned_vocab_path, temperature, topp, verbose, isLlama4\"(0x1f8da7) (어휘를 줄인 Llama 계열 모델로 보임); \"Llama3Runner::load() model took {} ms\"; PLLM 함수에서 Llama 4 스타일 채팅 템플릿 문자열 <|header_start|>user<|header_end|> … <|eot|> 와 출력 형식 tool(name='…'), photo_capture='…', out_of_domain, genPllmRawOutput, greedy_divergence_score; 중재 LLM은 토큰 확률에서 점수를 읽음(\"Found vision arbitration result in allTokenProbs, score\", natural_invocation_vocab)",
   "크기: 앱에서는 알 수 없음(서버 리소스). 단서는 화면 문구 \"Language and voice updates can be up to 100MB.\"(안경 쪽 업데이트 문맥으로 보이며 폰의 AI 리소스와 같은지는 미확인), 런타임 로그 \"Loaded mmap-backed frozen RBC model, mapped bytes: {}\", \"mmap planned buffer[{}]: {} MB (on-demand, not committed)\", \"FLLM {} metrics: prompt_tokens, reused_tokens, inference_us…\"가 실행하면 찍힘. 폰용 가속 라이브러리 libQnnHtpV75Skel, libSnpeHtpV75Skel 포함",
   "로드·언로드 주기: OnDeviceSessionStart(리소스 확인 → \"schedule resource to initialize models\" → \"release resource when models finish initialization\"), \"Required resources are not ready, companion processing pipeline cannot start\", prefetch 함수들(\"[prefetch][start] Prefetching ASR\", \"prefetching LLM model\", \"Prefetching STITO LLM\", \"[prefetch][start] Prefetching Fulfillment Phone-LLM\", \"Prefetching NGTTS\"), \"LLM model isEager: {}\", \"Updating ASR model to isEager=true, prewarming ASR model\", 계산 자원 임대와 하트비트(\"Cannot allocate compute resource for STITO\", \"[STITO] Compute resource heartbeat failed\", \"Ungating compute resource allocation for session {}\"), 세션 끝에 \"unloading PLLM\", \"PLLM model unload failed at SCI session end\", \"PLLM unload deferred because the model is busy\"; 가중치 재배열 캐시(packed cache): \"PackedWeights [{}/{}] opt-in: mmap_packed_weights_mc\", \"packed-cache cleanup: candidates {}, deleted files {}, deleted bytes {}\" → 앱 시작 때 상시 로드가 아니라 세션 단위 로드로 보이며 디스크에 파생 캐시도 생김",
   "호출 순서: 한 발화의 최종 전사 처리 함수(NluModuleImpl.cpp, 함수 0x16c013c)에서 \"RBC Task Created\", \"Running Frame LLM and RBC for NLU task in parallel\"(RBC·FLLM 병렬) 다음 \"Skip running NLU model: mrbcDetectsCommsOrTar, fllmDetectsCommsOrTar, shouldSkipRunningNLU\" 또는 \"Running decoupled NLU model for ASR {} best hypo\" (NLU는 그 뒤, 조건부), \"RBC matched, run model for utterance embedding\"; 병합 후 \"replacing FLLM intent with NLU intent {}\"; 투기적 패스: \"on-phone PLLM speculative pass superseded by the committed final\"(0x2f75d7), \"PLLM gate: speculative primary pass, PhoneLlmArbitrationPrimaryOptimisticOn={}\", \"[STITO] maybe_comms: speculatively overriding intent frame on partial pass\", \"[PLLM] primary: speculative pass superseded\"; 실행 단계: OnMWALLMFulfillmentCenter \"At the start of this turn, before running PLLM: fllmIntent={}, pllmTask={}, isParallelFulfillment={}\"(0x1ec458) → FLLM 의도가 먼저 정해진 뒤 PLLM 실행 단계가 이어짐; 모드: StitoArbitrationMode(FllmOnly·StitoOnly·StitoPrimary·StitoFllmNlu)",
 ]),

 ("E27", "핫워드 검증 시점·서버 오디오 보류·오디오 점유", "관찰(문자열·dex 호출) / 글래스 펌웨어 쪽 1차 감지는 앱에 없어 미확인 / 의도 해석은 추정", [
   "폰에는 상시 핫워드 감지 API가 없음(E2). 폰 쪽 검증은 글래스가 세션을 시작한 뒤에 돈다: StartSession.enablePhoneWakewordVerification_, StellaAssistantStreamManager(\"new assistant stream created, stream id\", \"Can't accept the stream, not the active device\", maybeValidateWakeWord, \"Wake word validation not required.\", FdM \"Wake word not found, closing stream.\"), 네이티브 KeywordVerificationComponent(미니 ASR, \"verify() needs non-empty request and device ids and an audio input\"), \"ASR keyword not verified, end session\", \"Frame release '{}' resolved to train {} (min {}), sends wakeword verification={}\"(글래스 펌웨어 버전에 따라 검증 신호를 보냄), \"Frames rejected the wake word before sending audio\" → 1차 감지는 글래스 쪽이고 폰은 스트림이 오면 그 앞부분을 다시 확인하는 구조로 읽힘",
   "검증 결과의 전달: sendWwVerificationToServerIfReady(0x218260) \"Waiting for wakeword verification signal: {}\", \"No need to wait for WwVerificationComplete: {}\", handleWwVerificationTimeout, \"WwVerificationComplete not received: {}\", \"Sending WwVerificationComplete: {}\", \"terminal wakeword verdict sent to server\"; 서버 연결 전에는 \"Buffered wakeword verification for session {} because no connection hub is ready\" 로 보관; \"[prefetch] Skipping LLM + TTS prefetch during interaction start: gated to WW verification\" → 검증 통과 전에는 선행 로드도 미룸",
   "서버 오디오 보류(1): ServerAudioSink가 wakewordAdmission=켜짐이면 웨이크워드 승인 전 오디오를 버퍼에 보관(\"ServerAudioSink created. … enableBuffering: {}, wakewordAdmission: {}\", \"Wakeword audio buffer limit reached; dropping held audio\"(0x2da6ad), \"ServerAudioSink dropped {} audio frames before first byte sent\"). 승인되면 보관분부터 보내고, 거절되면 보내지 않음. 보관 한도를 넘기면 버림. 이유는 코드에 적혀 있지 않음 — 오탐 오디오를 서버로 보내지 않으려는 설계로 읽힘(추정)",
   "서버 오디오 보류(2) — 폰이 턴을 맡을 때: AudioStreamControlActionPlan이 ServerRecoveryAudioHoldRequested/Released로 서버 오디오를 붙잡았다가, 폰이 거절·실패(CompanionProcessingRejected)하면 풀어 서버가 이어받음. 복구 함수(0x150a4d0, ServerCentricArbitrationActionPlan.recoverRejectedTurn)의 포기 사유: server_recovery_not_allowed, plan_stopped, no_connection_hub, audio_hold_released, audio_hold_not_accepted, session_not_idle, turn_not_admitted, another_turn_active, \"Dropping recovery {}: no audio control held server audio\", \"its audio hold was released during the join\", \"wake-word rejected={}\", \"Refusing recovery turn … its start of speech predates the active turn\" → 보류분이 없으면 복구도 못 함. 복구 때 \"recovering on the server, speech {} to {}\"처럼 발화 구간을 지정함",
   "세션 중에도 웨이크워드 확인이 완전히 꺼지지는 않음(barge-in): \"VAD barge-in: useET={}, modelKey={}\", VadOnlyBargeInDetector / VadAndAsrBargeInDetector, \"Gating barge-in {}: no wakeword detected, isIntermediate={}\"(0x1f2b9b), \"Barge-in turn {} final ASR: speechDetectedMethod, wordCount, utteranceDuration, startsWithWakeword\", \"Passing barge-in gate {}: final result is a bare stop keyword\", \"Releasing barge-in gate {}: turn {} closed without a response\", KeywordAwareTunaEndpointer::bargeInTimeMs / wakeWordModelDurationMs, \"false barge-in detected, consecutive count\", \"Cancelling session due to consecutive silence false barge-ins\" → 응답이 나가는 동안에도 오디오 스트림이 이어지고 끼어들기 감지기가 돈다. 웨이크워드를 요구하는 것은 모든 끼어들기가 아니라 일부 턴(서버 중심의 최종 PLLM 턴, 응답 전 턴)으로 읽힘. 이전 판의 '끼어들기는 웨이크워드/정지어일 때만 통과'는 과일반화여서 정정함(상세는 E28)",
   "마이크 점유: 어시스턴트 경로의 마이크는 글래스에 있고 폰은 스트림을 받음 — setAudioStreamRequired, setCompanionAudioStreamExpectedForInit, SessionConnectionHub.applyAudioStreamMode, \"Using AIDL AudioStreamer input adapter\", \"Multi-device routing: request from '{}' does not match active device '{}', skipping interaction\". 폰 AudioRecord 호출처는 dex에서 Homer 기능(LX/J5Y: \"routeMicToGlasses: BT SCO routed=%b\", \"homer_\"), 카메라 캡처 AAC(LX/LMY, CAAudioRecorder), 음성 메모/통화용 MediaRecorder·WebRtcAudioRecord로 분리돼 있음; 어시스턴트 네이티브 경로에서 AudioRecord 직접 호출은 찾지 못함(미발견일 뿐 부재 증명은 아님)",
   "별도 기능 Homer(문자열상 대여 안경·Q&A로 보임, 추정): HomerForegroundService(마이크형 포그라운드 서비스), WakeWordManager.launchListenLoop — 폰이 BT SCO로 라우팅한 마이크를 \"homer_wakeword\" ASR로 계속 받아 \"hey meta\"류 변형(hey meta/metta/meda)을 전사에서 찾는 청취 루프, \"wake word within cooldown; ignoring\"(3000ms), \"too many rapid restarts; backing off 2000ms\". 메인 글래스 어시스턴트 경로와는 클래스·서비스가 분리돼 있어 같은 동작으로 보면 안 됨",
   "세션 슬롯 점유(실시간 통화형 세션): LiveAiRpSdkBridge(classes9)의 시작 거절 사유 문자열 \"Phone call holds the call slot.\", \"LST session has priority.\", \"Mnemo session has priority.\", \"parallel SCI already active\", \"Another session owns RTC signaling.\", \"duplicate local call id\", pending_start_superseded; 사용 케이스 문자열 live_ai:, mnemo → Live AI·Mnemo·LST·전화가 하나의 통화 슬롯을 두고 우선순위로 경합하는 구조(각 조건의 방향은 일부만 확인). 응답 음성 쪽 점유: ResponseAudioAdmission.cpp, \"Response audio holder changed for interaction {}\", \"Another active turn kept ownership over phone interaction {}, yielding its response audio\", \"Preempting in-flight TTS stream before partner result TTS\"",
 ]),

 ("E28", "끼어들기(barge-in) 동작", "관찰(문자열·함수 구성) / 임계값 의미와 게이트 적용 범위는 추정 / 서버 턴의 끼어들기와 횟수 기준값은 미확인", [
   "모듈·모델: Vad4BargeInDetectorModule(xplat/sgr/ml_service/modules/bargein) — 설정 vad_bargein_config.json(Vad4BargeInConfig), 모델 vad_model.pte(ExecuTorch, PySpeechEncoderModelET et_chunk_size) 또는 vad_jit.pt, \"VAD barge-in: useET={}, modelKey={}\"(0x1f65098 함수); 언어 리소스에서 로드: \"no ASR models for locale {} found, falling back to {}\", \"no ASR models for locale {} or fallback {}, creating disabled module\", \"Barge-in config is empty\", \"VAD barge-in detection not enabled, returning false\"; SimpleNeuralEndpointer 쪽 \"Configuring VAD Barge-in detector, scoreThreshold={}, resetThreshold={}\"(0x1f72050), \"Run SimpleNeuralEndpointer for VAD Barge In\"; \"VAD model has {} ms lookahead; start of speech is reported that much earlier and barge-in latency that much longer\"",
   "상태기계(RTTI 열거값): BargeInState = SPEECH_NOT_STARTED, SPEECH_STARTED, DETECTED, WAIT_ASR_CONFIRM, CANCELLED; \"Send new BargeIn state =\", \"Potential barge-in detected: bargeInTimeMs =\"(1단계), \"Barge-in detected: bargeInTimeMs =\"(2단계), SpeechDetectedMethod = BargeIn / AsrConfirmed; \"VAD reset requested and APPLIED (replayPreroll={}): barge-in state is SPEECH_NOT_STARTED\"(0x3749e9), \"VAD reset requested but SKIPPED because barge-in state is not SPEECH_NOT_STARTED (state={})\"",
   "감지기 두 종류: createBargeInDetector(0x1f693f4) \"Creating VadOnlyBargeInDetector\" / \"Creating VadAndAsrBargeInDetector\" — VadOnly: smoothingWindowMs, vadProbThreshold, successRateThreshold, enableRmsCondition, rmsThresholdDbfs; VadAndAsr: vadGated{SmoothingWindowMs, VadProbThreshold, SuccessRateThreshold} + vadOnly{…}; MC wearables_ai_phone_call.vad_only_vad_prob_threshold, vad_gated_vad_prob_threshold, vad_start_of_speech_threshold, wearables_ondevice_bargein.vad_exp_enabled; updateVadGatedVadProbThreshold(0x1f6b5e0) \"vadGatedVadProbThreshold ({}) is lower than startOfSpeechThreshold ({}). This may cause barge-in state disorder.\" 해석: gated = ASR 확인을 거치는 경로라는 것은 이름과 WAIT_ASR_CONFIRM 상태에서의 추정",
   "낮은 확신 처리: handleLowConfidenceBargeIn(0x1935344) \"VAD detected speech\", \"max_vad_prob\", \"Low confidence barge in detected, starting ASR for speech confirmation\"(0x2e4428), \"startOfSpeechMs is not valid for wait_asr_confirm\", maybeFireHighConfidenceSpeechDetection; OnDeviceAsrSession.armAsrFromSpeechDetection(0x1936e48) 사유 vad_high_confidence / vad_low_confidence_confirmation, \"ignored non-VAD reason {} from run {}\"; waitForVadBargeInDetection(0x1f705b0) \"Timed out while waiting for VAD barge-in {}\", \"Stream closed without VAD barge-in detected\", \"VAD barge-in detection not completed\"",
   "재생 중지: AipcSpeechDetectedHandler.cpp handleAipcSpeechDetected(0x1547d48) \"SpeechDetected received\" → sendBargeInTtsStop(0x15479c8) \"sent TtsControl to interrupt interaction: {}, speechDetectedMethod: {}, bargeInLatencyMs: {}, bargeInInteractionId: {}\"(0x227e17); \"no matching sub interaction or active TTS, skip TtsControl\", \"Ignoring SpeechDetected: no TTS to interrupt yet; barge-in turn creation is gated upstream in AsrAction\", \"Ignoring SpeechDetected for final PLLM turn\", \"User interrupt barge-in\", \"Local barge-in\", closeCurrentOnUnifiedLocalBargeIn, \"Barge in case, skip closing stream\"(MwaVoiceInteractionCloseRequest 처리), \"UnifiedTtsPlaybackGate is on without an ITtsPlaybackController; local barge-in keeps the legacy close\"",
   "웨이크워드 게이트(조건부): AsrAction.cpp gateSpeechDetection(0x192c29c) \"Holding SpeechDetected for run {}: in-flight turn needs a wakeword-led barge-in\"(0x2e9ad4), \"Deferring SpeechDetected: must clear wakeword gate\", StartListeningDeferral = BargeInWakeword / SpeechConfirmation; \"Gating barge-in {}: no wakeword detected, isIntermediate={}\", \"Barge-in turn {} final ASR: speechDetectedMethod, wordCount, utteranceDuration, startsWithWakeword\", \"Passing barge-in gate {}: final result is a bare stop keyword\", \"Releasing barge-in gate {}: turn {} closed without a response\", \"Skipping ASR after {}: newer interaction {} holds a barge-in awaiting its wakeword\"; markServerCentricFinalPllmTurn \"Final PLLM turn {} requires a wakeword to barge in\"(0x192f52c); reportGatedRunDropped(0x1924d88) 필드 gate_reason, last_pllm_turn, unresponded_turn, spoke_into_reply, dropped_results, final_received, run_start_to_reply_ms, speech_into_reply_ms + \"Gated barge-in {} kept speaking into reply audio\"; \"Reply audio for {} started while barge-in {} is still gated\"; MC sci_comms_improvements.disable_barge_in_on_final_comms_turn. 해석: 웨이크워드 요구는 일부 턴(서버 중심 최종 PLLM 턴, 응답 전 턴)에 한정된 것으로 읽힘(gate_reason 값 이름에서의 추정); 그 밖의 턴 규칙은 미확인",
   "오탐 처리: SubInteractionManager.cpp closeCurrentSubInteraction(0x1b52888) \"False barge-in detected, consecutive count: {}\", \"Non-false-barge-in close, resetting consecutive count from {}\", closeFalseBargeInSubInteraction, \"no matching sub-interaction for false barge-in close\", \"False barge-in: Silence\", \"override to no earcon for WW barge-in silence\"; 연속 무음 → \"Received consecutive silence, stopping session\", \"Cancelling session due to consecutive silence false barge-ins\"(0x1537434, 0x1540804 두 함수); 횟수 기준값은 미확인",
   "오탐의 정의: 사유 문자열 \"False barge-in: Silence\"(0x1b4f2a8) — 끼어들기로 시작한 서브 인터랙션이 무음으로 끝난 경우. 닫는 경로가 둘: closeFalseBargeInSubInteraction(끼어들기 뒤 무음)과 closeSilenceSubInteraction(일반 침묵). 침묵 판정: AipcSilenceDetectionActionPlan이 \"Arming silence timer: {}\"로 타이머를 걸고 \"Silence timeout reached, injecting IN:SILENCE turn for interaction {}\"로 침묵 턴을 주입; 타이머 취소 조건 \"Non-empty CompanionAsrResult\", \"AsrStartListening received\", \"SpeechDetected received\", \"HANDWRITING_WON received, cancelling silence timer\". 연속 횟수는 SubInteractionManager가 증가(add 1)시키고 \"False barge-in detected, consecutive count: {}\"로 기록, 연속 무음 처리 함수(0x1537434)는 \"Received consecutive silence, stopping session\"만 수행 — 기준 횟수를 비교하는 코드는 이 두 함수에서 찾지 못함(미확인). 원인(소음·재생음 유입 등)은 코드에 없어 추정",
   "서버 턴 경로: processStartOfUserSpeechServerMode(0x15b7484) \"Received StartOfUserSpeech for interaction {}\", \"no current sub interaction, ignore start of user speech\", \"sent TtsControl to interrupt interaction:: {}\"(3P passthrough면 StartRemoteInteractionRequest도 보냄), sendStartOfUserSpeech(\"send StartOfUserSpeech for interaction {}\"); ActiveTurnArbitrator.recordServerTurnInterruption(0x1519ad0) \"Turn [{}]{} is not activated, the frame stopped it\", \"Retiring turn [{}]{}, the frame stopped it and it is not held\", \"Turn … was interrupted before its TTS reached the frames\", \"Dropping TTS for turn … the frame stopped it\"; 폰 VAD 경로(AipcSpeechDetectedHandler)는 \"Ignoring SpeechDetected: no playing phone turn TTS to interrupt\"로 폰 턴 TTS만 대상; NewSubInteractionAction \"Local barge-in\" 시 \"Interrupted server tts: {}\"(closeCurrentOnUnifiedLocalBargeIn). 서버 중심 세션의 최종 PLLM 턴만 웨이크워드 규칙 확인(위). StartOfUserSpeech를 누가 만드는지(안경/서버)와 서버 쪽 끼어들기 판단은 미확인",
   "Vad4BargeInDetector 구조(층별): ① runtime_vad/Vad4BargeInDetectorModuleWrapper.cpp(run·cleanup, 설명자 전 청크 버림, \"VAD barge-in detection returned {}\") → ② ml_service/modules/bargein/Vad4BargeInDetectorApi·Module.cpp(비동기 잡 \"Job successfully completed / failed with exception / was cancelled\", \"vad4BargeInDetector.startRunning\", getStartOfSpeechMs·getBargeInLatencyMs·getLatestVadProb, 리셋 \"replayPreroll\", 임계값 갱신) → ③ langtech/bargein/Vad4BargeInDetectorWrapper·VadModel·Deque.cpp(VadModelContext, PySpeechEncoderModelET: \"loaded from IOBuf with {} state tensors, chunkSize=\", initLookahead, VadProbSmoothingDeque: windowSize_, vadProbThreshold_, successRateThreshold_ + enableRmsCondition·rmsThresholdDbfs) → ④ Vad4BargeInDetector.cpp(sendBargeInState: folly 채널 BargeInState, \"Potential barge-in detected\" → \"Barge-in detected\" 두 단계 + avgRmsDbfs·bargeInLatencyMs). 별도로 SimpleNeuralEndpointerWrapper가 runVadBargeInDetector·waitForVadBargeInDetection으로 같은 종류의 감지기를 구동하는 경로가 있어 두 경로 중 실사용은 미확인",
   "부가 규칙·계측: MC sg_partner_ecosystem.aipc_keep_forward_music_on_barge, keepForwardMusicOnBarge, \"Post-barge music keep-forward gate result\"(gate_enabled, eager_already_delivered), AipcKeepForwardMusicOnBarge; \"Assigning Utterance = Cancel for Stop Intents using MKW_BARGE_IN/Gesture etc.\"; 계측 barge_in_latency, barge_in_start_ms, bargeInLatencyMs, KeywordAwareTunaEndpointer::bargeInTimeMs",
 ]),
 ("E29", "입력 오디오 버퍼 처리", "관찰(문자열·함수 구성) / 버퍼 크기·한도 값은 서버에서 내려오는 값이라 앱에서 확인 불가 / 일부 연결 순서는 추정", [
   "프레이밍·입구: EncodedAudioFrameAdapter.cpp(0x1bedb00) \"encoded_audio_frame_adapter: frame={}, inputChunkBytes={}, payloadBytes={}, bufferedBytes={}\", \"invalid payload length={}, bufferedBytes={}; dropping buffered stream data\"; \"Opus frame size {} exceeds self-delimiting maximum {}\"; AidlDeviceConversion.cpp \"Using AIDL AudioStreamer input adapter\"(0x2b90dc)",
   "지터·유실 계측: ConsoleJitterLogger.h \"jitter report at {}: ema, mvAvg, avg, max, occurred, interactionId\", BtJitterTrackerGroup, \"bt_keep_alive_jitter: sourceTs receiverTs nonce\", ASR 로그 \"media_jitter / wallclock_jitter / voice_start / voice_end\", \"Connection connected. Frame drops - Video: {}, OCR: {}, Audio: {}\", \"Did not receive any audio chunk within {}\"",
   "엔진 입력 대기 버퍼: ActionPlanManager.cpp onAudioChunk(0x1942344) \"ingestor not ready, skipping live audio chunk (buffer size: {})\", \"feeding audio buffer (size: {})\", \"No audio ingestor, audio buffer size: {}\" → 입력부가 준비되기 전 오디오를 임시 버퍼에 두었다가 준비되면 공급하는 구조로 읽힘(정확한 분기 조건은 미확인)",
   "디코드: OpusAudioDecoder.cpp convertOpusToRawAudio(0x1987fa8) \"Haven't received streamDesc to initialize decoder, {} bytes buffered\", \"Failed to decode opus audio: {}, dropping {} bytes\", \"received invalid audio chunk with length {}\", \"received invalid audio chunk with size {} timestampMs {}\", resetDecoder \"cannot reset decoder - streamDesc is not set\"; VAD·끝점 래퍼는 \"Drop audio chunk before stream descriptor is set\"(Vad4BargeInDetectorModuleWrapper.cpp, SimpleNeuralEndpointerWrapper.cpp)",
   "프리롤·ASR 가동: OnDeviceAsrAudioInput.cpp setFixedPrerollDuration(0x1988838) \"Fixed preroll length set to {} ms ({} bytes)\", MC wearables_ai_phone_call.phone_asr_preroll_audio_duration; startListeningOnMainThread(0x19892bc) \"startListening, requestId: {} supersedes active request: {}\", \"…dropped, input closed after it was queued\", \"stopListening, requestId: {} is not current request id\"(낡은 중지 무시); armAsrFromSpeechDetection \"merged … into pending context, preroll {}\", \"promoted live turn preroll from run {} to at least {}\", \"armed live turn … without widening preroll\"; resetSpeechDetectorNoPreroll \"Requesting VAD reset with no preroll\", MC reset_preroll_ms",
   "ASR 입력 자르기: VoiceOnlyTuna.cpp(0x246d330) \"Detected voiceStartMs and/or voiceEndMs, cutting the incoming audio based on AsrRequest\", \"Unable to set 'endTimestampForWakeWord' and 'voiceStartMs/voiceEndMs' at the same time due to conflict behavior.\", \"Voice start {} is greater than voice end {}.\"; \"[AsrAction] STITO voice bounds for {}: stitoEos, eosMediaMs, voiceStartMs, voiceEndMs, utteranceMs\"; SpeakerIdLib \"Resetting wake word audio buffer\"",
   "STITO 청크: StitoAudioStreamHandler.cpp \"audio_chunk_ms metadata ({}) does not match expected {}ms\", \"{} bytes remaining (less than full chunk), padding with zeros\"(0x23c215c), \"Leading silence cleared: dropped %u silent chunks before first speech\"(0x23c557c), \"prefill_audio_chunk: encoder KV full at audio_encoder_pos_ (max_context_length); caller should endpoint.\", \"[STITO] Model not in listening state (state: {}), dropping audio for request\", \"Model is paused before follow-up recovery, dropping audio\", \"[STITO_RTF] summary: chunks, mean_infer, max_infer, mean_rtf, slow_chunks, large_gaps, mean_gap\"",
   "서버 전송 버퍼: ServerAudioSink.cpp — setupAudioStreamHandler(\"Setting up audio stream handler. Sampling rate, Encoding\") → \"ServerAudioSink created. sampleRate, numChannels, kFrameTime, enableBuffering, wakewordAdmission\"; bufferFrame(0x1b5deb4) \"Wakeword audio buffer limit reached; dropping held audio\"; burstBufferedFrames(0x1b5e044) \"Bursting buffered audio frames\"; sendToConnection(0x1b5e168) \"ServerAudioSink audio frame: timestampMs, prevTs, frameDurationMs, kFrameTime\"; notifyFirstAudioByteSent(0x1b5ddf0) \"dropped {} audio frames before first byte sent\"; setConnection(0x1b5e490) \"oldFramesDropped, oldDroppedAudioDurationMs (NOT reset; kept monotonic across the session so it stays in sync with MwaAudioTracker recv_cum)\"; \"getDropAudioAwareMediaTimeInfo: lastWordsEndTime, adjusted, framesDropped, droppedAudioDurationMs\"; AudioStreamControlActionPlan.captureDeferredCutoffTelemetry(0x1533038) \"Deferring audio cutoff snapshot: {}, buffered server frames: {}\" / \"Deferred audio cutoff snapshot: {}, real server frames: {}, audio duration: {}, last server frame: {}\"",
   "로깅 링버퍼: AudioLoggingActionPlan.cpp(0x1983348) \"[AudioLogger] Config: interactionMaxBytes={}, ringBufferMaxBytes={}, ringBufferDuration={}\"; MC wearables_ai_audio_logging.ring_buffer_max_bytes / interaction_audio_max_bytes, extend_audio_logging_ms, \"MobileConfig {} exceeds max {}; clamping to max\"; TimestampedAudioBuffer.cpp \"timestamps must be non-decreasing\"; \"Evicting oldest entry with no metadata yet\", \"Evicting entry {} despite having metadata\"; \"AsrStartListeningAudio …audioStart: {}ms\", \"AsrStopListening …audioEnd: {}ms\"; \"Dropping the audio due to time limit {} for key {}\" / \"count limit for key {}\"(0x1b14bbc); \"Pending upload queue at capacity ({}), uploading … now instead of holding it to session stop\"(0x19849b8); \"LOCAL_ONLY + redaction enabled, discarding audio\"; MwaCanceledTaskBuffer \"interaction has both per-turn and shared audio; uploading per-turn only\", \"SKIPPED audio upload … no stream descriptor available\"; 업로드는 canLogAudioToServer 등 조건을 통과할 때만; \"c50 fulfillment … not loggable (suppressionReason, canLogAudioToServer, piiIntent, internalNerfModeEnabled); suppressing the audio log and blocking the on-device path\"(c50 경로 한정, 의미 미확인)",
 ]),
 ("E30", "세션 유지·종료·타임아웃 조건", "관찰(문자열·함수 구성·상수 1개) / 시간 값은 대부분 서버에서 내려오는 값이라 앱에서 확인 불가 / 안경 쪽 종료 시계는 앱 밖", [
   "용어: '서버에서 내려오는 값이라 앱에서 확인 불가' = MobileConfig 키 이름만 앱에 있고 값은 서버가 내려줌. '분석에서 못 찾음' = 코드에 있을 수 있으나 이번 정적 분석에서 찾지 못함. 두 가지를 섞지 않고 구분해 적음",
   "폰 침묵 타이머: AipcSilenceDetectionActionPlan.cpp armSilenceTimer(0x153c398) \"Arming silence timer: {}\" — 함수 시작부에서 6000(0x1770)을 타이머 인자로 스택에 저장(ms로 보면 6초). 이 값을 설정이 덮어쓰는 코드는 앞부분에서 분석에서 못 찾음. onSilenceTimeout(0x153c5fc) \"Silence timeout reached, injecting IN:SILENCE turn for interaction {}\". 취소 조건: \"Non-empty CompanionAsrResult, cancelling silence timer\", \"AsrStartListening received\", \"SpeechDetected received\", \"HANDWRITING_WON received\". 침묵 턴 종료: FinalizeResponseAction.cpp(0x19657e4) silence_termination / \"silent termination\" / \"no tts and no action on silent turn\". 끼어들기 직후 타이머가 다시 걸리는 시점은 분석에서 못 찾음",
   "ASR 타임아웃: Asr.cpp decodeCaptured(0x23981fc) \"asr timeout {}, cancelling\", \"asr finalize timeout {}, cancelling\", 서버 ASR \"sgserver ASR timed out after {}\". 제한 시간은 코드 상수가 아님: decodeCaptured 안 타임아웃 경로(0x23981fc~0x2398e94, finalize 0x2399308)에 ms 리터럴이 없어 호출자가 넘기는 값으로 읽힘. 어느 설정 키에서 오는지는 분석에서 못 찾음(timeoutMs·finalizeTimeoutMs·stallTimeoutMs 같은 필드 이름은 있으나 연결은 못 확인)",
   "끼어들기 대기·연속 오탐: waitForVadBargeInDetection은 시간 초과 시 '아님'(대기 시간 값은 분석에서 못 찾음). VAD 확률 임계값은 MC(wearables_ai_phone_call.vad_*_threshold) — 서버에서 내려오는 값이라 앱에서 확인 불가. 연속 오탐 종료: \"Cancelling session due to consecutive silence false barge-ins\"(0x1537434, 0x1540804 두 곳), \"Received consecutive silence, stopping session\". 횟수는 SubInteractionManager.closeCurrentSubInteraction(0x1b52888)이 세고(add 1, \"consecutive count: {}\"), 세션을 멈추는 함수(0x1537434)는 개수를 비교하지 않고 받은 이벤트의 플래그 필드만 보는 것으로 읽힘(추정). 기준 횟수를 비교하는 코드는 분석에서 못 찾음(코드 상수인지 서버 값인지 불명). 같은 계열 정지 사유로 \"Received two consecutive CFC rejections, stopping session\"도 있음",
   "후속 질문 창: FrameSessionLifetimeManagementActionPlan.cpp maybeSendFollowUpWindow(0x14b14f8) \"Follow-up window of {} starts for interactionId: {}; the glasses hold the session for {}; no keep-alive of its own until new activity\". 창 시작 보류 조건: \"the session is in Live AI\", \"interactionId: {} is playing\", \"a playback hold … is active\", \"the glasses are responding\", \"a local task owns the mic\", \"a keep-alive lease … is renewing\". restartFollowUpWindow / dropFollowUpWindow / endQuietPeriod(\"Follow-up window of interactionId: {} ended by {}\"), 이벤트 ProactiveFollowUpWindowRequested. 길이: configuredFollowUpWindow, MC wearables_proactive_events.ima_follow_up_window_ms · ica_follow_up_window_ms — 서버에서 내려오는 값이라 앱에서 확인 불가(키가 일반 후속 질문용인지 선제 알림용인지는 이름만으로 구분 못 함)",
   "재생 유지: startPlaybackHold/endPlaybackHold \"Playback hold #{} started for interactionId: {}, source: {}, lease: {}, cap: {}\", PlaybackHoldCapReached, \"TtsController idle without a completion\"(PlaybackHoldIdle). MC wearables_ai_connectivity.playback_hold_enabled / playback_hold_max_seconds / playback_hold_lease_seconds — 서버에서 내려오는 값이라 앱에서 확인 불가",
   "keep-alive 임대: publishKeepAlive(0x14add00) \"Publishing KeepWearableAirSessionAlive, reason: {}, interactionId: {}, timeout: {}, replacesDeadline: {}, seqNo: {}\"; WearableKeepAliveLease.cpp(0x1f1b638) created(maxTimeout) / \"timed out\" / \"is renewing\" / released; WearableKeepAliveFloor.cpp(DeviceEventForwarderImpl 0x18d97c0) \"Raising forwarded KeepWearableAirSessionAlive lease, reason: {}, durationMs: {} -> {}\"; KeepAliveSender.cpp(0x1b4cd10) \"Timeout reached, stop sending KeepAliveEvent\"; \"OMNI on-device: sending pre-TTS keepalive (isFinal=false) to hold the frame turn\"; \"OMNI on-device: no keepalive available … the frame may close the turn before the answer\"; MC frame_keep_alive_first_delay — 서버에서 내려오는 값이라 앱에서 확인 불가",
   "안경 쪽 종료 시계: 앱에는 안경이 세션을 닫는 시계 코드가 없고 \"the glasses hold the session for {}\" 문구만 있음 — 안경 펌웨어에 있어 이 앱에서 확인 불가(후속 질문 창 뒤에 안경이 닫는다는 것은 추정)",
   "Live AI 연결·배터리: restartConnectionStuckWatchdog(0x1b276ac) \"arming stuck watchdog for session: {}, timeout: {}, stuck reconnects so far: {}\", \"reconnect is disabled by config\"; MC live_ai.connection_stuck_backoff_ms / connection_stuck_connected_grace_ms / device_context_ack_timeout_ms — 서버에서 내려오는 값이라 앱에서 확인 불가; liveAiBluetoothReconnectionTimeoutMs; \"RP never connected before ack timeout of {}\"; 배터리 문구 \"{live_ai_or_chat} stopped. Battery too low…\", live_ai_battery_half; live_ai_pause_nudge / live_ai_pause_timeout은 이벤트 식별자만 확인(동작·시간은 분석에서 못 찾음)",
   "종료 사유 열거형(앱 Java, 클래스 LX/FdQ, classes6 0x72ae..~): UNKNOWN, RUNTIME, NETWORK, TIMEOUT, EXISTING_INTERACTION_ACTIVE, MIC_STILL_ACTIVE, MIC_NOT_AVAILABLE, AUDIO_START_TIMEOUT, MIC_ALREADY_OCCUPIED, AUDIO_CLOSED_PREMATURE, SUCCESS, SYSTEM_CANCEL, WW_REJECT, USER_CANCEL, WW_BARGE_IN, MKW_BARGE_IN, USER_INTERRUPT_BARGE_IN, HINGE_CLOSE, DOFF, LOW_BATTERY, THERMAL_THRESHOLD, PHONE_CALL, PAUSED_TIMEOUT, HIGHER_PRIORITY_APP_LAUNCH_PREEMPT, HIGHER_PRIORITY_AUDIO_INTERRUPT, SESSION_TIMEOUT, SUB_INTERACTION_TIMEOUT, MAX_CONSECUTIVE_SUB_INTERACTION_TIMEOUT, MSS_INACTIVITY_TIMEOUT, MSS_START_TIMEOUT, LIVE_AI_SERVER_PAYLOAD_STALL/INITIATION_TIMEOUT/HEALTH_UPDATE_TIMEOUT, FALSE_BARGE_IN, CFC_REJECTED, CONSECUTIVE_FALSE_BARGE_IN, CROSS_TALK_TRIGGERED, CONSECUTIVE_CROSS_TALK, AI_HOME_TIMEOUT, INACTIVE_DEVICE, SILENCE_TRIGGERED, PREVIOUS_TTS_RESUMED, REGRETTABLE_NETWORK, NON_REGRETTABLE_NETWORK, NON_REGRETTABLE_BLUETOOTH, COMPANION_APP_UNREACHABLE, CONSECUTIVE_SILENT_INTERACTIONS 등(이름만 확인). 클래스 이름이 난독화되어 정확한 의미·발생 주체는 분석에서 못 찾음. PREVIOUS_TTS_RESUMED가 있어 오탐 뒤 이전 TTS 재개 경로가 있을 수 있음(이전 판 '재개 코드 못 찾음'은 확정이 아님). 네이티브 쪽에서는 이 이름들의 문자열이 거의 안 보이고(IN:CROSS_TALK 의도 라벨만 확인) 변환 위치는 분석에서 못 찾음",
   "그 밖의 중단 조건: 정지·취소 의도(IN:STOP, IN:CANCEL, IN:STOP_SESSION, IN:STOP_LIVE_AI …), \"IN:STOP received while media is playing\", 끼어들기 게이트 \"Passing barge-in gate {}: final result is a bare stop keyword\", \"Assigning Utterance = Cancel for Stop Intents using MKW_BARGE_IN\"; ActiveTurnArbitrator \"the frame stopped it\"; \"Another active turn kept ownership over phone interaction {}, yielding its response audio\"; \"PLLM turn {} superseded by {}\", \"Retiring phone ASR turn {} superseded by external resolved intent\"; \"Preempting in-flight TTS stream before partner result TTS for interactionId: {}\"; LiveAiRpSdkBridge 거부 사유(\"Phone call holds the call slot.\" 등); \"reconnecting for session: {} with a sub-interaction still open; the turn will not be resumed\"; 수신 통화 안내 \"Say 'cancel' or tap to dismiss\"·터치패드 수락/거절",
 ]),
 ("E31", "시각 의도 선판단 모델, 사진·Live AI 영상 품질 값", "관찰(문자열·함수 구성·바이트코드 상수) / 어느 모델이 시각 의도를 냈는지와 기본 해상도·fps는 앱에서 확인 불가·분석에서 못 찾음", [
   "시각 의도 선판단은 폰 안에서 부분 전사로 미리 돌리는 '추측(speculative)' 경로: liboacrair_accounts.so 0x1908d48 executeMmaiOptimisticNlu \"[Speculative][{}] Running optimistic-nlu MMAI speculation\"(IN:IMPLICIT_CAPTURE_DESCRIBE_IMAGE 라벨 포함, 낙관적 온디바이스 NLU), 그 안에서 tryRunOneStepMmaiSpeculation(0x192299c, MmaiSpeculationUtils.cpp) \"Detected speculative intent that requires visual context from {}\"; 호출처는 0x1908d48과 0x1903d60(\"take_photo_mmai\", 부분 ASR 결과 처리). 별도 시각 전용 모델 이름은 못 찾음 — 판별기 계열(NLU, 한 단계 MMAI 의도)이 낸다고 읽힘",
   "관련 후보: RbcActionSpeculator.cpp(create: Tokenizer·MlRuntime·MobileConfig, \"SgrRbcApi loaded\") 규칙 기반 추측기, MmllmSpeculationHandler; 시각 의도에 쓰이는지는 분석에서 못 찾음. 확정 단계의 vision 신호는 FLLM arbiter vision score와 STITO stito_is_vision/fllm_vision_conf(E21). 폰 내부 이벤트 VisualIntentDetected(requestType, speculationSource)의 speculationSource 열거값 목록은 분석에서 못 찾음(RemoteMmaiSpeculationSource 열거형 이름만 확인)",
   "Live AI 영상 형식: classes7.dex StartMmaiSessionCallback(LX/HEU) updateVideoFormat — 안경에 보내는 항목 codec, width, height, frameRate, iFrameInterval, bitRate, captureFrameRate, livePreviewWidth, livePreviewHeight(LX/HEh VideoFormat), 그리고 pollingThreshold \"3000\", fpsThresholdRatio \"0.8\", stepDownLadderString·stepUpLadderString(LX/HEu의 MC 값, 서버에서 내려오는 값이라 앱에서 확인 불가). 기본 해상도·fps 숫자는 앱 코드에 없음(서버 설정 또는 안경 쪽)",
   "말 시작 시 해상도 상승: \"Start of user speech received, increasing video resolution.\" 뒤 현재 비트레이트(LX/HEh.A00)가 250000(0x3d090) 미만이면 requestHigherResFrame — 상수 720(0x2d0)·960(0x3c0)과 비트레이트 200000(0x30d40, 로그 \" and highResBitrate 200000\"), 현재 네트워크 속도를 로그에 함께 찍음. 가로·세로 순서와 정확한 분기 의미는 못 확인(추정)",
   "단발 사진: RemoteImageCaptureRequest에 useMidResForOffloadOpt, 전송 구조에 transferHighResImage, 응답에 imageHighResUuid; MC assistant_on_hn.mmai_imagine_use_mid_res_images, assistant_on_hn.imagine_mid_res_on_speculative_path, sg_health_ai_nutrition.use_mid_res_capture, assistant_on_sn.mmllm_model_heic_image_quality(서버에서 내려오는 값). 사진의 가로·세로 픽셀은 앱 코드에 상수로 없음 — 앱에서 확인 불가",
   "혼동 주의: device_settings_video_resolution·preferred_video_frame_rate_mode·resolution_and_framerate 같은 설정 화면 문자열은 안경 영상 녹화 설정이며 Live AI 스트림과는 별개로 보임(추정)",
   "Live AI 켰을 때와 아닐 때: 단발 사진은 mid-res·high-res 플래그 방식, Live AI는 영상 스트림에 형식 지정과 품질 단계 조절 방식. 정확한 해상도·fps는 안경이 있어야 로그로 확인(체크리스트 Q16·Q17)",
 ]),
 ('E32', '마이크·소리·카메라 스펙(개수, 형식, 채널, 압축, 노이즈 제거, 해상도·fps)', '관찰(문자열·클래스 구성·바이트코드 상수·앱 리소스 문구) / 마이크 개수·샘플레이트·채널·카메라 기본값은 앱 코드에 없음(스트림 헤더·서버에서 내려오는 값·안경 쪽) / 외부 공개 정보는 따로 표시', ['마이크 개수: 앱 리소스 영어 문구 "Featuring an iconic design, upgraded 12 MP camera and five-mic system. Plus powerful new features, including Meta AI and live streaming."(어느 기종 소개인지는 문구에 없음)가 \'마이크 5개\'를 말함. 코드에 마이크 개수 상수는 분석에서 못 찾음. 외부 공개 정보: Ray-Ban Meta(Gen 2) 제품 페이지가 \'Custom 5-mic Array\'로 소개', "마이크 위치 목록: 자바 클래스 com.facebook.assistant.common.MicArrayMetadata(번역 쪽은 com.meta.smartglass.translation.MicArrayMetadata: micPlacement·encoderType)와 위치 열거형(classes11 LX/TWs) — UNSPECIFIED, RIGHT_NOSE, LEFT_NOSE, RIGHT_ARMPIT, LEFT_ARMPIT, RIGHT_TEMPLE, LEFT_TEMPLE, RIGHT_LOGO, LEFT_LOGO, CONTACT, NOSE, LEFT_MID_TEMPLE, LEFT_FRONT_TEMPLE, RIGHT_FRONT_TEMPLE, RIGHT_MID_TEMPLE, RIGHT_TUSK, LEFT_TUSK, CAMERA, LEFT_TOP_TEMPLE, RIGHT_TOP_TEMPLE, LEFT_BOTTOM_TEMPLE, RIGHT_BOTTOM_TEMPLE(값 1~21). 여러 기종이 공유하는 이름 목록으로 보여 '이 안경의 마이크 개수'는 아님(추정). 코 마이크 관련: NOSE_MIC_BLOCKED·NOSE_MIC_OCCLUSION 알림, noseMicOcclusionTuning Min/MaxEligibleSocBuild", "안경→폰 소리 형식 이름: liboacrair_accounts.so 0x14a0224 MIME 표 — audio/opus-demo, opus-mbr-multistream, opus-metadata, sain-multi-channel-with-active-speaker, raw, opus-4b-le, nose-mic-with-raw-with-active-speaker, wav, opus, mpeg, raw-with-active-speaker, opus-celt, opus-multistream, mp4a-latm. 변환기 이름 RawWithActiveSpeakerToOpus·RawWithActiveSpeakerToRaw·RawWIthActiveSpeakerToOpusStreaming·NoseMicWithRawActiveSpeakerToOpus(+Streaming)(문자열 풀 0x7af3c4~, 호출처는 분석에서 못 찾음). '말한 사람(active speaker) 표시'가 붙은 묶음과 '코 마이크+일반 소리' 묶음이 있다는 이름만 확인", '압축: Opus. 수신 AUDIO_OPUS_MULTISTREAM(liboacrair_multimodal_mwa.so 0x3f380), 디코더 OpusAudioDecoder·OpusMultiStreamDecoder("DecodeAction: raw PCM stream, bypassing Opus decoder" — 원본 PCM이면 디코드 생략), 폰 쪽 인코더 OpusMultiStreamEncoder(opus_multistream_encode, accounts 0x279cc88)와 OpusMBRMultiStreamEncoder(0x279c6cc·0x279c7a8, 자체 구분(self-delimiting) 패킷 "Opus frame size {} exceeds self-delimiting maximum {}"). 인코딩 샘플레이트 제한 문구 "Sample rate out of supported range [8000-48000] Hz!". 프레임 길이·비트레이트·복잡도 숫자는 분석에서 못 찾음', '샘플레이트·채널 값의 출처: 스트림 시작 때 오는 AudioInputStreamDesc가 정함 — "Getting AudioInputStreamDesc: type {} and sampling rate {} and streamId {}", "received streamDesc, encoding: {}, sampleRate: {}", 그 전 조각은 버림("Drop audio chunk before stream descriptor is set", "Haven\'t received streamDesc to initialize decoder"). 서버 전송 쪽은 ServerAudioSink "created. sampleRate, numChannels, kFrameTime"(0x1b41064) 실행 때 값. 숫자는 코드에 없어 로그 확인 필요(체크리스트 Q18)', '채널 수 단서: 일반 질문 경로는 분석에서 못 찾음(헤더 값). 실시간 통역(LST)만 3채널 옵션(use_3_channel·three_channel, InviteToJoin.lstAudioStream3Channel)과 채널별 마이크 위치 지정(LstRpUtils.cpp mwa 0x1a91d8 "LST: dropping unrecognized mic placement {} on channel {}" 등). 서버행 RTC(rsys)는 classes7 LX/HwT(LiveAiRpSdkBridge onCallReady)에서 SessionParams.useCase가 7 또는 24이고 numOfAudioChannels가 1보다 크면 "Setting audio codec to multiopus". ASR 입력 변환 UnBeamformingFrontend(accounts 0x24fd208)는 "Channel conversion only supported from 1 to N"(1채널→N채널만, filters 필요)', '폰→안경 소리(TTS): 서버 TTS는 audio/opus-demo 또는 audio/opus-celt를 기대(AssistantRpConnection.cpp 0x27915f8 "audio/opus-demo; sampleRate={}; encoding=INT16; channels=1", mwa 0x2e845). 폰 TTS는 TtsController.cpp createOutputAudioStream(0x199652c) "Raw; sampleRate=24000; encoding=INT16; channels=1" — 24kHz 모노 16비트 PCM이고 "TTS pacing enabled for CELT CBR phone TTS"·"create output stream: raw PCM (output codec skipped)". Kotoba·Jarvis 엔진도 audio/raw 모노(0x19e061c, mwa 0x1b98a8). OpusCeltCbr는 8000·12000·16000·24000·48000Hz만 지원(0x19c3e10). 안경이 알려 주는 preferredTtsPlaybackOpusCeltCbrBitrateBps(DeviceSystemInfo·PeerBuildInfo)·getHeldStreamOpusCeltCbrBitrateBps — 비트레이트 값은 안경이 보냄. 안경으로 내보내는 클래스 BleAudioStream(classes6 LX/EGL): Opus 프레임 크기 검사, "Time stretch enabled … packet size factor … tts on frame buffer enabled", "Initial buffer size", "send stream header"', '노이즈 제거: 폰 앱에 NoiseSuppressionLoader.cpp(accounts 0x246c44c)가 noise_suppression_model.pt·noise_suppression_config.json을 불러 "Loaded Noise Suppression Lib"를 찍음(NoiseSuppressionTunaFactory, 샘플 덤프 noise_suppression_samples_write/read). 모델 파일은 APK에 없고 언어 리소스로 받는 구조로 보임(추정). 어시스턴트 소리가 이 모듈을 실제로 거치는지는 분석에서 못 찾음', '퀄컴 Hexagon DSP 연결 함수 이름 목록(denoise_fastsd·denoise_rawCompress Init/Process/SetPowerMode, hexagon_*, cv_*, nn_* — accounts 0x25bae68 부근)이 라이브러리에 정적으로 들어 있음. 호출처·용도는 분석에서 못 찾음 → 노이즈 제거에 쓰이는지, 안경용인지 폰용인지 알 수 없음. 폰 자체 마이크(통화·음성 메모)는 WebRTC AEC·NS(AcousticEchoCanceler, NoiseSuppressor, useWebRtcBasedAcousticEchoCanceler)', '안경 쪽 소리 기능 이름: Conversation focus(대화 집중 — 펌웨어·앱 업데이트 필요, 시끄러운 곳 비권장, 뒤·먼 목소리는 집중 안 함 문구; ConversationFocusCapabilityConfig(socBuild…)), Automatic microphone adjustment(마이크 신호 문제 자동 수정 문구), NOISE_REDUCTION_TOGGLE·NOSE_MIC_OCCLUSION. 안경 안에서 어떤 칩·어떤 순서로 처리하는지는 앱에서 확인 불가', '처리 순서 단서(추정): 음성 신원·웨이크워드 도구(SpeakerIdLoader: sid_model.pt·ww_model.pt·audio_engine.json, accounts 0x2455a2c)의 옵션 설명에 "audio data file", "audio data after AEC file"(0x328a59), "audio data after AEC and Opus encoding file"(0x3289b1)가 있음 → 소리가 \'AEC 후\', \'AEC·Opus 인코딩 후\'로 처리된다는 이름. 안경 → AEC → Opus → 폰 순서를 가리키지만 어디서 실행되는지는 확인 못 함', '말한 사람 판별: TunaInputDecoder 입력 종류 AUDIO_WITH_ACTIVE_SPEAKER(accounts 0x2576b58), ActiveSpeakerVerifier·SelfSpeechDetector·AvmMaskTunaFactory, "ActiveSpeaker NOT_VERIFIED: spvad REJECT (silence too short)… consider this is a wearer"(0x247bcd8), SgrAsrService "Side talk enabled, using active speaker input type"(mwa 0x11a858; 조건 isSideTalkGatingEnabled 는 MobileConfig라 서버에서 내려오는 값이라 앱에서 확인 불가)', '카메라(사진): 코드에는 mid-res·high-res 플래그만(E31). 사진 후처리 모델 파일명 raisrpp_v4_refinement_3024x4032_esa_v3.tflite(3024×4032, 이름만 확인). 외부 공개 정보: Ray-Ban Meta(Gen 2) 12MP 초광각, 사진 3024×4032 세로 전용(제품 소개·리뷰 요약)', '카메라(영상 녹화 설정): 앱 리소스의 선택지 문구 — "1080p at 30 fps", "1080p at 60 fps", "1080p at 60 fps, portrait only", "1920x1440 at 30 fps", "2K at 30 fps", "3K at 30 fps", "3K at 30 fps, portrait only", "24 fps", "25 fps", "24 MP"(문자열 풀이 가나다순이라 기종·설정과의 대응은 못 봄). 코드 이름: two_stage_eis_output_width_60fps(60fps 흔들림 보정 출력), LANDSCAPE_3K. 이 설정은 Live AI 스트림과 별개로 보임(E31)', '카메라(Live AI 영상): 미디어 스트림 설정 메시지 com.meta.media.stream.proto.VideoConfig(bitrate, captureFrameRate, eisMode, frameRate, height, width, iFrameInterval, livePreviewWidth·Height, mime, stepDownLadder, stepUpLadder) — E31의 updateVideoFormat 항목과 같아 같은 메시지 계열로 보임(추정). AudioConfig(mime, codecProfile, numberOfChannels, sampleRateHz, bitrateBps, audioCaptureProfile), AbrSettings(enableGlassesAbr, monitorIntervalMs, queueHigh·LowThreshold, maxSendQueueSize, scaleUp·DownIntervalMs — 안경이 보내기 대기열을 보며 품질을 올리고 내리는 설정), ConnectivitySettings(신호 세기 상·하한). 숫자 값은 서버에서 내려오는 값이라 앱에서 확인 불가. 이 메시지 계열에는 시청자 반응·통계(ViewerStatEvent 등)도 있어 소셜 라이브 스트리밍과 공유하는 구조로 보임(추정). 외부 공개 정보: Meta 개발자 툴킷 설명 — 해상도 720x1280·504x896·360x640, fps 2·7·15·24·30, 블루투스 클래식 대역폭이 모자라면 해상도부터 낮춤(Live AI 전용 값은 아님)']),
 ('E33', '안경↔폰 전송 길(블루투스·Wi-Fi Direct), 프로토콜, 안경 하드웨어 단서', '관찰(클래스·문자열 이름) / 어느 데이터가 실제로 어느 길로 가는지와 안경 칩 모델·DSP 사용은 앱에서 확인 불가 / 외부 공개 정보는 따로 표시', ['연결 계층은 Meta 자체 라이브러리 com.meta.connectivity: BLE는 BleConnection2·BleMultiConnectionManager·GattReader로 검색·페어링·특성 읽기(GATT). BLE로 읽은 PSM 값(psmCharacteristicUUID, readSecurePsm, unsecurePSM, relayPsm, offloadPsm, offloadRelayPsm)으로 L2CAP 소켓을 염 — "Creating L2CAP socket (secure=", useSecureL2Cap, l2CapMaxAttempts·l2CapTimeoutMillis, "Failed to create L2Cap channel for airshield psm". 블루투스 클래식 소켓도 있음 — BtcSocketProvider, LinkedDeviceManager.connectSecureBtcSocket, "Failed to create RFComm socket". 전송 종류 열거형 TransportType, IOLinkPipeline', '그 위의 데이터 프로토콜은 DataX(com.meta.connectivity.datax: Service·Connection·LocalChannel·RemoteChannel·QosResult)이며 gRPC가 아님. 메시지 형식은 protobuf(datax.protobufextensions, com.meta.media.stream.proto 등)와 FlatBuffers(stella/srvs/StartAudioStream·StopAudioStream·StartSoftApRequest, stella/msgs/AudioStream 등 getRootAs… 접근자)가 섞여 있음. 품질 측정 QosProbeController. 어시스턴트 쪽: AssistantDataXClient, "TTS STREAM_END dispatched to DataX", datax_audio_playback, AUDIO_STREAMER_DATA_VALUE, "DataX: Setting Assistant Voice ID", AidlDeviceConversion "Using AIDL AudioStreamer input adapter"(accounts 0x2b90dc) — 어시스턴트 소리가 DataX를 쓰는 것으로 보임(추정)', '보안 층: airshield(Cipher·HKDF·HMac·Signature·InitializationVector·Framing, StreamSecurerImpl, StreamSecureIOLinkPipeline). StreamSecuringOrchestrator "Timed out waiting for secure stream setup"와 "Skipping the stream securer: DataX runs unencrypted over …"(어떤 전송에서 생략하는지는 못 봄). 폰↔Meta 서버는 Meta RTC(rsys callmanager·audio, LiveAiRpSdkBridge)를 쓰는 RP 연결과 thrift 스키마·MobileConfig. gRPC는 앱 dex·네이티브에 클래스·문자열이 없음(io.grpc 0건, \'RPC\'는 디버그 화면 이름뿐) — 분석에서 못 찾음(없다는 증명은 아님)', 'Wi-Fi Direct: LinkSwitchOrchestrator·LinkSwitcher·LinkFallbackManager(링크 전환), WifiDirectStrategy(createGroup), WifiP2pManager, "Requesting switch to wifi direct", "is allowed to use WiFi Direct", "started WiFi Direct prewarm for", WiFi Direct lease(임대) 해제 로직. Live AI: "Wifi Direct not enabled for Live AI.", LIVE_AI_WIFI_DIRECT_SWITCH_SUCCESSFUL, MMAI_LIVE_LINK_SWITCH_SUCCESSFUL, LIVE_AI_WIFI_DIRECT_NOT_REQUESTED(사유 enum), 전력 제한 정보 키 LIVE_AI_WIFIDIRECT. 그 밖에 useWifiDirectForLogTransfer, videoCallingWifiDirectPeakPowerThrottlingInfo. SoftAP 쪽: WifiDirectToSoftApSocketProvider, isSoftApTransferEnabled, StartSoftApRequest(softapRequestToken·timeoutSeconds). 영상이 실제로 Wi-Fi Direct로 가는지는 로그 확인 필요(체크리스트 Q20)', '표준 블루투스 프로필: HFP(원격 통화 — telecom_remote_hfp_client, "[hfp] FoA record", glasses_hfp, HfpConnected), A2DP(BLUETOOTH_CLASSIC_A2DP_CONNECTED, a2dp-sink 액션), BT SCO(폰 마이크를 안경으로 돌리는 Homer 기능 "routeMicToGlasses: BT SCO routed", E14). 어시스턴트 질문 소리·TTS가 HFP·SCO·A2DP를 타는지는 분석에서 못 찾음(위 DataX 경로 클래스를 씀)', '안경 하드웨어 단서: DeviceSystemInfo·PeerBuildInfo에 mcuBuild와 socBuild가 따로 있음(펌웨어 두 벌), hardwareType, deviceType, bootCount 등. com.mcu.telemetry(BuildInfo, PmicTelemetry). com.meta.assistant.McuVoiceActionResponseMessage(arbitrationResult, controlAction, earconState, interactionId, isTerminalCommand, onPhoneFulfillResult, streamingBackTts) — 폰이 음성 상호작용 결과·알림음 상태를 안경의 MCU 쪽에 보내는 구조로 보임(추정). 웨이크워드: customWakewordArtifactVersions(안경이 가진 웨이크워드 모델 버전), wakeWordFirmwareUpdateRequired, soc_assistant_nww_enabled — 웨이크워드 모델을 안경에 내려보내는 구조. 칩 모델명·DSP 사용 여부는 앱에 없음. 외부 공개 정보: Ray-Ban Meta는 Qualcomm Snapdragon AR1 플랫폼으로 소개됨(퀄컴 제품 페이지)']),
]
ENTRY_REV = {"E26": 2, "E27": 2, "E28": 3, "E29": 3, "E30": 4, "E31": 9, "E32": 11, "E33": 11}
ITEM_RULES = [("E24", "세션이 두 갈래로 공존", 2), ("E24", "서버 오디오 일시 중지:", 2), ("E24", "첫 턴 복구와", 2),
              ("E27", "세션 중에도 웨이크워드 확인", 3),
              ("E30", "종료 사유 열거형", 5), ("E30", "ASR 타임아웃:", 5), ("E30", "끼어들기 대기·연속 오탐:", 5)]
def ev_entry_rev(eid): return R.norm(ENTRY_REV.get(eid, 0))
def item_rev(eid, text):
    for e, sub, r in ITEM_RULES:
        if e == eid and sub in text: return R.norm(r)
    return R.norm(ENTRY_REV.get(eid, 0))
def hl_html(eid, text):
    r = item_rev(eid, text)
    return f'<span style="{R.CSS[r]}">{escape(text)}</span>' if r else escape(text)
EV_TAG_COLOR = "#455a64"

# ---------- diagram data ----------
BIDIR = {"e10"}
STYLE = {
 "obs":  dict(fill="#e8f5e9", stroke="#2e7d32", dash=False),
 "inf":  dict(fill="#fff3e0", stroke="#ef6c00", dash=True),
 "unk":  dict(fill="#eeeeee", stroke="#757575", dash=True),
 "user": dict(fill="#e3f2fd", stroke="#1565c0", dash=False),
}

LEG_X, LEG_Y = 1760, 110

LANES = [
 ("lane_g", "안경 (웨어러블)", 30, 70, 300, 1330),
 ("lane_p", "폰: Meta AI 앱 (com.facebook.stella)", 350, 70, 1370, 1330),
 ("lane_c", "Meta 서버 (클라우드)", 1740, 70, 290, 1330),
]

N = {}
def node(i, x, y, w, h, kind, title, body, tags="", new=0):
    N[i] = dict(id=i, x=x, y=y, w=w, h=h, kind=kind, title=title, body=body, tags=tags, new=R.norm(new))

# ---- glasses lane
node("G1", 50, 110, 260, 80, "user", "① 사용자 발화", ["\"Hey Meta, 지금 내가 보고 있는 게 뭐야?\" 또는 \"Hey Meta, Start Live AI\""])
node("G2", 50, 230, 260, 150, "inf", "② 안경: 마이크 · 카메라", ["마이크 상시 대기와 웨이크워드 1차 감지(추정). 첫 턴 의도는 안경이 자체 처리하기도 함(Frame first-turn). 촬영 요청이 오면 사진을 파일로 폰에 보냄. 안경 내부 동작은 앱 코드로 안 보임"], "E1 E2 E5")
node("G3", 50, 1200, 260, 110, "inf", "⑪ 안경 스피커 재생", ["답변 음성 재생. 폰→안경으로 TTS 오디오 청크를 넘기는 구조로 보임 (추정)"], "E9")

# ---- phone lane: left chain
node("P1", 370, 100, 330, 88, "obs", "③ 컴패니언 연결·세션 유지", ["안경↔폰 미디어 스트림 세션과 keep-alive (전송 방식 미확인)"], "E1")
node("P2", 370, 205, 330, 135, "obs", "④ 폰의 웨이크워드 재검증", ["글래스가 스트림을 열면 폰이 StartSession 플래그에 따라 웨이크워드를 검증. 없으면 스트림 종료", "폰 자체의 상시 감지 API는 찾지 못함", HL("응답 중 끼어들기는 별도 감지기(E28). 웨이크워드 요구는 일부 턴에만", 3)], "E2 E11 E27 E28")
node("P5", 370, 540, 330, 262, "obs", "⑦ 의도 판별·중재 (기기 안)", [
    "판별기들은 ASR 텍스트를 입력으로 받음(STITO만 음성을 직접 받음). 규칙 기반으로 보이는 RBC와 FLLM(안경용 LLM)을 병렬로 돌리고, 설정 모드에 따라 PLLM(폰 LLM)·STITO가 주연이 되며 NLU가 보완",
    "결과는 의도 프레임. 이어서 처리 주체를 고름(폰 로컬 / 온디바이스 LLM / 서버 / 안경). 아무도 못 맞추면 OOD(범위 밖)",
    "서버 턴과 폰 턴이 경쟁: 폰이 턴을 선점(claim)하면 서버 턴 폐기. 모드에 따라 폰이 서버 오디오를 보류했다가 실패하면 서버가 이어받음(recovery)",
    "호출 구조 상세: meta-ai-intent-detail.svg"], "E13 E21 E23 E24")

# ---- phone lane: mic stream + ASR detail region (top right)
node("M1", 755, 145, 215, 170, "obs", "⑤-1 오디오 스트림 수신", ["안경 오디오가 Opus 멀티스트림(마이크 배열 메타데이터 포함)으로 도착", "스트림 설명자가 오기 전 청크는 버림"], "E14")
node("M2", 995, 145, 215, 170, "obs", "⑤-2 디코드", ["Opus → PCM 변환. 이미 PCM이면 디코더를 건너뜀", "샘플레이트·채널·인코딩은 스트림당 고정"], "E14")
node("M3", 1235, 145, 215, 170, "obs", "⑤-3 프리롤 버퍼 + VAD", ["일정 길이의 프리롤을 계속 보관. VAD가 말 시작을 잡으면 프리롤과 함께 ASR을 가동", "바지인 때는 VAD 리셋·프리롤 재생", HL("버퍼·끼어들기 상세: meta-ai-audio-bargein.svg", 3)], "E14 E28 E29")
node("M4", 1475, 145, 215, 170, "obs", "⑥ ASR 로컬/서버 선택", ["요청 하나에 로컬·서버를 동시에 '강제'할 수는 없음. 다만 서버 중심 세션에서는 폰이 병행 처리해 두 결과가 다 올 수 있고 먼저 확정된 것만 씀(추정)", "로컬 모델은 언어별 리소스를 받아 둬야 동작"], "E3 E19 E22")
node("L", 755, 345, 205, 150, "obs", "조건부 오디오 로깅", ["링버퍼와 상호작용별 최대 바이트 제한. LOCAL_ONLY + 삭제(redaction) 설정이면 오디오를 폐기", HL("큐가 차면 세션 끝을 안 기다리고 즉시 업로드(E29)", 3)], "E14 E29")
node("R", 985, 345, 205, 150, "obs", "ASR 결과와 말 끝 판단", ["받아쓴 후보 문장들(N-best)과 말하는 중의 중간 결과를 냄. 언어별 기준으로 말이 끝났는지(끝점) 판단하고, 확정 전 '추측성 끝점'도 냄"], "E3 E19")
node("A1", 1245, 345, 205, 150, "obs", "로컬 ASR", ["작업 스레드에서 ExecuTorch 음향 모델 추론 + 디코더 (TunaFactory 파이프라인)"], "E3 E11")
node("A2", 1475, 345, 215, 150, "obs", "서버 ASR 요청", ["원시 PCM만 허용. Dgw/Rp 오디오 스트림 송신기로 서버에 전송"], "E3 E14")

# ---- phone lane: path rows
node("RA1", 775, 540, 420, 125, "obs", "경로 A · 로컬 의도 처리 (예: 볼륨)", [
    "IN:INCREASE_VOLUME, IN:TAKE_PHOTO, IN:START_VOICE_MEMO 같은 의도 라벨 표가 기기 코드에 있음 (89개 구간)",
    "어느 모델(RBC·FLLM·NLU)이 라벨을 내는지는 구분하지 못함"], "E10 E13")
node("RA2", 1230, 540, 420, 125, "obs", "로컬 실행과 답변 문구", [
    "AgentGetVolume 등 도구가 글래스 볼륨을 직접 조절, 로컬 템플릿으로 확인 멘트 생성",
    "음성은 저장 음원 또는 폰 TTS 중 하나 (조건 미확인)"], "E10 E9")
node("RD1", 775, 690, 420, 125, "unk", "경로 D · 오프라인·온디바이스 전용 처리 (LLM/VLM)", [
    "서버 이행 허용은 네트워크 상태와 onDeviceOnlyProcessing 플래그로 정해짐(정책 이름). 게이트 로그: knob·네트워크·의도",
    "촬영 이미지는 OfflineVisualQueryStore에 맡기고 VLM이 가져감. 정확한 조건식은 미확인"], "E15 E16")
node("RD2", 1230, 690, 420, 125, "unk", "온디바이스 VLM·LLM 실행", [
    "Omni VLM 러너. 모델은 APK에 없고 CriaHost가 resource key로 불러옴(서버 설정으로 켜질 때만)",
    "이 폰에 받아졌는지는 못 봄. 설치 후 앱 수신량은 약 36MB"], "E15 E16")
node("RB1", 775, 990, 420, 125, "obs", "경로 B · 단발 질문 (look and ask)", [
    "말하는 도중 부분 전사에서 '시각 의도'가 잡히면 안경에 캡처를 먼저 요청(추측성 캡처, 얼굴 블러 옵션)",
    "사진은 안경에서 파일로 폰에 도착. 사용자 옵트인(camera use, cloud AI)이 없으면 실행 안 함"], "E5 E13 E18")
node("RB2", 1230, 990, 420, 125, "obs", "서버 연결(RP)로 전송", [
    "AssistantRpConnectionFactory가 만든 서버 연결로 오디오·전사·이미지를 보냄",
    "Live AI 브리지는 선택 인자라 이 경로에는 붙지 않는 것으로 보임"], "E6")
node("RC1", 775, 840, 420, 125, "obs", "경로 C · Live AI 세션 (\"Start Live AI\")", [
    "폰에 createStartLiveAiTask 핸들러가 있고, 서버 설정(MC)이 꺼져 있으면 '사용 불가' 응답. 지원 판정은 언어 en일 때만 통과(이 빌드)",
    "별도 세션: 일시정지·재개·종료, 세션 중에는 웨이크워드 없이 대화"], "E12 E17")
node("RC2", 1230, 840, 420, 125, "obs", "영상·오디오 연속 스트리밍", [
    "RpLiveAiHandlerBridge로 프레임을 계속 전송 (ArLiveAi* 프레임 선택·얼굴 블러 플래그), Wi-Fi Direct 전환, FrameKeepAlive와 상태 갱신",
    "응답 재생 뒤 세션을 끝내는 규칙도 있음"], "E12 E5 E6")

node("V", 370, 990, 330, 150, "obs", "⑧ 시각 의도 선판단 → 촬영 요청 (폰)", [
    "말이 끝나기 전 '추측성 끝점'의 부분 전사로 먼저 NLU를 돌려, 보고 있는 것을 묻는 질문인지 감지(RbcActionSpeculator, MmllmSpeculationHandler)",
    "감지되면 안경에 촬영 요청(얼굴 블러 옵션). 인식한 의도 이름도 중간 결과 포함해 안경에 보냄"], "E18 E20")

# ---- bottom band
node("R2", 770, 1170, 490, 170, "unk", "⑩ 응답 수신·TTS 재생 경로 (분기 조건 미확인)", [
    "a) 서버 Opus 스트림 재생  b) 폰 엔진 NGTTS·Kotoba",
    "c) 안드로이드 시스템 TextToSpeech (실패 시 대체)  d) 저장된 음원 재생",
    "서버 쪽이 실패하면 폰 TTS로 전환하는 코드가 있음"], "E9")

# ---- server lane
node("S1", 1760, 345, 250, 150, "unk", "서버 ASR (대안 경로)", ["ServerAsrInteractionContext로 문맥 전달. 로컬 ASR 대신 쓰는 조건은 미확인"], "E3")
node("S2", 1760, 840, 250, 275, "inf", "서버 장면 이해·응답 생성 (추정)", [
    "스키마에 MwaLlmContext, SceneUnderstandingImagePayload가 있어 B·C 경로는 서버가 처리한다고 추정. 서버 내부는 앱에서 알 수 없음",
    "서버가 LiveAiOnDeviceCommand 같은 온디바이스 명령을 내려보낼 수도 있음"], "E7 E13")
node("S4", 1760, 1178, 250, 150, "inf", "서버 TTS 합성·스트리밍 (추정)", ["Opus 오디오를 청크로 전송. 외부 TTS 제공자 클래스(ElevenLabs…)가 있으나 사용처 미확인"], "E9")

# edges: id, src, dst, exit(side,frac), entry(side,frac), waypoints, label, kind, labelpos
E = [
 ("e1", "G1", "G2", ("b", .5), ("t", .5), [], "음성", "obs", None),
 ("e2", "G2", "P1", ("r", .5), ("l", .5), [(332, 305), (332, 140)], "오디오·영상", "obs", (332, 240)),
 ("e3", "P1", "P2", ("b", .5), ("t", .5), [], "", "obs", None),
 ("e4", "P2", "M1", ("r", .5), ("l", .5), [(728, 272), (728, 225)], "", "obs", None),
 ("e5", "M1", "M2", ("r", .5), ("l", .5), [], "", "obs", None),
 ("e6", "M2", "M3", ("r", .5), ("l", .5), [], "", "obs", None),
 ("e7", "M3", "M4", ("r", .5), ("l", .5), [], "", "obs", None),
 ("e8", "M4", "A1", ("b", .1), ("t", .5), [(1496, 330), (1347, 330)], "로컬", "obs", (1420, 326)),
 ("e9", "M4", "A2", ("b", .5), ("t", .5), [], "서버 라우팅 시", "obs", None),
 ("e10", "A1", "R", ("l", .5), ("r", .5), [], "", "obs", None),
 ("e11", "A2", "S1", ("r", .5), ("l", .5), [], "원시 PCM", "obs", (1725, 410)),
 ("e12", "M2", "L", ("b", .1), ("t", .5), [(1016, 330), (857, 330)], "조건부", "unk", (940, 326)),
 ("e13", "R", "P5", ("b", .5), ("t", .5), [(1087, 522), (535, 522)], "가설·중간 전사", "obs", (820, 516)),
 ("t1", "P5", "RA1", ("r", .5), ("l", .5), [(735, 635), (735, 602)], "", "obs", None),
 ("t2", "P5", "RD1", ("r", .5), ("l", .5), [(735, 635), (735, 752)], "", "unk", None),
 ("t3", "P5", "V", ("b", .5), ("t", .5), [], "시각 의도 후보", "obs", (535, 860)),
 ("t4", "P5", "RC1", ("r", .5), ("l", .5), [(735, 635), (735, 902)], "", "obs", None),
 ("ea", "RA1", "RA2", ("r", .5), ("l", .5), [], "", "obs", None),
 ("ed", "RD1", "RD2", ("r", .5), ("l", .5), [], "", "unk", None),
 ("eb", "RB1", "RB2", ("r", .5), ("l", .5), [], "", "obs", None),
 ("ec", "RC1", "RC2", ("r", .5), ("l", .5), [], "", "obs", None),
 ("eb2", "RB2", "S2", ("r", .5), ("l", .773), [], "", "obs", None),
 ("ec2", "RC2", "S2", ("r", .5), ("l", .227), [], "", "obs", None),
 ("es", "S2", "S4", ("b", .5), ("t", .5), [], "", "inf", None),
 ("e14", "S4", "R2", ("l", .4), ("r", .4), [], "Opus 스트림·서버 메시지", "inf", (1510, 1230)),
 ("la", "RA2", "R2", ("r", .5), ("r", .84), [(1706, 602), (1706, 1313)], "", "unk", None),
 ("ld", "RD2", "R2", ("r", .5), ("r", .72), [(1694, 752), (1694, 1292)], "", "unk", None),
 ("tv", "V", "RB1", ("r", .4167), ("l", .5), [], "", "obs", None),
 ("ek1", "V", "G2", ("l", .25), ("b", .85), [(271, 1027.5)], "촬영 요청", "obs", (271, 700)),
 ("ek2", "V", "G2", ("l", .5), ("b", .65), [(219, 1065)], "의도 이름", "obs", (219, 800)),
 ("ph", "G2", "RB1", ("b", .2), ("b", .24), [(102, 1152), (876, 1152)], "사진 파일(JPEG)", "obs", (520, 1152)),
 ("e15", "R2", "G3", ("l", .5), ("r", .5), [], "재생 (안경 스피커)", "inf", (540, 1247)),
]


# ---------- helpers ----------
def cw(ch):
    o = ord(ch)
    return 12.0 if (o >= 0x1100 and (o <= 0x11ff or 0x2e80 <= o <= 0xd7ff or 0xff00 <= o <= 0xffef)) else 6.4

def wrap(text, maxw):
    lines, cur, curw = [], "", 0.0
    for ch in text:
        w = cw(ch)
        if curw + w > maxw and cur:
            # prefer breaking at a space
            if ch != " " and " " in cur and curw > maxw * 0.6:
                k = cur.rfind(" ")
                lines.append(cur[:k]); cur = cur[k + 1:]; curw = sum(cw(c) for c in cur)
            else:
                lines.append(cur); cur = ""; curw = 0.0
        if ch == " " and not cur:
            continue
        cur += ch; curw += w
    if cur: lines.append(cur)
    return lines

def layout(n):
    maxw = n["w"] - 24
    lines = []
    for p in n["body"]:
        lines += [(ln, R.rev_of(p)) for ln in wrap(p, maxw)]
    need = 8 + 18 + 4 + len(lines) * 15 + (18 if n["tags"] else 0) + 8
    if need > n["h"]:
        print(f"WARN overflow {n['id']}: need {need} have {n['h']}", file=sys.stderr)
    return lines

def anchor(n, side, frac):
    x, y, w, h = n["x"], n["y"], n["w"], n["h"]
    if side == "l": return (x, y + h * frac)
    if side == "r": return (x + w, y + h * frac)
    if side == "t": return (x + w * frac, y)
    return (x + w * frac, y + h)

def side_xy(side):
    return {"l": (0, None), "r": (1, None), "t": (None, 0), "b": (None, 1)}[side]

# ---------- SVG ----------
def build_svg():
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
    o.append('<defs>'
             '<marker id="a_obs" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="#2e7d32"/></marker>'
             '<marker id="a_inf" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="#ef6c00"/></marker>'
             '<marker id="a_unk" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="#757575"/></marker>'
             '<marker id="a_user" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="#1565c0"/></marker>'
             '</defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<text x="30" y="30" font-size="20" font-weight="bold" fill="#212121">Meta AI 앱: 스마트 글래스 음성+비전 질문 처리 경로</text>')
    o.append(f'<text x="30" y="52" font-size="12" fill="#555">com.facebook.stella 303.0.0.32.161 · REA(Ghidra/dexdump/에셋) 정적 분석 기반 · 실행(logcat) 검증 전 · [E#]는 evidence.md의 코드 근거 · v5(시각 의도 선판단·ASR 선택 보강): 경로 A~D 분리 (로컬 의도·단발 질문·Live AI·오프라인 온디바이스)</text>')
    for k, (rv, lab) in enumerate([(R.REV, f'형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})'), (R.PREV, f'연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}')]):
        bx = 1010 + k * 330
        o.append(f'<rect x="{bx}" y="14" width="30" height="16" rx="3" fill="{R.FILL[rv]}" stroke="#f9a825"/>')
        o.append(f'<text x="{bx+38}" y="27" font-size="11.5" fill="#333">{escape(lab)}</text>')
    for lid, name, x, y, w, h in LANES:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fafafa" stroke="#bdbdbd"/>')
        o.append(f'<text x="{x+w/2}" y="{y+22}" font-size="14" font-weight="bold" text-anchor="middle" fill="#37474f">{escape(name)}</text>')
    o.append('<rect x="740" y="106" width="970" height="404" rx="10" fill="none" stroke="#90a4ae" stroke-width="1.5" stroke-dasharray="6 4"/>')
    o.append('<text x="752" y="127" font-size="12.5" font-weight="bold" fill="#546e7a">마이크 스트림 처리와 ASR (상세)</text>')
    # edges first
    for eid, s, d, ex, en, wps, label, kind, lp in E:
        p0 = anchor(N[s], *ex); p1 = anchor(N[d], *en)
        pts = [p0] + [tuple(p) for p in wps if tuple(p) != p0] + [p1]
        st = STYLE[kind]
        dash = ' stroke-dasharray="7 4"' if st["dash"] else ""
        pstr = " ".join(f"{a:.0f},{b:.0f}" for a, b in pts)
        mk = f"a_{kind}"
        ms = f' marker-start="url(#{mk})"' if eid in BIDIR else ""
        o.append(f'<polyline points="{pstr}" fill="none" stroke="{st["stroke"]}" stroke-width="2"{dash}{ms} marker-end="url(#{mk})"/>')
        if label:
            if lp: lx, ly = lp
            else:
                mid = pts[len(pts)//2] if len(pts) % 2 else ((pts[len(pts)//2-1][0]+pts[len(pts)//2][0])/2, (pts[len(pts)//2-1][1]+pts[len(pts)//2][1])/2)
                lx, ly = mid[0], mid[1] - 5
            tw = sum(cw(c) for c in label) * 0.92 + 8
            o.append(f'<rect x="{lx-tw/2:.0f}" y="{ly-11:.0f}" width="{tw:.0f}" height="15" fill="#ffffff" opacity="0.92"/>')
            o.append(f'<text x="{lx:.0f}" y="{ly:.0f}" font-size="10.5" text-anchor="middle" fill="{st["stroke"]}">{escape(label)}</text>')
    for n in N.values():
        st = STYLE[n["kind"]]
        dash = ' stroke-dasharray="7 4"' if st["dash"] else ""
        o.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="8" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        if n.get("new"):
            tw = sum(cw(c) for c in n["title"]) * 1.02 + 6
            o.append(f'<rect x="{n["x"]+9}" y="{n["y"]+7}" width="{tw:.0f}" height="20" rx="3" fill="{R.FILL[n["new"]]}"/>')
        o.append(f'<text x="{n["x"]+12}" y="{n["y"]+22}" font-size="13" font-weight="bold" fill="#212121">{escape(n["title"])}</text>')
        y = n["y"] + 42
        for ln, rv in layout(n):
            if rv:
                tw = sum(cw(c) for c in ln) * 0.97 + 6
                o.append(f'<rect x="{n["x"]+9}" y="{y-12}" width="{tw:.0f}" height="16" rx="2" fill="{R.FILL[rv]}"/>')
            o.append(f'<text x="{n["x"]+12}" y="{y}" font-size="11.5" fill="#333">{escape(ln)}</text>')
            y += 15
        if n["tags"]:
            o.append(f'<text x="{n["x"]+n["w"]-10}" y="{n["y"]+n["h"]-8}" font-size="11" font-weight="bold" text-anchor="end" fill="{EV_TAG_COLOR}">근거: {escape(" ".join("["+t+"]" for t in n["tags"].split()))}</text>')
    # legend
    lx, ly = LEG_X, LEG_Y
    o.append(f'<rect x="{lx}" y="{ly}" width="250" height="200" rx="8" fill="#ffffff" stroke="#9e9e9e"/>')
    o.append(f'<text x="{lx+12}" y="{ly+22}" font-size="13" font-weight="bold">범례</text>')
    items = [("obs", "코드·스키마에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 (검증 전)"), ("unk", "분기 조건·설정 의존, 미확인"), ("user", "사용자 입력")]
    for i, (k, t) in enumerate(items):
        st = STYLE[k]; yy = ly + 38 + i * 28
        dash = ' stroke-dasharray="5 3"' if st["dash"] else ""
        o.append(f'<rect x="{lx+12}" y="{yy}" width="34" height="18" rx="4" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        o.append(f'<text x="{lx+56}" y="{yy+13}" font-size="11.5" fill="#333">{escape(t)}</text>')
    o.append(f'<text x="{lx+12}" y="{ly+166}" font-size="10.5" fill="#555">화살표 실선: 확인된 호출 구조</text>')
    o.append(f'<text x="{lx+12}" y="{ly+182}" font-size="10.5" fill="#555">화살표 점선: 추정·조건부</text>')
    o.append(f'<text x="30" y="{H-30}" font-size="11.5" fill="#b71c1c">※ 모든 내용은 APK 정적 분석 결과입니다. 안경을 연결한 실제 호출은 아직 관찰하지 않았고, 서버 내부 동작과 서버 설정값(어느 TTS를 쓰는지 등)은 앱에서 확인할 수 없습니다.</text>')
    o.append('</svg>')
    return "\n".join(o)

# ---------- drawio ----------
def hx(s):  # html-escape then attribute-escape
    return escape(s, {'"': "&quot;"})

def label_html(n):
    tt = f"<b>{escape(n['title'])}</b>"
    if n.get("new"):
        tt = f'<span style="{R.CSS[n["new"]]}"><b>{escape(n["title"])}</b></span>'
    parts = [tt]
    for ln, rv in layout(n):
        parts.append(f'<span style="{R.CSS[rv]}">{escape(ln)}</span>' if rv else escape(ln))
    if n["tags"]:
        parts.append('<div style="text-align:right"><b><font color="%s">근거: %s</font></b></div>' % (EV_TAG_COLOR, escape(" ".join("[" + t + "]" for t in n["tags"].split()))))
    return "<br>".join(parts[:-1]) + parts[-1] if n["tags"] else "<br>".join(parts)

def build_drawio():
    cells = []
    for lid, name, x, y, w, h in LANES:
        cells.append(f'<mxCell id="{lid}" value="{hx("<b>"+escape(name)+"</b>")}" style="rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor=#fafafa;strokeColor=#bdbdbd;verticalAlign=top;fontSize=14;fontColor=#37474f;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    cells.append('<mxCell id="detail_box" value="" style="rounded=1;arcSize=3;html=1;fillColor=none;strokeColor=#90a4ae;dashed=1;dashPattern=6 4;" vertex="1" parent="1"><mxGeometry x="740" y="106" width="970" height="404" as="geometry"/></mxCell>')
    cells.append('<mxCell id="detail_lbl" value="&lt;b&gt;마이크 스트림 처리와 ASR (상세)&lt;/b&gt;" style="text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#546e7a;" vertex="1" parent="1"><mxGeometry x="750" y="110" width="400" height="22" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="title" value="{hx("<b>Meta AI 앱: 스마트 글래스 음성+비전 질문 처리 경로</b>")}" style="text;html=1;align=left;verticalAlign=middle;fontSize=20;" vertex="1" parent="1"><mxGeometry x="30" y="8" width="900" height="30" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="subtitle" value="{hx("com.facebook.stella 303.0.0.32.161 · REA(Ghidra/dexdump/에셋) 정적 분석 기반 · 실행(logcat) 검증 전 · [E#]는 2페이지/evidence.md의 코드 근거 · v5(시각 의도 선판단·ASR 선택 보강): 경로 A~D 분리 (로컬 의도·단발 질문·Live AI·오프라인 온디바이스)")}" style="text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#555555;" vertex="1" parent="1"><mxGeometry x="30" y="38" width="1300" height="22" as="geometry"/></mxCell>')
    for k, (rv, lab) in enumerate([(R.REV, f"형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})"), (R.PREV, f"연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}")]):
        bx = 1010 + k * 330
        cells.append(f'<mxCell id="hlsw{k}" value="" style="rounded=1;arcSize=15;html=1;fillColor={R.FILL[rv]};strokeColor=#f9a825;" vertex="1" parent="1"><mxGeometry x="{bx}" y="14" width="30" height="16" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="hllb{k}" value="{hx(lab)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{bx+38}" y="11" width="290" height="22" as="geometry"/></mxCell>')
    for n in N.values():
        st = STYLE[n["kind"]]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        style = f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={st['fill']};strokeColor={st['stroke']};strokeWidth=2;{dash}align=left;verticalAlign=top;spacingLeft=8;spacingRight=8;spacingTop=4;fontSize=11;"
        cells.append(f'<mxCell id="{n["id"]}" value="{hx(label_html(n))}" style="{style}" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
    for eid, s, d, ex, en, wps, label, kind, lp in E:
        st = STYLE[kind]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        def fr(side, f):
            return {"l": (0, f), "r": (1, f), "t": (f, 0), "b": (f, 1)}[side]
        exx, exy = fr(*ex); enx, eny = fr(*en)
        sa = "startArrow=block;startFill=1;" if eid in BIDIR else ""
        style = (f"{sa}endArrow=block;endFill=1;html=1;edgeStyle=none;rounded=0;strokeWidth=2;strokeColor={st['stroke']};{dash}"
                 f"exitX={exx};exitY={exy};exitDx=0;exitDy=0;entryX={enx};entryY={eny};entryDx=0;entryDy=0;"
                 f"fontSize=10;fontColor={st['stroke']};labelBackgroundColor=#ffffff;")
        pts = "".join(f'<mxPoint x="{p[0]}" y="{p[1]}"/>' for p in wps if p[0] is not None)
        arr = f'<Array as="points">{pts}</Array>' if pts else ""
        cells.append(f'<mxCell id="{eid}" value="{hx(label)}" style="{style}" edge="1" parent="1" source="{s}" target="{d}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
    # legend
    cells.append(f'<mxCell id="legend" value="&lt;b&gt;범례&lt;/b&gt;" style="rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#9e9e9e;verticalAlign=top;align=left;spacingLeft=12;fontSize=13;" vertex="1" parent="1"><mxGeometry x="{LEG_X}" y="{LEG_Y}" width="250" height="200" as="geometry"/></mxCell>')
    items = [("obs", "코드·스키마에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 (검증 전)"), ("unk", "분기 조건·설정 의존, 미확인"), ("user", "사용자 입력")]
    for i, (k, t) in enumerate(items):
        st = STYLE[k]; yy = LEG_Y + 38 + i * 28
        dash = "dashed=1;dashPattern=5 3;" if st["dash"] else ""
        cells.append(f'<mxCell id="lg{i}" value="" style="rounded=1;arcSize=20;html=1;fillColor={st["fill"]};strokeColor={st["stroke"]};strokeWidth=2;{dash}" vertex="1" parent="1"><mxGeometry x="{LEG_X+12}" y="{yy}" width="34" height="18" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="lgt{i}" value="{hx(t)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{LEG_X+56}" y="{yy-2}" width="190" height="22" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="lgnote" value="화살표 실선: 확인된 호출 구조&lt;br&gt;화살표 점선: 추정·조건부" style="text;html=1;align=left;verticalAlign=middle;fontSize=10.5;fontColor=#555555;" vertex="1" parent="1"><mxGeometry x="{LEG_X+12}" y="{LEG_Y+158}" width="230" height="34" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="caveat" value="{hx("※ 모든 내용은 APK 정적 분석 결과입니다. 안경을 연결한 실제 호출은 아직 관찰하지 않았고, 서버 내부 동작과 서버 설정값(어느 TTS를 쓰는지 등)은 앱에서 확인할 수 없습니다.")}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;fontColor=#b71c1c;" vertex="1" parent="1"><mxGeometry x="30" y="{H-52}" width="{W-60}" height="24" as="geometry"/></mxCell>')
    page1 = "".join(cells)

    # page 2: evidence table
    rows = ['<tr style="background:#eceff1"><th align="left" width="50">ID</th><th align="left" width="260">항목</th><th align="left" width="230">확실성</th><th align="left">코드 근거 (파일 · 위치 · 문자열)</th></tr>']
    for eid, title, conf, items in EV:
        ev_html = "<br>".join(hl_html(eid, i) for i in items)
        er = ev_entry_rev(eid)
        idc = f'<span style="{R.CSS[er]}"><b>{eid}</b></span>' if er else f"<b>{eid}</b>"
        ttc = f'<span style="{R.CSS[er]}">{escape(title)}</span>' if er else escape(title)
        rows.append(f'<tr valign="top"><td>{idc}</td><td>{ttc}</td><td>{escape(conf)}</td><td>{ev_html}</td></tr>')
    table = ('<font style="font-size:11px">'
             '<table border="1" cellpadding="4" cellspacing="0" style="border-collapse:collapse;width:100%">' + "".join(rows) + '</table>'
             '<br>오프셋은 APK에서 추출한 .so의 파일 오프셋(16진). liboacrair_multimodal_mwa.so는 Ghidra 가상주소 = 파일 오프셋 + 0x100000 (세 지점에서 확인). 스키마 경로는 base.apk 안 assets/com/facebook/ 기준.</font>')
    p2 = (f'<mxCell id="ev_title" value="{hx("<b>코드 근거 (REA 정적 분석)</b>")}" style="text;html=1;align=left;fontSize=18;" vertex="1" parent="1"><mxGeometry x="20" y="10" width="800" height="30" as="geometry"/></mxCell>'
          f'<mxCell id="ev_table" value="{hx(table)}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;overflow=fill;" vertex="1" parent="1"><mxGeometry x="20" y="50" width="1500" height="1500" as="geometry"/></mxCell>')

    def model(body, pw, ph):
        return (f'<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{pw}" pageHeight="{ph}" math="0" shadow="0">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="flow" name="흐름도">{model(page1, W, H)}</diagram>'
            f'<diagram id="evidence" name="코드 근거">{model(p2, 1560, 1600)}</diagram></mxfile>')

# ---------- markdown ----------
def build_md():
    o = ["# Meta AI 앱: 스마트 글래스 음성+비전 질문 처리 경로 — 코드 근거\n",
         "- 대상: `com.facebook.stella` 303.0.0.32.161 (Play 스토어 설치본)",
         "- base.apk SHA-256: `b56cbd6cb4d9607c591a154a7d3c52849ec3fe4a1d9988d797422cba50688681`",
         "- 방법: REA(Ghidra 12.1.4 문자열/심볼 검색), `dexdump`, 에셋 thrift 스키마(`.meta`) 문자열 분석. **정적 분석이며 실행 검증 전입니다.**",
         "- 위치 표기: `.so`는 파일 오프셋(16진). `liboacrair_multimodal_mwa.so`는 Ghidra 가상주소 = 파일 오프셋 + 0x100000 (세 지점에서 확인). 스키마는 base.apk의 `assets/com/facebook/` 기준 경로.",
         "- 확실성: **관찰** = 코드·스키마에 존재를 직접 확인, **추정** = 이름·구조에서 유추, **미확인** = 서버 설정·실행 결과에 달려 있거나 이번 분석에서 못 찾음. 미확인 중 구분: **서버에서 내려오는 값이라 앱에서 확인 불가** = MobileConfig 키 이름만 앱에 있고 값은 서버가 내려줌, **분석에서 못 찾음** = 코드에 있을 수 있으나 이번 정적 분석에서 찾지 못함.\n"]
    o.append(f"- 수정 표시: <mark>노란 형광펜</mark> `{R.REV_NAME[R.REV]}` = 이번 수정({R.REV_DATE[R.REV]}), <mark style=\"background:#fff9c4\">연한 노랑</mark> `{R.REV_NAME[R.PREV]}` = 직전 수정. 변경 이력은 CHANGELOG.md.\n")
    for eid, title, conf, items in EV:
        er = ev_entry_rev(eid)
        o.append(f"## {eid}. {title}" + (f"  `{R.REV_NAME[er]}`" if er else ""))
        o.append(f"확실성: {conf}\n")
        for i in items:
            r = item_rev(eid, i)
            o.append(f"- <mark>{i}</mark> `{R.REV_NAME[r]}`" if r == R.REV else (f"- <mark style=\"background:#fff9c4\">{i}</mark> `{R.REV_NAME[r]}`" if r else f"- {i}"))
        o.append("")
    o.append("## 한계")
    o.append("- 안경을 연결한 실제 호출은 관찰하지 않았습니다. 안경 경로의 전송 방식, 웨이크워드 최초 감지 위치, 어느 TTS 경로를 쓰는지는 확인하지 못했습니다.")
    o.append("- 언어별 라우팅 값(`always_use_ngtts_locales` 등)은 서버 설정이라 앱에서 알 수 없습니다.")
    o.append("- 서버 쪽(장면 이해, 응답 생성, TTS 합성)은 스키마 이름에서 추정한 것입니다.")
    return "\n".join(o) + "\n"

open(os.path.join(OUT, "meta-ai-glasses-flow.svg"), "w", encoding="utf-8").write(build_svg())
open(os.path.join(OUT, "meta-ai-glasses-flow.drawio"), "w", encoding="utf-8").write(build_drawio())
open(os.path.join(OUT, "evidence.md"), "w", encoding="utf-8").write(build_md())
_cl = ["# 변경 이력 (구조도 형광펜 기준)\n", "형광펜: 진한 노랑 = 최신 리비전, 연한 노랑 = 직전 리비전. 새 리비전을 만들면 이전 리비전의 진한 노랑은 연한 노랑으로 내려가고 그 전 것은 표시가 사라집니다.\n"]
for _r in sorted(R.LOG, reverse=True):
    _cl.append(f"## {R.REV_NAME[_r]} ({R.REV_DATE[_r]})" + (" — 최신" if _r == R.REV else (" — 직전" if _r == R.PREV else "")))
    _cl += [f"- {t}" for t in R.LOG[_r]]
    _cl.append("")
open(os.path.join(OUT, "CHANGELOG.md"), "w", encoding="utf-8").write("\n".join(_cl))
print("ok")
