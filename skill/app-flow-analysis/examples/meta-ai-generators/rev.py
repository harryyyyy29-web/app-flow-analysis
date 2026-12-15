"""Shared revision/highlight helpers for the Meta AI flow diagrams.
REV = newest revision (strong yellow highlighter), PREV = previous revision (pale yellow).
Mark changed text with H("...", rev) (a str subclass), new nodes with node(..., new=rev)."""
REV = 11
PREV = 10
REV_DATE = {11: "2026-12-15", 10: "2026-12-15", 9: "2026-12-15", 8: "2026-12-15", 7: "2026-12-15", 6: "2026-12-15", 5: "2026-12-15", 4: "2026-12-15", 3: "2026-12-15", 2: "2026-12-15"}
REV_NAME = {11: "R11", 10: "R10", 9: "R9", 8: "R8", 7: "R7", 6: "R6", 5: "R5", 4: "R4", 3: "R3", 2: "R2"}
FILL = {11: "#ffee58", 10: "#fff9c4", 9: "#ffffff", 8: "#ffffff", 7: "#ffffff", 6: "#ffffff", 5: "#ffffff", 4: "#ffffff", 3: "#ffffff", 2: "#ffffff"}      # SVG fill / drawio background
CSS = {11: "background-color:#ffee58;", 10: "background-color:#fff9c4;", 9: "", 8: "", 7: "", 6: "", 5: "", 4: "", 3: "", 2: ""}

HL = False   # True = show the revision highlighter (yellow marks, legend, R-tags); False = hidden for readers
if not HL:
    FILL = {k: "none" for k in FILL}
    CSS = {k: "" for k in CSS}

def legend(items):
    """highlighter legend entries (empty when the highlighter is hidden)"""
    return items if HL else []

def norm(r):
    """revisions older than PREV lose their highlight; nothing is highlighted when HL is False"""
    return r if (HL and r >= PREV) else 0

class HP(str):
    rev = 0
def H(text, rev=REV):
    s = HP(text); s.rev = norm(rev); return s
def rev_of(p):
    return getattr(p, "rev", 0)

# ---- change log (written to CHANGELOG.md by make_diagram.py) ----
LOG = {
 11: ["마이크·소리·카메라 스펙과 안경↔폰 전송 경로·안경 하드웨어 단서를 새로 조사해 반영(근거 E32·E33). E 시간 순서도 위쪽에 '스펙 카드' 12장 추가 — 마이크 개수·위치, 안경→폰 소리 형식, 채널 수, 폰→안경 소리(TTS), 노이즈·에코 제거, 사진·영상 녹화·Live AI 영상 숫자, 연결 방식(BLE·L2CAP·Wi-Fi Direct·DataX 메시지 계층, 앱에서 확인된 것만), 안경 하드웨어",
      "E의 ③ ④ ⑩ ⑬ ㉔ 박스에 해당 내용을 짧게 추가. F 체크리스트에 Q18(소리 형식), Q19(노이즈 제거·말한 사람 판별), Q20(전송 길) 추가",
      "정정: ㉔ 'Wi-Fi Direct 등으로 보냄(추정)'을 '전환하는 코드가 있음(실제 사용은 로그로 확인)'으로 표현 변경 — 전환 요청·성공 문구가 앱에 있음",
      "연결 설명은 확인된 클래스·문구 이름만 남기고 추정 문장은 제거",
      "형광펜 단계 이동: R10은 연한 노랑, R9 표시는 해제(R10에서 전부 다시 쓴 박스도 이번에 안 바뀐 것은 표시 해제)"],
 10: ["구조 정리: 겹치는 설명을 합치고 중요하지 않은 것은 삭제. 흐름도 A(meta-ai-glasses-flow)는 통합 도면에서 제외하고 archive/로 이동(A의 내용은 E에 합침, 근거 표는 evidence.md만 유지). 통합 도면 순서는 E → B → C → D → F",
      "E 시간 순서도: 모든 박스를 쉬운 말로 다시 씀(약어는 도면 위쪽 '용어 카드'에서 한 번만 풀이, 이 도면만 봐도 이해되게). 위쪽에 4갈래 경로 요약 띠와 용어 카드 16개를 추가, 박스 아래에 '▶ 자세히: B/C/D 도면' 연결 표시, 함수 이름·세부 플래그 등 사람이 한눈에 알기 어려운 내용은 삭제",
      "B: 처리 결과 갈래(O1~O5, ③ 그룹)를 삭제 — E ⑪과 같은 내용. C: 지터 측정(I2)·드롭 기록(B3b) 삭제. D: 이름만 확인한 항목(X5) 삭제",
      "F 체크리스트: 'E 도면 위치' 열 추가(Q16→㉔ 식으로 도면 박스와 연결)",
      "형광펜 단계 이동: R9는 연한 노랑, R8 표시는 해제"],
 9: ["시간 순서도 ⑨ '시각 의도 선판단' 박스에 '무슨 모델이 하나'를 추가: 별도 시각 전용 모델이 아니라 ⑧의 판별기 계열이 부분 전사로 미리 돌며(낙관적 NLU, 한 단계 추측, RBC 추측기) 시각 의도를 잡는 것으로 보임. 어느 모델이 냈는지 가리키는 값(speculationSource) 목록은 분석에서 못 찾음",
     "㉔ Live AI 영상 박스와 ⑩ 사진 박스에 해상도·프레임레이트 단서를 추가: 폰이 안경에 영상 형식(코덱·가로·세로·프레임레이트·비트레이트·캡처 프레임레이트)을 지정하는 코드, 말 시작 시 720·960·비트레이트 200000으로 올리는 상수, 단발 사진의 mid-res·high-res 플래그. 기본값과 단계표는 서버에서 내려오는 값이라 앱에서 확인 불가",
     "근거 E31 신규, 체크리스트에 시나리오 S10과 항목 Q16·Q17(영상 품질·사진 크기 실측) 추가",
     "형광펜 단계 이동: R8은 연한 노랑, R7 표시는 해제"],
 8: ["시간 순서도에 'Start Live AI' 분기 구간(㉒~㉗: 시작 판정과 지원 조건, 별도 세션 열기, 안경 카메라·마이크, 서버 응답, 응답 재생, 일시정지·종료)과 시계 막대 'Live AI 연결 감시'를 추가. 또 ⑪ '처리 주체 결정'에서 갈라지는 두 경로 ⑪-가(로컬 도구: 정해진 기능을 폰이 직접 실행)와 ⑪-나(온디바이스 LLM: 이미지 설명·범위 밖 대화)를 노드와 화살표로 분리하고 구분 기준을 적음. 그리고 ⑧ '판별기 병렬 실행' 박스를 E번만 봐도 이해되게 다시 씀: RBC(규칙표)·FLLM(폰 소형 LLM)·NLU(조건부 자연어 이해)·PLLM(통화·메시지 폰 LLM)·STITO(음성 직접 입력 엔진)를 각각 한두 문장으로 풀고, 동시에 도는 것과 조건부로 도는 것, 투기 실행의 뜻을 적음. 이어서 ⑦ 'ASR 결과·말 끝 판정' 박스를 쉬운 말로 다시 씀: 부분 전사, 투기적(임시) 끝점과 확정 끝점, 끝났다고 판단하는 근거(무음 길이·신경망 점수), 언어별 기준값(서버 설정 + 앱 설정 덮어쓰기), N-best의 뜻",
     "형광펜 단계 이동: R7은 연한 노랑, R6 표시는 해제(시간 순서도의 나머지 박스 표시도 사라짐)"],
 7: ["신규 도면 meta-ai-logcheck(통합 도면의 F)와 문서 logcat-checklist.md: 안경이 생겼을 때 '분석에서 못 찾음'·'서버에서 내려오는 값' 항목을 logcat으로 확인하는 체크리스트 — 시나리오 10개(S0~S9), 항목 15개(Q1~Q15), 항목마다 볼 로그 문자열(앱 안에서 모두 존재 확인)과 읽는 법",
     "로그 문자열 45개를 앱의 네이티브 문자열·dex와 자동 대조(1개는 자바 쪽 문자열이라 태그 StellaAssistantStreamManager로 걸러 볼 수 있음, 추정)",
     "형광펜 단계 이동: R6는 연한 노랑, R5 표시는 해제"],
 6: ["신규 도면 meta-ai-timeline(통합 도면의 E): 한 번의 호출을 시간 순서로 그린 시퀀스형 도면 — 6개 구간(호출·검증, 오디오 입력, 판별·촬영, 처리·응답, 끼어들기, 후속·종료), 6개 레인(안경, 폰 3종, 서버, 폰 응답), 오른쪽에 시계·버퍼가 켜진 구간 막대",
     "통합 도면 순서를 A(구조) → E(시간 순서) → B → C → D로 변경. E는 A~D의 내용을 시간축에서 다시 이어 주는 도면",
     "형광펜 단계 이동: R5는 연한 노랑, R4 표시는 해제"],
 5: ["새 발견: 앱 Java 쪽 종료 사유 열거형(이름만 확인) — SESSION_TIMEOUT, MSS_INACTIVITY_TIMEOUT, SILENCE_TRIGGERED, CONSECUTIVE_FALSE_BARGE_IN, CONSECUTIVE_SILENT_INTERACTIONS, CROSS_TALK_TRIGGERED, PREVIOUS_TTS_RESUMED 등. D에 ⑬ 노드와 E30 항목 추가",
     "정정: 오탐 뒤 이전 TTS를 재개하는 경로가 있을 수 있음(PREVIOUS_TTS_RESUMED 사유 존재). 이전의 '재개 코드를 못 찾음'은 '분석에서 못 찾음'으로 표현을 낮추고 C의 오탐 노드에 주석 추가",
     "ASR 타임아웃 값: Asr.cpp 타임아웃 경로에 ms 리터럴이 없어 호출자가 넘기는 값으로 읽힘(설정 키는 분석에서 못 찾음)",
     "연속 오탐 기준: 카운트는 SubInteractionManager가 세지만 세션을 멈추는 함수는 개수를 비교하지 않고 이벤트 플래그만 보는 것으로 읽힘(추정). 기준 횟수는 분석에서 못 찾음",
     "형광펜 단계 이동: R4는 연한 노랑, R3 표시는 해제"],
 4: ["신규 도면 meta-ai-session-lifetime(통합 도면의 D): 세션 유지·종료·타임아웃 조건 — 폰 침묵 타이머(6000 상수), ASR·끼어들기 대기, 안경이 세션을 쥐는 후속 질문 창·재생 유지·keep-alive 임대, 그 밖의 중단 조건",
     "evidence E30(세션 유지·종료·타임아웃 조건) 신규",
     "용어 구분 도입: '서버에서 내려오는 값이라 앱에서 확인 불가'(MobileConfig 키만 앱에 있음)와 '분석에서 못 찾음'(코드에 있을 수 있으나 이번에 못 찾음)을 나눠 표기",
     "통합 도면에 D 섹션 추가(A의 ③ 컴패니언 연결·세션 유지에 확대 표시), E29·도면 C의 '서버 설정이라 미확인' 문구를 새 용어로 교체",
     "형광펜 단계 이동: R3는 연한 노랑, R2 표시는 해제"],
 3: ["신규 도면 meta-ai-audio-bargein.svg/.drawio: 입력 오디오 버퍼 경로(①)와 끼어들기(barge-in) 흐름(②)",
     "evidence E28(끼어들기 동작), E29(입력 오디오 버퍼 처리) 신규",
     "E27의 끼어들기 항목 정정: 웨이크워드 요구는 모든 끼어들기가 아니라 일부 턴(서버 중심 최종 PLLM 턴, 응답 전 턴)으로 보임",
     "meta-ai-intent-detail: 웨이크워드 노드 문구 정정, 서버 전송 노드에 보관·몰아보내기·드롭 보정 추가",
     "meta-ai-glasses-flow: ④(웨이크워드), ⑤-3(프리롤·VAD), 조건부 오디오 로깅 노드에 요약과 상세 도면 포인터 추가",
     "E28 보강: 오탐의 정의(무음으로 끝난 끼어들기), 서버 턴 끼어들기 경로(StartOfUserSpeech), Vad4BargeInDetector 층별 구조",
     "meta-ai-audio-bargein: ③ Vad4BargeInDetector 내부 구조 그룹 추가, 서버 턴 경로·오탐 설명 반영",
     "통합 도면 meta-ai-all-in-one(.svg/.drawio/.png): 세 도면을 A·B·C로 한 장에 합침(A의 ⑦·마이크 스트림 처리에 확대 표시)",
     "참고: meta-ai-glasses-flow.png, meta-ai-intent-detail.png는 형광펜 도입 전 이미지라 최신이 아님 — 최신 그림은 meta-ai-all-in-one.png/.svg",
     "형광펜 표시 도입: 진한 노랑 = 이번 수정, 연한 노랑 = 직전 수정"],
 2: ["E24: 세션 구조(서버 중심 연결 허브 vs 온디바이스 엔진 세션), 서버 오디오 일시 중지, 첫 턴 복구 근거 추가",
     "E26(판별 모델 포함 여부·로드 시점·크기 단서·호출 순서), E27(핫워드 검증 시점·서버 오디오 보류·오디오 점유) 신규",
     "meta-ai-intent-detail: '실행 순서와 로드 시점' 노트, 서버 전송 노드 문구, 웨이크워드 노드 문구 갱신"],
}
