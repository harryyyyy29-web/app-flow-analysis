#!/usr/bin/env python3
"""Time-ordered (sequence style) diagram of one AI call: glasses question -> answer -> barge-in -> follow-up/end.
Usage: make_timeline.py <outdir>  -> meta-ai-timeline.svg / .drawio"""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"
EV_TAG_COLOR = "#455a64"
STYLE = {
    "obs": dict(fill="#e8f5e9", stroke="#2e7d32", dash=False),
    "inf": dict(fill="#fff3e0", stroke="#ef6c00", dash=True),
    "unk": dict(fill="#eeeeee", stroke="#757575", dash=True),
    "user": dict(fill="#e3f2fd", stroke="#1565c0", dash=False),
}
NEWREV = 9   # unchanged boxes are not highlighted; boxes changed this round get rev=11
TITLE = "Meta AI 앱: 한 번의 호출을 시간 순서로 — 안경 질문 → 응답 → 끼어들기 → 후속 질문·종료"
SUB = ("com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · 위에서 아래로 시간이 흐름 · "
       "안경 쪽 동작과 서버 내부는 앱에서 안 보여 추정 · ▶ 표시가 있는 박스는 B·C·D 도면에서 확대")

LANE_X0, LANE_PITCH, LANE_W = 130, 270, 250
LANES = [("A", "안경(웨어러블)", "#1565c0"), ("B", "폰: 세션·서버 전송", "#2e7d32"), ("C", "폰: 입력·ASR", "#2e7d32"),
         ("D", "폰: 판별기", "#2e7d32"), ("E", "서버(Meta 클라우드)", "#ef6c00"), ("F", "폰: 응답·끼어들기", "#2e7d32")]
LANE_IDX = {k: i for i, (k, _, _) in enumerate(LANES)}
BAR_X0, BAR_PITCH, BAR_W = 1760, 36, 30
W = 2080
STRIP_Y, STRIP_H = 84, 104
TERM_Y, TERM_H = 200, 238
SPEC_Y, SPEC_H, SPEC_PITCH, SPEC_CH = 454, 292, 84, 78
HEAD_Y, HEAD_H = SPEC_Y + SPEC_H + 16, 40
ROW_Y0, GAP = HEAD_Y + 64, 66

N = {}
def step(i, lane, kind, title, body, tags=""):
    _t = tags.split()
    zoom = ", ".join(t[1:] for t in _t if t.startswith(">"))
    tags = " ".join(t for t in _t if not t.startswith(">"))
    N[i] = dict(id=i, lane=lane, kind=kind, title=title, body=[body] if isinstance(body, str) else body, tags=tags, zoom=zoom,
                x=LANE_X0 + LANE_IDX[lane] * LANE_PITCH, w=LANE_W, y=0, h=0, row=0)

step("A1", "A", "inf", "① 호출 — 안경이 먼저 알아들음", "안경이 'Hey Meta'를 1차로 감지함(안경 안의 동작이라 앱에서는 안 보임, 추정). 감지되면 폰에 연결을 열고 소리를 보내기 시작함. 폰에는 상시 호출어 감지가 없음.", "E2 E11")
step("B1", "B", "obs", "② 폰이 호출어를 다시 확인", "안경이 보낸 첫 소리를 폰의 작은 ASR이 다시 들어 호출어가 맞는지 확인함. 없으면 'Wake word not found'로 연결을 닫음. 확인 결과는 서버에도 알림.", "E2 E11 E27")
step("A2", "A", "obs", "③ 소리를 폰으로 전송", "안경 마이크 소리를 압축(Opus)해서 폰으로 계속 보냄. 마이크 개수·채널·압축·전송 길 숫자는 위 '스펙 카드' 참고(샘플레이트·채널은 스트림 시작 때 오는 헤더 값이라 앱 코드에 없음).", "E14 E32 E33")
step("C1", "C", "obs", "④ 폰이 소리로 복원", "조각난 압축 데이터를 모아 소리(PCM)로 풀어 줌. 스트림 설명(헤더)이 오기 전 조각은 버림. 이후 ASR·VAD·판별이 모두 이 소리를 씀.", "E14 E29 E32 >C")
step("B2", "B", "obs", "⑤ 서버에도 원본 소리 복사", "서버 중심 세션에서는 원본 소리를 서버에도 보냄. 호출어 확인이 끝나기 전에는 잠시 쥐고 있다가, 통과하면 한꺼번에 보냄.", "E24 E27 E29 >C")
step("C2", "C", "obs", "⑥ 말 시작 잡기 → 폰 ASR", "최근 소리를 계속 보관(프리롤)해 말 첫머리가 잘리지 않게 함. VAD가 말 시작을 잡으면 폰 ASR이 받아쓰기를 시작함. 폰 ASR은 지원 언어이고 리소스가 받아져 있을 때만 켜짐.", "E3 E19 E29 >C")
step("SV1", "E", "inf", "서버도 같은 소리로 받아쓰기", "서버 ASR·서버 모델이 같은 소리로 병행함(추정). 폰과 서버 중 먼저 끝난 쪽 결과를 쓰는 것으로 보임(추정). 서버 내부는 앱에서 안 보임.", "E19 E22 E24")
step("C3", "C", "obs", "⑦ 받아쓴 글과 '말이 끝났나' 판단", [
    "ASR이 말하는 동안 글자를 계속 고쳐 적음(부분 전사). 후보 문장을 점수순으로 여러 개 받음(N-best).",
    "말이 끝난 것 같으면 '아마 끝'(투기적 끝점)을 먼저 알려, 폰이 미리 의도 분석을 시작함.",
    "더 기다려도 말이 없으면 '진짜 끝'(확정 끝점)으로 확정. 둘 사이의 기다리는 시간은 분석에서 못 찾음.",
    "끝 판단 기준은 언어마다 다르고 서버 설정으로 받음(서버에서 내려오는 값이라 앱에서 확인 불가)."], "E3 E19")
step("D1", "D", "obs", "⑧ 판별기들이 '무슨 요청인지' 분류", [
    "RBC와 FLLM을 동시에 돌림. RBC는 정해진 말투를 규칙표로 바로 잡고, FLLM은 폰 안 소형 LLM이 의도와 '사진이 필요한가'를 분류함.",
    "NLU는 둘이 통화·메시지로 이미 잡았으면 건너뛰고, 아니면 돌려서 의도와 세부(이름·내용)를 뽑음.",
    "PLLM(통화·메시지 전용)과 STITO(소리를 직접 받는 엔진, 추정)는 설정에 따라 FLLM 대신 주 판별기가 됨. 어느 모드인지는 서버에서 내려오는 값이라 앱에서 확인 불가.",
    "말하는 중간 글로도 미리 돌려 보고, 확정된 글이 오면 결과를 바꿈."], "E13 E21 E25 E26 >B")
step("D2", "D", "obs", "⑨ 사진이 필요한 질문인지 미리 판단", [
    "'지금 보이는 게 뭐야'처럼 보는 것에 대한 질문인지를 말이 끝나기 전의 부분 글로 미리 판단함.",
    "별도 시각 전용 모델이 아니라 ⑧의 판별기들이 함(온디바이스 NLU를 먼저 돌려 보는 등). 어느 모델이 낸 판단인지는 분석에서 못 찾음.",
    "맞으면 확정 전에 안경에 촬영을 요청함."], "E18 E20 E31")
step("A3", "A", "inf", "⑩ 안경이 사진 촬영", "사진을 찍어 폰으로 보냄. 사진은 '중간 해상도'와 '고해상도' 두 방식이 있는 것으로 보임. 실제 가로·세로 크기는 서버 설정이거나 안경 쪽이라 앱에서 확인 불가(스펙 카드: 공개 사양 3024×4032 세로).", "E5 E18 E31 E32")
step("D3", "D", "obs", "⑪ 누가 처리할지 정하기", [
    "⑧의 결과로 처리 담당을 고름(정확한 분기식은 분석에서 못 찾음).",
    "정해진 기능(볼륨 등) → 폰이 바로 실행(⑪-가).",
    "이미지 설명이나 범위 밖(OOD) 대화이고 오프라인이거나 온디바이스 전용일 때 → 폰 안의 큰 모델(⑪-나).",
    "그 밖에는 서버(⑫). 아무도 못 맞추면 범위 밖으로 보고 서버로 넘김.",
    "'Start Live AI'이면 ㉒로 감."], "E13 E21")
step("LT", "C", "obs", "⑪-가 로컬 도구로 처리", "모델 없이 폰이 정해진 기능을 바로 실행함. 예: 볼륨 올리기·내리기·확인. '지금 보이는 게 뭐야'에는 해당하지 않을 것으로 추정. 답 문구는 폰 TTS로 읽는 것으로 보임(추정).", "E10 E21")
step("LL", "B", "obs", "⑪-나 폰 안의 큰 모델로 처리", "폰 안의 큰 모델이 답을 직접 만듦. 찍은 사진을 설명하거나(Omni VLM) 범위 밖 대화에 답함(온디바이스 챗봇). 네트워크 상태와 '온디바이스 전용' 설정에 따라 고름. 모델 파일은 APK에 없고 설치 후 받는 구조로 보여, 이 폰에 있는지는 확인 못함.", "E15 E16")
step("SV2", "E", "inf", "⑫ 서버가 답 만들기", "서버 모델이 사진·소리를 보고 답(텍스트 또는 음성)을 만듦. 폰이 못 하거나 실패하면 서버가 이어받음. 서버 내부는 앱에서 안 보임.", "E7 E8 E24")
step("F1", "F", "obs", "⑬ 답을 소리로 준비", "서버가 보낸 음성(Opus)을 그대로 쓰거나, 텍스트를 폰 TTS(NGTTS·Kotoba)로 합성함. 어느 쪽인지는 서버에서 내려오는 값이라 앱에서 확인 불가. 폰 합성음은 24kHz 모노 PCM이며 Opus CELT로 압축해 안경에 보냄(비트레이트는 안경이 알려 줌).", "E9 E32")
step("A4", "A", "obs", "⑭ 안경에서 재생", "폰이 보낸 음성을 안경 스피커로 재생함. 처리·재생 중에는 안경이 세션을 닫지 않도록 폰이 '유지' 신호(keep-alive)를 보냄.", "E9 E30 >D")
step("C4", "C", "obs", "⑮ AI가 말하는 중에도 마이크는 계속", "재생 중에도 마이크 소리가 계속 들어오고, 끼어들기 감지기가 사용자 말소리를 찾음. 확신이 낮으면 ASR로 한 번 더 확인함.", "E28 E29 >C")
step("F2", "F", "obs", "⑯ 끼어들기 허용 확인 → 재생 중지", "일부 턴은 호출어로 시작해야만 끼어들 수 있음(나머지 턴 규칙은 분석에서 못 찾음). 통과하면 'TtsControl'로 재생을 끊고 새 턴을 엶. 서버가 말하는 턴은 다른 입구(StartOfUserSpeech)로 들어옴.", "E28 >C")
step("A5", "A", "inf", "⑰ 안경: 말 멈춤", "TtsControl을 받으면 재생을 멈춤(안경 쪽 동작은 추정).", "E28")
step("F3", "F", "obs", "⑱ 새 턴: 진짜 말 vs 오탐", "진짜 말하면 ASR부터 정상 처리. 말 없이 조용하면 '오탐'으로 닫고 연속 횟수를 셈. 연속되면 세션 종료(기준 횟수는 분석에서 못 찾음). 끊긴 답을 이어 재생하는 길이 있는지도 분석에서 못 찾음.", "E28 E30 >C")
step("F4", "F", "obs", "⑲ 후속 질문 창", "답이 끝나면 폰이 '후속 질문 창'을 요청하고, 그동안 안경이 세션을 쥠. 새 말이 오면 창은 취소됨. 길이는 서버에서 내려오는 값이라 앱에서 확인 불가.", "E30 >D")
step("B3", "B", "obs", "⑳ 폰 침묵 타이머", "말·동작이 없으면 6000(ms로 보면 6초) 뒤 '침묵'으로 세션을 끝냄. 설정이 이 값을 덮어쓰는지, 끼어들기 직후에도 같은지는 분석에서 못 찾음.", "E30 >D")
step("B4", "B", "obs", "㉑ 세션 종료", "종료 사유(시간 초과, 침묵, 연속 오탐 등)를 기록하고 세션을 정리함. 오디오 로그는 동의 조건을 통과했을 때만 업로드함.", "E14 E30")
step("L1", "D", "obs", "㉒ Live AI 시작 판단", [
    "'Start Live AI'는 ⑧에서 전용 의도로 분류됨. 안경 버튼이나 앱 화면 버튼으로도 시작할 수 있음.",
    "시작 전에 지원 조건을 확인함: 지역, 자격, 언어(이 빌드는 영어), 기기. 하나라도 안 맞으면 시작하지 않음. 지역 목록은 서버 설정이라 앱에서 확인 불가."], "E12 E17")
step("L2", "B", "obs", "㉓ Live AI 전용 세션 열기", "일반 호출과 다른 별도 세션임. 마이크 스트림이 필요하고, 서버 연결(RP)에 Live AI용 연결을 붙여 영상을 계속 보냄. 연결이 멈췄는지 지켜보는 타이머가 있음(값은 서버에서 내려오는 값이라 앱에서 확인 불가).", "E6 E12 E30")
step("A6", "A", "inf", "㉔ 안경: 카메라·마이크 계속 사용", [
    "세션 내내 카메라와 마이크를 씀. 영상은 Wi-Fi Direct로 옮겨 보내는 코드가 있음(전환 요청·성공 문구가 앱에 있음, 실제 사용은 로그로 확인).",
    "영상 형식(가로·세로·프레임레이트·비트레이트)은 폰이 안경에 지정함. 기본값과 품질 단계표는 서버에서 내려오는 값이라 앱에서 확인 불가.",
    "사용자가 말을 시작하면 영상 품질을 올리는 상수(720·960)가 있음(조건은 추정).",
    "안경은 보내기 대기열을 보고 품질을 스스로 올리고 내리는 설정 항목(ABR)이 있음. 숫자는 스펙 카드 참고."], "E12 E31 E32 E33")
step("L3", "E", "inf", "㉕ 서버: 영상·소리로 응답", "서버가 영상 프레임과 소리를 함께 보고 답함(추정). 서버가 폰에 직접 동작을 지시하는 길도 있음. 서버 내부는 앱에서 안 보임.", "E6 E7 E12")
step("L4", "F", "obs", "㉖ 응답 재생", "응답이 오면 ⑬·⑭처럼 안경에서 재생함. 재생 뒤 세션을 끝내는 경로가 있으나 조건은 분석에서 못 찾음. Live AI 중 끼어들기·침묵 규칙이 일반 호출과 같은지도 분석에서 못 찾음.", "E9 E12 E28")
step("L5", "B", "obs", "㉗ 일시정지·종료", "터치패드 탭으로 일시정지·재개. 종료: 'Stop Live AI' 말, 다른 세션 시작, 배터리 부족·과열, 서버 사유(복구 불가 오류·응답 정체 등), 연결 정체. 시간 값은 서버에서 내려오는 값이라 앱에서 확인 불가.", "E12 E30 >D")

for _i in ("A2", "C1", "A3", "F1", "A6"):
    N[_i]["rev"] = 11; N[_i]["hlbody"] = True

ROWS = [["A1"], ["B1"], ["A2", "C1"], ["B2", "C2", "SV1"], ["C3", "D1"], ["D2", "A3"], ["LL", "LT", "D3", "SV2"],
        ["F1", "A4"], ["C4", "F2"], ["F3", "A5"], ["F4", "B3"], ["B4"],
        ["L1"], ["A6", "L2"], ["L3"], ["L4"], ["L5"]]
PHASES = [("① 호출·검증", 1, 2), ("② 오디오 입력", 3, 4), ("③ 판별·촬영", 5, 6), ("④ 처리·응답", 7, 8),
          ("⑤ 끼어들기", 9, 10), ("⑥ 후속·종료", 11, 12), ("⑦ 분기: Start Live AI", 13, 17)]
# bars: (id, label, first_row, last_row, kind, description)
BARS = [
    ("b1", "서버 오디오 보관", 2, 4, "obs", "서버 오디오 보관: 웨이크워드 승인 전까지 보관하고 승인되면 몰아서 전송. 한도는 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b2", "프리롤 버퍼", 3, 5, "obs", "프리롤 버퍼: 최근 오디오를 계속 보관해 두었다가 말 시작이 잡히면 ASR 앞에 붙임. 길이는 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b3", "keep-alive 임대", 5, 8, "obs", "keep-alive 임대: 폰 처리 중 안경이 턴을 닫지 않게 붙잡음. 최대 시간은 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b4", "재생 유지", 8, 10, "obs", "재생 유지: TTS가 재생되는 동안 세션을 유지. 사용 여부·상한·임대 시간은 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b5", "후속 질문 창", 11, 11, "obs", "후속 질문 창: 안경이 세션을 쥠. 길이는 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b6", "침묵 6초", 11, 11, "obs", "침묵 타이머: 코드 상수 6000(ms로 보면 6초). 설정이 덮어쓰는지는 분석에서 못 찾음."),
    ("b7", "로깅 링버퍼", 3, 12, "obs", "로깅 링버퍼: 타임스탬프 링버퍼에 오디오를 보관하다가 동의 조건을 통과하면 업로드. 상한은 서버에서 내려오는 값이라 앱에서 확인 불가."),
    ("b8", "Live AI 연결 감시", 14, 17, "obs", "Live AI 연결 감시: 연결이 멈췄는지 지켜보는 타이머. 정체 판단 기준·재시도 간격·유예 시간·응답 대기 시간은 서버에서 내려오는 값이라 앱에서 확인 불가."),
]
# edges: (id, src, dst, label, kind)
EDGES = [
    ("e1", "A1", "B1", "스트림 세션 열기", "inf"),
    ("e2", "B1", "C1", "검증 통과", "obs"),
    ("e3", "A2", "C1", "Opus 프레임", "obs"),
    ("e4", "C1", "C2", "PCM", "obs"),
    ("e5", "C1", "B2", "서버용(추정)", "inf"),
    ("e6", "B2", "SV1", "원본 Opus", "obs"),
    ("e7", "C2", "C3", "", "obs"),
    ("e8", "C3", "D1", "", "obs"),
    ("e9", "D1", "D2", "", "obs"),
    ("e10", "D2", "A3", "촬영 요청", "obs"),
    ("e11", "A3", "D3", "사진", "inf"),
    ("e12", "D2", "D3", "", "obs"),
    ("e13", "D3", "SV2", "", "obs"),
    ("e13a", "D3", "LT", "", "obs"),
    ("e13b", "D3", "LL", "이미지 설명·범위 밖 대화이면", "obs"),
    ("e13c", "LT", "F1", "폰 TTS(추정)", "inf"),
    ("e13d", "LL", "F1", "폰 TTS(추정)", "inf"),
    ("e14", "SV2", "F1", "오디오 또는 텍스트", "obs"),
    ("e15", "F1", "A4", "재생 오디오", "obs"),
    ("e16", "A4", "C4", "마이크는 계속 들어옴", "obs"),
    ("e17", "C4", "F2", "SpeechDetected", "obs"),
    ("e18", "F2", "A5", "TtsControl", "obs"),
    ("e19", "F2", "F3", "", "obs"),
    ("e20", "F3", "F4", "정상 종료되면", "obs"),
    ("e21", "F4", "B3", "말이 없으면", "obs"),
    ("e22", "B3", "B4", "", "obs"),
    ("eL1", "D3", "L1", "Start Live AI 의도면", "obs"),
    ("eL2", "L1", "L2", "지원 조건 통과", "obs"),
    ("eL3", "A6", "L2", "", "inf"),
    ("eL4", "L2", "L3", "영상 프레임", "obs"),
    ("eL5", "L3", "L4", "응답", "obs"),
    ("eL6", "L4", "L5", "종료 조건에 걸리면", "obs"),
]
LEGEND = [("obs", "코드·문자열에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 / 안경 쪽"), ("unk", "미확인")]
LEG_X = 30

# ---------------------------------------------------------------- helpers
def cw(ch):
    o = ord(ch)
    return 12.0 if (o >= 0x1100 and (o <= 0x11ff or 0x2e80 <= o <= 0xd7ff or 0xff00 <= o <= 0xffef)) else 6.4

def wrap(text, maxw):
    lines, cur, curw = [], "", 0.0
    for ch in text:
        w = cw(ch)
        if curw + w > maxw and cur:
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

def lines_of(n):
    out = []
    if len(n["body"]) == 1:
        out = wrap(n["body"][0], n["w"] - 24)
    else:
        for p in n["body"]:
            ls = wrap("▸ " + p, n["w"] - 34)
            out += [ls[0]] + ["\u00a0\u00a0\u00a0" + l for l in ls[1:]]
    if n.get("zoom"):
        out.append("▶ 자세히: " + n["zoom"] + " 도면")
    return out

PATHS = [("가. 정해진 기능 (볼륨 조절 등)", "폰이 모델 없이 바로 실행하고 폰 TTS로 답함. 서버를 거치지 않음 (⑪-가)"),
         ("나. 이미지 설명·범위 밖 대화 (오프라인)", "폰 안의 큰 모델이 직접 답함 (⑪-나). 이 폰에 모델이 있는지는 확인 못함"),
         ("다. 단발 질문: '지금 보이는 게 뭐야'", "말하는 중에 사진을 미리 찍고, 서버가 사진·소리를 보고 답함 (⑨~⑭)"),
         ("라. 'Start Live AI'", "전용 세션을 열고 영상을 계속 서버로 보내며 대화함 (㉒~㉗)")]
TERMS = [("웨이크워드", "'Hey Meta' 같은 호출어. 1차 감지는 안경, 폰은 세션마다 다시 확인함"),
         ("VAD", "말이 시작되고 끝나는 순간을 잡는 작은 모델"),
         ("ASR", "소리를 글자로 바꾸는 음성 인식. 폰에서 하는 것과 서버에서 하는 것이 있음"),
         ("N-best", "ASR이 한 발화에 대해 내는, 점수순 후보 문장 여러 개"),
         ("끝점", "말이 끝났다고 판단하는 지점. '투기적'은 아마 끝, '확정'은 진짜 끝"),
         ("RBC", "정해진 말투를 규칙표로 바로 잡는 가장 가벼운 판별기"),
         ("FLLM", "폰 안의 소형 LLM. 요청 의도와 '사진이 필요한가'를 분류함"),
         ("NLU", "앞 판별기가 못 잡은 요청의 의도와 세부(이름·내용)를 뽑는 모델"),
         ("PLLM", "통화·메시지 전용 폰 LLM. 전화 걸기·문자 보내기를 판단함"),
         ("STITO", "소리를 직접 받아 받아쓰기와 의도를 함께 내는 폰 안 엔진(추정)"),
         ("OOD", "범위 밖. 어느 판별기도 맞추지 못한 요청"),
         ("TTS", "글자를 음성으로 바꾸는 것. 서버가 만든 음성을 쓰거나 폰이 합성함(NGTTS·Kotoba)"),
         ("끼어들기", "AI가 말하는 중에 사용자가 말해서 AI를 끊는 것 (barge-in)"),
         ("keep-alive", "폰이 안경에 보내는 '세션 닫지 마' 신호"),
         ("RP", "폰과 Meta 서버 사이의 연결. Live AI 영상도 이 연결로 감"),
         ("서버에서 내려오는 값", "앱이 서버에서 받는 설정(MobileConfig). 이름만 앱에 있고 값은 앱에서 확인 불가")]
for _, _d in PATHS + TERMS:
    assert len(wrap(_d, 470)) <= 2, _d

SPEC_TITLE = "스펙 카드 — 마이크·소리·카메라·전송 (안경 안쪽은 앱에서 안 보여 이름·문구 근거만. '외부'는 앱이 아니라 공개 자료)"
SPECS = [
 ("마이크 개수·위치", "앱 안 소개 문구에 '5-mic system'(5개). 코드엔 개수 상수 없음. 위치 이름 21종(코·관자놀이 등)은 여러 기종 공통 목록이라 개수가 아님. 외부: 제품 페이지도 5-mic 배열 [E32]"),
 ("안경 → 폰 소리 형식", "Opus로 압축(멀티스트림 계열). 형식 이름: raw / 코 마이크+raw / sain 다채널, 모두 '말한 사람 표시' 포함(이름만 확인). 샘플레이트·비트레이트는 코드에 없음 [E32]"),
 ("폰에 들어온 뒤 채널 수", "일반 질문 경로는 코드에 고정값 없음(스트림 헤더로 정해짐). 실시간 통역만 3채널 옵션과 채널별 마이크 위치. 서버행 RTC는 일부 용도에서 채널 2개 이상이면 multiopus [E32]"),
 ("폰 → 안경 소리 (TTS)", "폰 합성: 24kHz·모노·16bit → Opus CELT CBR(지원 8·12·16·24·48kHz). 서버 음성은 Opus 모노. 비트레이트는 안경이 알려 줌(값은 안경이 보냄) [E32]"),
 ("노이즈·에코 제거", "폰 앱에 노이즈 억제 모델 로더 있음(모델은 받는 구조, 어시스턴트 소리에 쓰는지는 못 찾음). 도구 옵션 이름이 'AEC 후 → Opus 인코딩 후'라 안경에서 AEC→Opus 순(추정). 안경 기능: 대화 집중·마이크 자동 조정 [E32]"),
 ("카메라: 사진 (단발)", "코드엔 중간·고해상도 플래그만 있고 숫자 없음. 앱 안 사진 후처리 모델 파일명에 3024x4032. 외부: 12MP 초광각, 3024×4032 세로 전용 [E31 E32]"),
 ("카메라: 영상 녹화 설정", "앱 설정 선택지: 1080p 30·60fps, 1920x1440 30, 2K 30, 3K 30(세로 전용 포함), 24·25fps. 기종별 대응은 앱에서 못 봄. Live AI 스트림과는 별개 [E32]"),
 ("카메라: Live AI 영상", "폰이 코덱·가로·세로·fps·비트레이트를 지정, 안경이 대기열 보고 품질 자동 조절(ABR). 기본 숫자는 서버 값. 말 시작 시 720·960·200000. 외부: 개발자 툴킷 최대 720x1280, 2~30fps [E31 E32]"),
 ("연결: 블루투스", "BLE GATT로 연결·특성 읽기 → 읽은 PSM 값으로 L2CAP 소켓 생성(블루투스 클래식 소켓도 있음) → 소켓마다 IOLink 생성 → airshield 보안 스트림·DataX 서비스 클래스. 통화·음악용 HFP·A2DP 코드도 있음 [E33]"),
 ("연결: Wi-Fi Direct", "링크 전환(LinkSwitch) 코드 안에 Wi-Fi Direct 그룹 만들기·요청·임대 코드가 있음. Live AI는 전환 요청·성공 문구가 있음. SoftAP 소켓 경로와 StartSoftApRequest도 있음. 실제로 어떤 데이터가 타는지는 로그 확인 [E33]"),
 ("연결: 메시지 계층·암호", "앱 안 메시지 계층은 DataX(protobuf·FlatBuffers 메시지, 품질 측정 QosProbe)와 airshield 암호 스트림(HKDF·HMAC·Cipher·Framing). Live AI 서버 연결은 rsys 호출 클래스(LiveAiRpSdkBridge)를 씀 [E33]"),
 ("안경 하드웨어·DSP", "SoC와 MCU 빌드 정보가 따로 있음(이름 확인). 칩 모델·DSP 사용 여부는 앱에 없음. 퀄컴 DSP 연결 함수 이름은 앱 라이브러리에 있으나 용도 미확인. 외부: Snapdragon AR1 플랫폼으로 소개됨 [E33]"),
]
for _t, _b in SPECS:
    assert len(wrap(_b, 470)) <= 4, (_t, len(wrap(_b, 470)), _b)

# ---------------------------------------------------------------- layout
y = ROW_Y0
ROWBOX = {}
for ri, row in enumerate(ROWS, start=1):
    hmax = 0
    for sid in row:
        n = N[sid]; n["row"] = ri
        n["h"] = 8 + 18 + 4 + len(lines_of(n)) * 15 + 18 + 10
        hmax = max(hmax, n["h"])
    for sid in row:
        N[sid]["y"] = y
    ROWBOX[ri] = (y, y + hmax)
    y += hmax + GAP
ROWS_END = y - GAP
BARS_Y = {}
for bid, label, r0, r1, kind, desc in BARS:
    BARS_Y[bid] = (ROWBOX[r0][0], ROWBOX[r1][1])
NOTE_Y = ROWS_END + 40
NOTES = [
    "※ 정적 분석 결과이며 안경을 연결한 실제 호출은 관찰하지 않았습니다. 안경 쪽 동작과 서버 내부는 앱 코드에 없어 추정으로 표시했고, 각 단계의 근거는 [E#]로 evidence.md에 있습니다.",
    "※ 오른쪽 '시계·버퍼' 막대는 해당 장치가 켜져 있는 구간이 흐름의 어디쯤인지 보여 주는 것이며 실제 길이가 아닙니다. 값의 출처는 아래에 구분해 적었습니다.",
]
BAR_NOTES = [b[5] for b in BARS]
H = NOTE_Y + 2 * 22 + len(BAR_NOTES) * 18 + 40 + 150

def anchor_b(n): return (n["x"] + n["w"] / 2, n["y"] + n["h"])
def anchor_t(n): return (n["x"] + n["w"] / 2, n["y"])

# edge geometry (same for svg and drawio)
GAPK = {}
EG = []
for eid, s, d, label, kind in EDGES:
    a, b = N[s], N[d]
    ra, rb = a["row"], b["row"]
    sx, sy = anchor_b(a)
    if a["lane"] == b["lane"] and rb > ra + 1:
        x0 = a["x"] + a["w"] * 0.8
        EG.append(dict(id=eid, s=s, d=d, label=label, kind=kind, ex=("b", .8), en=("t", .8), pts=[], lab=(x0, b["y"] - 14), mode="vl"))
    elif a["lane"] == b["lane"] and rb == ra + 1:
        tx, ty = anchor_t(b)
        EG.append(dict(id=eid, s=s, d=d, label=label, kind=kind, ex=("b", .5), en=("t", .5), pts=[], lab=(sx + 6, (sy + ty) / 2 + 4), mode="v"))
    elif ra == rb and abs(LANE_IDX[a["lane"]] - LANE_IDX[b["lane"]]) == 1:
        right = LANE_IDX[b["lane"]] > LANE_IDX[a["lane"]]
        my = a["y"] + 46
        p0 = (a["x"] + (a["w"] if right else 0), my); p1 = (b["x"] + (0 if right else b["w"]), my)
        EG.append(dict(id=eid, s=s, d=d, label=label, kind=kind, ex=("r" if right else "l", (my - a["y"]) / a["h"]),
                       en=("l" if right else "r", (my - b["y"]) / b["h"]), pts=[], lab=((p0[0] + p1[0]) / 2, my - 6), mode="h"))
    elif rb == ra + 1:
        k = GAPK.get(ra, 0); GAPK[ra] = k + 1
        ym = ROWBOX[ra][1] + 14 + 14 * k
        tx, ty = anchor_t(b)
        EG.append(dict(id=eid, s=s, d=d, label=label, kind=kind, ex=("b", .5), en=("t", .5), pts=[(sx, ym), (tx, ym)], lab=((sx + tx) / 2, ym - 4), mode="g"))
    elif ra == rb:
        k = GAPK.get(ra, 0); GAPK[ra] = k + 1
        ym = ROWBOX[ra][1] + 14 + 14 * k
        tx, ty = anchor_b(b)
        EG.append(dict(id=eid, s=s, d=d, label=label, kind=kind, ex=("b", .5), en=("b", .5), pts=[(sx, ym), (tx, ym)], lab=((sx + tx) / 2, ym - 4), mode="u"))
    else:
        raise SystemExit(f"unsupported edge {eid}: {s}->{d}")

# ---------------------------------------------------------------- svg
def build_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">']
    o.append('<defs>' + "".join(
        f'<marker id="a_{k}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="{v["stroke"]}"/></marker>'
        for k, v in STYLE.items()) + '</defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<text x="30" y="30" font-size="20" font-weight="bold" fill="#212121">{escape(TITLE)}</text>')
    o.append(f'<text x="30" y="52" font-size="12" fill="#555">{escape(SUB)}</text>')
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f'형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})'), (R.PREV, f'연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}')])):
        bx = 1330 + k * 330
        o.append(f'<rect x="{bx}" y="14" width="30" height="16" rx="3" fill="{R.FILL[rv]}" stroke="#f9a825"/>')
        o.append(f'<text x="{bx+38}" y="26" font-size="11.5" fill="#333">{escape(lab)}</text>')
    # path strip + glossary
    hl10 = R.FILL[10]
    o.append(f'<rect x="20" y="{STRIP_Y}" width="{W-40}" height="{STRIP_H}" rx="8" fill="#e8eaf6" stroke="#9fa8da"/>')
    o.append(f'<rect x="30" y="{STRIP_Y+6}" width="330" height="20" rx="3" fill="{hl10}"/>')
    o.append(f'<text x="34" y="{STRIP_Y+21}" font-size="13" font-weight="bold" fill="#1a237e">이 도면이 다루는 4갈래 경로 (먼저 보세요)</text>')
    pw = (W - 60 - 3 * 14) / 4
    for k, (t, b) in enumerate(PATHS):
        bx = 30 + k * (pw + 14); by = STRIP_Y + 32
        o.append(f'<rect x="{bx}" y="{by}" width="{pw}" height="64" rx="6" fill="#ffffff" stroke="#7986cb" stroke-width="1.5"/>')
        o.append(f'<text x="{bx+10}" y="{by+20}" font-size="13" font-weight="bold" fill="#1a237e">{escape(t)}</text>')
        for li, ln in enumerate(wrap(b, 470)):
            o.append(f'<text x="{bx+10}" y="{by+38+li*15}" font-size="11.5" fill="#333">{escape(ln)}</text>')
    o.append(f'<rect x="20" y="{TERM_Y}" width="{W-40}" height="{TERM_H}" rx="8" fill="#fffde7" stroke="#e6d96b"/>')
    o.append(f'<rect x="30" y="{TERM_Y+6}" width="440" height="20" rx="3" fill="{hl10}"/>')
    o.append(f'<text x="34" y="{TERM_Y+21}" font-size="13" font-weight="bold" fill="#5d4037">용어 카드 — 이 도면에 나오는 말 (아래 박스에서는 이름만 씀)</text>')
    cwid = (W - 60 - 3 * 10) / 4
    for k, (t, b) in enumerate(TERMS):
        cx = 30 + (k % 4) * (cwid + 10); cy = TERM_Y + 34 + (k // 4) * 50
        o.append(f'<rect x="{cx}" y="{cy}" width="{cwid}" height="46" rx="5" fill="#ffffff" stroke="#e0d8a0"/>')
        o.append(f'<text x="{cx+8}" y="{cy+15}" font-size="12.5" font-weight="bold" fill="#3e2723">{escape(t)}</text>')
        for li, ln in enumerate(wrap(b, 470)):
            o.append(f'<text x="{cx+8}" y="{cy+29+li*13}" font-size="11" fill="#333">{escape(ln)}</text>')
    o.append(f'<rect x="20" y="{SPEC_Y}" width="{W-40}" height="{SPEC_H}" rx="8" fill="#e3f2fd" stroke="#90caf9"/>')
    o.append(f'<rect x="30" y="{SPEC_Y+6}" width="{min(W-60, sum(cw(c) * 1.08 for c in SPEC_TITLE) + 8):.0f}" height="20" rx="3" fill="{R.FILL[11]}"/>')
    o.append(f'<text x="34" y="{SPEC_Y+21}" font-size="13" font-weight="bold" fill="#0d47a1">{escape(SPEC_TITLE)}</text>')
    for k, (t, b) in enumerate(SPECS):
        cx = 30 + (k % 4) * (cwid + 10); cy = SPEC_Y + 34 + (k // 4) * SPEC_PITCH
        o.append(f'<rect x="{cx}" y="{cy}" width="{cwid}" height="{SPEC_CH}" rx="5" fill="#ffffff" stroke="#90a4ae"/>')
        o.append(f'<rect x="{cx+5}" y="{cy+3}" width="{sum(cw(c) * 1.05 for c in t) + 8:.0f}" height="16" rx="3" fill="{R.FILL[11]}"/>')
        o.append(f'<text x="{cx+8}" y="{cy+15}" font-size="12.5" font-weight="bold" fill="#0d3c61">{escape(t)}</text>')
        for li, ln in enumerate(wrap(b, 470)):
            o.append(f'<text x="{cx+8}" y="{cy+31+li*13}" font-size="11" fill="#333">{escape(ln)}</text>')
    # phase bands
    for i, (name, r0, r1) in enumerate(PHASES):
        y0 = ROWBOX[r0][0] - GAP / 2; y1 = ROWBOX[r1][1] + GAP / 2
        o.append(f'<rect x="20" y="{y0}" width="{W-40}" height="{y1-y0}" fill="{"#f3f6f8" if i % 2 == 0 else "#fbfcfd"}" stroke="#e0e6ea"/>')
        o.append(f'<text x="30" y="{y0+22}" font-size="13" font-weight="bold" fill="#37474f">{escape(name)}</text>')
    # lane headers + guides
    for i, (k, name, col) in enumerate(LANES):
        x = LANE_X0 + i * LANE_PITCH
        o.append(f'<line x1="{x+LANE_W/2}" y1="{HEAD_Y+HEAD_H}" x2="{x+LANE_W/2}" y2="{ROWS_END+GAP/2}" stroke="#cfd8dc" stroke-dasharray="3 5"/>')
        o.append(f'<rect x="{x}" y="{HEAD_Y}" width="{LANE_W}" height="{HEAD_H}" rx="8" fill="{col}"/>')
        o.append(f'<text x="{x+LANE_W/2}" y="{HEAD_Y+25}" font-size="14" font-weight="bold" fill="#fff" text-anchor="middle">{escape(name)}</text>')
    o.append(f'<rect x="{BAR_X0}" y="{HEAD_Y}" width="288" height="{HEAD_H}" rx="8" fill="#546e7a"/>')
    o.append(f'<text x="{BAR_X0+144}" y="{HEAD_Y+25}" font-size="14" font-weight="bold" fill="#fff" text-anchor="middle">시계·버퍼(켜진 구간)</text>')
    # bars
    for bi, (bid, label, r0, r1, kind, desc) in enumerate(BARS):
        st = STYLE[kind]; y0, y1 = BARS_Y[bid]; x = BAR_X0 + bi * BAR_PITCH
        o.append(f'<rect x="{x}" y="{y0}" width="{BAR_W}" height="{y1-y0}" rx="6" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"/>')
        o.append(f'<text transform="translate({x+BAR_W/2+4},{(y0+y1)/2}) rotate(-90)" font-size="11" font-weight="bold" fill="#1b5e20" text-anchor="middle">{escape(label)}</text>')
    # edges
    for g in EG:
        st = STYLE[g["kind"]]; a, b = N[g["s"]], N[g["d"]]
        def pt(n, side, f):
            return {"l": (n["x"], n["y"] + n["h"] * f), "r": (n["x"] + n["w"], n["y"] + n["h"] * f),
                    "t": (n["x"] + n["w"] * f, n["y"]), "b": (n["x"] + n["w"] * f, n["y"] + n["h"])}[side]
        p0 = pt(a, *g["ex"]); p1 = pt(b, *g["en"])
        pts = [p0] + g["pts"] + [p1]
        dash = ' stroke-dasharray="6 4"' if st["dash"] else ""
        o.append(f'<polyline points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}" fill="none" stroke="{st["stroke"]}" stroke-width="2"{dash} marker-end="url(#a_{g["kind"]})"/>')
        if g["label"]:
            lw = sum(cw(c) for c in g["label"]) * 0.88 + 8
            lx, ly = g["lab"]
            o.append(f'<rect x="{lx-lw/2:.1f}" y="{ly-11:.1f}" width="{lw:.1f}" height="15" fill="#ffffff" fill-opacity="0.92"/>')
            o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="10.5" fill="{st["stroke"]}" text-anchor="middle">{escape(g["label"])}</text>')
    # nodes
    for n in N.values():
        st = STYLE[n["kind"]]
        dash = ' stroke-dasharray="7 4"' if st["dash"] else ""
        o.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="8" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        tw = sum(cw(c) * 1.08 for c in n["title"]) + 8
        nr = R.norm(n.get("rev", NEWREV))
        if nr:
            o.append(f'<rect x="{n["x"]+9}" y="{n["y"]+7}" width="{min(tw, n["w"]-18):.0f}" height="20" rx="3" fill="{R.FILL[nr]}"/>')
            if n.get("hlbody"):
                for k in range(len(lines_of(n))):
                    o.append(f'<rect x="{n["x"]+9}" y="{n["y"]+44+k*15-12}" width="{n["w"]-18}" height="15" fill="{R.FILL[nr]}"/>')
        o.append(f'<text x="{n["x"]+12}" y="{n["y"]+22}" font-size="12.5" font-weight="bold" fill="#212121">{escape(n["title"])}</text>')
        yy = n["y"] + 44
        for ln in lines_of(n):
            if ln.startswith("▶"):
                o.append(f'<text x="{n["x"]+12}" y="{yy}" font-size="11.5" font-weight="bold" fill="#00695c">{escape(ln)}</text>')
            else:
                o.append(f'<text x="{n["x"]+12}" y="{yy}" font-size="11.5" fill="#333">{escape(ln)}</text>')
            yy += 15
        o.append(f'<text x="{n["x"]+n["w"]-10}" y="{n["y"]+n["h"]-8}" font-size="11" font-weight="bold" text-anchor="end" fill="{EV_TAG_COLOR}">근거: {escape(" ".join("["+t+"]" for t in n["tags"].split()))}</text>')
    # notes + legend
    ly = NOTE_Y
    o.append(f'<rect x="{LEG_X}" y="{ly}" width="250" height="{30+len(LEGEND)*24+8}" rx="8" fill="#ffffff" stroke="#9e9e9e"/>')
    o.append(f'<text x="{LEG_X+12}" y="{ly+20}" font-size="13" font-weight="bold">범례</text>')
    for i, (k, t) in enumerate(LEGEND):
        st = STYLE[k]; yy = ly + 30 + i * 24
        dash = ' stroke-dasharray="5 3"' if st["dash"] else ""
        o.append(f'<rect x="{LEG_X+12}" y="{yy}" width="34" height="16" rx="4" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        o.append(f'<text x="{LEG_X+56}" y="{yy+12}" font-size="11.5" fill="#333">{escape(t)}</text>')
    ty = ly + 14
    for t in NOTES:
        for ln in wrap(t, 1640):
            o.append(f'<text x="310" y="{ty}" font-size="11.5" fill="#b71c1c">{escape(ln)}</text>'); ty += 16
        ty += 6
    o.append(f'<text x="310" y="{ty+6}" font-size="12" font-weight="bold" fill="#37474f">시계·버퍼 막대 설명</text>'); ty += 24
    for t in BAR_NOTES:
        for ln in wrap(t, 1640):
            o.append(f'<text x="310" y="{ty}" font-size="11.5" fill="#37474f">{escape(ln)}</text>'); ty += 16
    o.append('</svg>')
    return "\n".join(o)

# ---------------------------------------------------------------- drawio
def hx(s):
    return escape(s, {'"': "&quot;"})

def label_html(n):
    nr = R.norm(n.get("rev", NEWREV))
    css = R.CSS[nr] if nr else ""
    tt = f'<span style="{css}"><b>{escape(n["title"])}</b></span>' if css else f'<b>{escape(n["title"])}</b>'
    parts = [tt] + [(f'<b><font color="#00695c">{escape(l)}</font></b>' if l.startswith("▶") else (f'<span style="{css}">{escape(l)}</span>' if (css and n.get("hlbody")) else escape(l))) for l in lines_of(n)]
    tag = '<div style="text-align:right"><b><font color="%s">근거: %s</font></b></div>' % (EV_TAG_COLOR, escape(" ".join("[" + t + "]" for t in n["tags"].split())))
    return "<br>".join(parts) + tag

def build_drawio():
    cells = []
    cells.append(f'<mxCell id="title" value="{hx("<b>"+escape(TITLE)+"</b>")}" style="text;html=1;align=left;verticalAlign=middle;fontSize=20;" vertex="1" parent="1"><mxGeometry x="30" y="8" width="1500" height="30" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="subtitle" value="{hx(SUB)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#555555;" vertex="1" parent="1"><mxGeometry x="30" y="40" width="1900" height="22" as="geometry"/></mxCell>')
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f"형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})"), (R.PREV, f"연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}")])):
        bx = 1330 + k * 330
        cells.append(f'<mxCell id="hlsw{k}" value="" style="rounded=1;arcSize=15;html=1;fillColor={R.FILL[rv]};strokeColor=#f9a825;" vertex="1" parent="1"><mxGeometry x="{bx}" y="14" width="30" height="16" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="hllb{k}" value="{hx(lab)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{bx+38}" y="11" width="290" height="22" as="geometry"/></mxCell>')
    hl10 = R.FILL[10]
    cells.append(f'<mxCell id="strip" value="{hx("<span style=&quot;background-color:"+hl10+";&quot;><b>이 도면이 다루는 4갈래 경로 (먼저 보세요)</b></span>")}" style="rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#e8eaf6;strokeColor=#9fa8da;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=13;fontColor=#1a237e;" vertex="1" parent="1"><mxGeometry x="20" y="{STRIP_Y}" width="{W-40}" height="{STRIP_H}" as="geometry"/></mxCell>')
    pw = (W - 60 - 3 * 14) / 4
    for k, (t, b) in enumerate(PATHS):
        bx = 30 + k * (pw + 14); by = STRIP_Y + 32
        cells.append(f'<mxCell id="path{k}" value="{hx("<b>"+escape(t)+"</b><br>"+escape(b))}" style="rounded=1;arcSize=6;html=1;whiteSpace=wrap;fillColor=#ffffff;strokeColor=#7986cb;strokeWidth=1.5;align=left;verticalAlign=top;spacingLeft=8;spacingTop=4;fontSize=11.5;fontColor=#1a237e;" vertex="1" parent="1"><mxGeometry x="{bx}" y="{by}" width="{pw}" height="64" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="terms" value="{hx("<span style=&quot;background-color:"+hl10+";&quot;><b>용어 카드 — 이 도면에 나오는 말 (아래 박스에서는 이름만 씀)</b></span>")}" style="rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#fffde7;strokeColor=#e6d96b;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=13;fontColor=#5d4037;" vertex="1" parent="1"><mxGeometry x="20" y="{TERM_Y}" width="{W-40}" height="{TERM_H}" as="geometry"/></mxCell>')
    cwid = (W - 60 - 3 * 10) / 4
    for k, (t, b) in enumerate(TERMS):
        cx = 30 + (k % 4) * (cwid + 10); cy = TERM_Y + 34 + (k // 4) * 50
        cells.append(f'<mxCell id="term{k}" value="{hx("<b>"+escape(t)+"</b><br>"+escape(b))}" style="rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor=#ffffff;strokeColor=#e0d8a0;align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;fontSize=11;" vertex="1" parent="1"><mxGeometry x="{cx}" y="{cy}" width="{cwid}" height="46" as="geometry"/></mxCell>')
    hl11 = R.FILL[11]
    cells.append(f'<mxCell id="specs" value="{hx("<span style=&quot;background-color:"+hl11+";&quot;><b>"+escape(SPEC_TITLE)+"</b></span>")}" style="rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#e3f2fd;strokeColor=#90caf9;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=13;fontColor=#0d47a1;" vertex="1" parent="1"><mxGeometry x="20" y="{SPEC_Y}" width="{W-40}" height="{SPEC_H}" as="geometry"/></mxCell>')
    for k, (t, b) in enumerate(SPECS):
        cx = 30 + (k % 4) * (cwid + 10); cy = SPEC_Y + 34 + (k // 4) * SPEC_PITCH
        cells.append(f'<mxCell id="spec{k}" value="{hx("<span style=&quot;background-color:"+hl11+";&quot;><b>"+escape(t)+"</b></span><br>"+escape(b))}" style="rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor=#ffffff;strokeColor=#90a4ae;align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;fontSize=11;" vertex="1" parent="1"><mxGeometry x="{cx}" y="{cy}" width="{cwid}" height="{SPEC_CH}" as="geometry"/></mxCell>')
    for i, (name, r0, r1) in enumerate(PHASES):
        y0 = ROWBOX[r0][0] - GAP / 2; y1 = ROWBOX[r1][1] + GAP / 2
        cells.append(f'<mxCell id="ph{i}" value="{hx("<b>"+escape(name)+"</b>")}" style="rounded=0;html=1;whiteSpace=wrap;fillColor={"#f3f6f8" if i % 2 == 0 else "#fbfcfd"};strokeColor=#e0e6ea;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=13;fontColor=#37474f;" vertex="1" parent="1"><mxGeometry x="20" y="{y0}" width="{W-40}" height="{y1-y0}" as="geometry"/></mxCell>')
    for i, (k, name, col) in enumerate(LANES):
        x = LANE_X0 + i * LANE_PITCH
        cells.append(f'<mxCell id="lane{k}" value="{hx("<b>"+escape(name)+"</b>")}" style="rounded=1;arcSize=20;html=1;fillColor={col};strokeColor=none;fontColor=#ffffff;fontSize=14;" vertex="1" parent="1"><mxGeometry x="{x}" y="{HEAD_Y}" width="{LANE_W}" height="{HEAD_H}" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="laneBars" value="{hx("<b>시계·버퍼(켜진 구간)</b>")}" style="rounded=1;arcSize=20;html=1;fillColor=#546e7a;strokeColor=none;fontColor=#ffffff;fontSize=14;" vertex="1" parent="1"><mxGeometry x="{BAR_X0}" y="{HEAD_Y}" width="288" height="{HEAD_H}" as="geometry"/></mxCell>')
    for bi, (bid, label, r0, r1, kind, desc) in enumerate(BARS):
        st = STYLE[kind]; y0, y1 = BARS_Y[bid]; x = BAR_X0 + bi * BAR_PITCH
        cells.append(f'<mxCell id="{bid}" value="{hx("<b>"+escape(label)+"</b>")}" style="rounded=1;arcSize=20;html=1;whiteSpace=wrap;horizontal=0;fillColor={st["fill"]};strokeColor={st["stroke"]};strokeWidth=2;fontSize=11;fontColor=#1b5e20;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y0}" width="{BAR_W}" height="{y1-y0}" as="geometry"/></mxCell>')
    for n in N.values():
        st = STYLE[n["kind"]]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        style = f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={st['fill']};strokeColor={st['stroke']};strokeWidth=2;{dash}align=left;verticalAlign=top;spacingLeft=8;spacingRight=8;spacingTop=4;fontSize=11;"
        cells.append(f'<mxCell id="{n["id"]}" value="{hx(label_html(n))}" style="{style}" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
    def fr(side, f):
        return {"l": (0, f), "r": (1, f), "t": (f, 0), "b": (f, 1)}[side]
    for g in EG:
        st = STYLE[g["kind"]]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        exx, exy = fr(*g["ex"]); enx, eny = fr(*g["en"])
        style = (f"endArrow=block;endFill=1;html=1;edgeStyle=none;rounded=0;strokeWidth=2;strokeColor={st['stroke']};{dash}"
                 f"exitX={exx};exitY={exy};exitDx=0;exitDy=0;entryX={enx};entryY={eny};entryDx=0;entryDy=0;"
                 f"fontSize=10;fontColor={st['stroke']};labelBackgroundColor=#ffffff;")
        pts = "".join(f'<mxPoint x="{p[0]:.1f}" y="{p[1]:.1f}"/>' for p in g["pts"])
        arr = f'<Array as="points">{pts}</Array>' if pts else ""
        cells.append(f'<mxCell id="{g["id"]}" value="{hx(g["label"])}" style="{style}" edge="1" parent="1" source="{g["s"]}" target="{g["d"]}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
    ly = NOTE_Y
    cells.append(f'<mxCell id="legend" value="&lt;b&gt;범례&lt;/b&gt;" style="rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#9e9e9e;verticalAlign=top;align=left;spacingLeft=12;fontSize=13;" vertex="1" parent="1"><mxGeometry x="{LEG_X}" y="{ly}" width="250" height="{30+len(LEGEND)*24+8}" as="geometry"/></mxCell>')
    for i, (k, t) in enumerate(LEGEND):
        st = STYLE[k]; yy = ly + 30 + i * 24
        dash = "dashed=1;dashPattern=5 3;" if st["dash"] else ""
        cells.append(f'<mxCell id="lg{i}" value="" style="rounded=1;arcSize=20;html=1;fillColor={st["fill"]};strokeColor={st["stroke"]};strokeWidth=2;{dash}" vertex="1" parent="1"><mxGeometry x="{LEG_X+12}" y="{yy}" width="34" height="16" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="lgt{i}" value="{hx(t)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{LEG_X+56}" y="{yy-3}" width="190" height="22" as="geometry"/></mxCell>')
    body = "<br>".join(escape(t) for t in NOTES) + "<br><br><b>시계·버퍼 막대 설명</b><br>" + "<br>".join(escape(t) for t in BAR_NOTES)
    cells.append(f'<mxCell id="caveat" value="{hx(body)}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11.5;fontColor=#37474f;" vertex="1" parent="1"><mxGeometry x="310" y="{ly}" width="1680" height="{len(BAR_NOTES)*34+110}" as="geometry"/></mxCell>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="timeline" name="시간 순서도"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

open(os.path.join(OUT, "meta-ai-timeline.svg"), "w", encoding="utf-8").write(build_svg())
open(os.path.join(OUT, "meta-ai-timeline.drawio"), "w", encoding="utf-8").write(build_drawio())
print("ok", W, H)
