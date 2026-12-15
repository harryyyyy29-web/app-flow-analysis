#!/usr/bin/env python3
"""Session lifetime / timeout / interrupt conditions diagram.
Usage: make_session.py <outdir>   -> meta-ai-session-lifetime.svg / .drawio"""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
from rev import H as HL

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 2020, 1200
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"
EV_TAG_COLOR = "#455a64"
STYLE = {
    "obs":  dict(fill="#e8f5e9", stroke="#2e7d32", dash=False),
    "inf":  dict(fill="#fff3e0", stroke="#ef6c00", dash=True),
    "unk":  dict(fill="#eeeeee", stroke="#757575", dash=True),
    "user": dict(fill="#e3f2fd", stroke="#1565c0", dash=False),
    "note": dict(fill="#fffde7", stroke="#f9a825", dash=False),
}
TITLE = "Meta AI 앱: 세션 유지·종료·타임아웃 조건"
SUB = ("com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · 이 도면은 R4에서 신규(R5에서 ⑬ 추가·②③ 수정) · 시간 값은 대부분 서버에서 내려오는 값이라 앱에서 확인 불가")

GROUPS = []
N = {}
def node(i, x, y, w, h, kind, title, body, tags="", new=0):
    N[i] = dict(id=i, x=x, y=y, w=w, h=h, kind=kind, title=title, body=body, tags=tags, new=R.norm(new))

C1, C2, C3, CW = 40, 710, 1380, 600
# ---- column 1: clocks the phone runs itself
node("S1", C1, 0, CW, 0, "obs", "① 침묵 타이머 (AipcSilenceDetectionActionPlan)",
     ["사용자가 말을 안 하면 폰이 거는 타이머. 함수 안에 6000(ms로 보면 6초) 상수가 타이머 인자로 저장됨. 이 값을 설정이 덮어쓰는 코드는 앞부분에서 분석에서 못 찾음.",
      "타이머가 끝나면(onSilenceTimeout) IN:SILENCE 턴을 주입하고, 그 턴은 말·동작 없이 \"silent termination\"으로 끝남.",
      "도중에 ASR 결과, 새 청취 시작, SpeechDetected, 손글씨가 오면 타이머를 취소함."], "E30", new=4)
node("S2", C1, 0, CW, 0, "obs", "② ASR 응답 타임아웃",
     ["ASR 디코드 중 \"asr timeout {}, cancelling\", \"asr finalize timeout {}, cancelling\"으로 취소. 서버 ASR은 \"sgserver ASR timed out after {}\".",
      HL("제한 시간은 코드 상수가 아님: Asr.cpp의 타임아웃 경로에 ms 리터럴이 없어 호출자가 넘기는 값으로 읽힘. 어느 설정 키에서 오는지는 분석에서 못 찾음.", 5)], "E30", new=4)
node("S3", C1, 0, CW, 0, "obs", "③ 끼어들기 대기와 연속 오탐",
     ["VAD 확인 대기(waitForVadBargeInDetection)는 시간이 지나면 '아님'으로 처리. 대기 시간 값은 분석에서 못 찾음. VAD 확률 임계값은 서버에서 내려오는 값이라 앱에서 확인 불가.",
      "끊은 뒤 무음이 이어져 오탐이 연속되면 \"Cancelling session due to consecutive silence false barge-ins\"로 세션 종료.",
      HL("횟수는 SubInteractionManager가 세고(\"consecutive count: {}\"), 세션을 멈추는 함수는 개수를 비교하지 않고 받은 이벤트의 플래그만 보는 것으로 읽힘(추정). 종료 사유는 CONSECUTIVE_FALSE_BARGE_IN으로 따로 있음(⑬). 기준 횟수를 비교하는 코드는 분석에서 못 찾음.", 5)], "E28 E30", new=4)
# ---- column 2: what the glasses hold
node("F2", C2, 0, CW, 0, "obs", "④ 재생 유지 (playback hold)",
     ["TTS가 재생되는 동안 세션을 유지하는 장치. 시작·종료·교체를 번호로 기록하고 상한(cap)에 닿으면 종료(PlaybackHoldCapReached). TTS가 완료 신호 없이 멈추면 \"TtsController idle without a completion\"으로 해제.",
      "사용 여부·상한·임대 시간은 MC wearables_ai_connectivity.playback_hold_enabled / max_seconds / lease_seconds. 서버에서 내려오는 값이라 앱에서 확인 불가."], "E30", new=4)
node("F3", C2, 0, CW, 0, "obs", "⑤ keep-alive 임대 (KeepWearableAirSessionAlive)",
     ["폰이 안경에 \"이 사유로 이 시간 동안 세션 유지\"를 발행(publishKeepAlive: reason, timeout, replacesDeadline). 임대(WearableKeepAliveLease)는 최대 시간이 지나면 \"timed out\", 갱신(\"is renewing\") 또는 해제(\"released\")됨. 중계 쪽(WearableKeepAliveFloor)은 더 긴 값으로 끌어올림.",
      "폰 온디바이스 추론이 오래 걸리면 \"sending pre-TTS keepalive\"로 턴을 붙잡음. 수단이 없으면 \"the frame may close the turn before the answer\" 경고. 첫 전송 지연은 MC frame_keep_alive_first_delay — 서버에서 내려오는 값이라 앱에서 확인 불가."], "E30", new=4)
node("F1", C2, 0, CW, 0, "obs", "⑥ 후속 질문 창 (maybeSendFollowUpWindow)",
     ["응답이 끝난 뒤 폰이 후속 질문 창을 요청하면 그 시간 동안 안경이 세션을 쥐고 폰은 자체 keep-alive를 보내지 않음(\"the glasses hold the session for {}; no keep-alive of its own until new activity\").",
      "창을 바로 못 여는 조건: Live AI 세션, 재생 중, 재생 유지 활성, 안경이 응답 중, 로컬 작업이 마이크 점유, keep-alive 임대 갱신 중. 이때는 \"waits for the glasses to stop responding\" 후 다시 시작(restartFollowUpWindow), 새 활동이 오면 취소(dropFollowUpWindow).",
      "창 길이는 configuredFollowUpWindow, MC wearables_proactive_events.ima_follow_up_window_ms / ica_follow_up_window_ms. 서버에서 내려오는 값이라 앱에서 확인 불가. 이 키가 일반 후속 질문용인지 선제 알림용인지는 이름만으로 구분 못 함."], "E30", new=4)
node("F4", C2, 0, CW, 0, "unk", "⑦ 안경 쪽 최종 종료 시계",
     ["후속 질문 창이 끝나면 안경이 세션을 닫는 것으로 보이지만(추정) 그 시계와 값은 안경 펌웨어에 있어 이 앱에서 확인 불가. 앱에는 \"the glasses hold the session for {}\" 문구만 있음."], "E30", new=4)
# ---- column 3: other interrupts
node("X1", C3, 0, CW, 0, "obs", "⑧ 말로 중단",
     ["IN:STOP, IN:CANCEL, IN:STOP_SESSION, IN:STOP_LIVE_AI 등 정지·취소 의도가 있고, 미디어 재생 중 IN:STOP은 따로 처리(\"IN:STOP received while media is playing\").",
      "끼어들기 게이트는 단독 정지어를 웨이크워드 없이 통과시키고(\"final result is a bare stop keyword\"), MKW_BARGE_IN 출처 정지 의도는 Cancel로 처리."], "E28 E30", new=4)
node("X2", C3, 0, CW, 0, "obs", "⑨ 다른 턴·기기가 가져감",
     ["안경이 턴을 멈추면 중재기가 그 턴을 폐기(\"the frame stopped it\"). 다른 턴이 응답 오디오 소유권을 가지면 이쪽은 양보(\"Another active turn kept ownership…yielding its response audio\").",
      "확정 결과가 나오면 투기적 PLLM·폰 ASR 턴을 폐기(superseded). 파트너 결과 TTS는 재생 중인 TTS를 선점(\"Preempting in-flight TTS stream…\")."], "E30", new=4)
node("X3", C3, 0, CW, 0, "obs", "⑩ 통화·세션 우선순위",
     ["Live AI(RTC) 세션 시작은 통화가 슬롯을 쥐고 있거나 다른 세션이 우선이면 거부(\"Phone call holds the call slot.\", \"LST/Mnemo session has priority.\" 등; 방향은 일부만 확인).",
      "수신 통화 안내는 터치패드 탭이나 'cancel' 발화로 수락·거절·해제."], "E24 E30", new=4)
node("X4", C3, 0, CW, 0, "obs", "⑪ 연결 끊김·배터리",
     ["Live AI 연결 정체 감시(\"arming stuck watchdog … timeout\"), 블루투스 재연결 제한(liveAiBluetoothReconnectionTimeoutMs), RP 연결 ack 타임아웃. 값은 MC live_ai.connection_stuck_backoff_ms / connected_grace_ms 등 서버에서 내려오는 값이라 앱에서 확인 불가.",
      "배터리가 너무 낮으면 Live AI를 중지한다는 안내 문구가 있음. 재연결 때 열려 있던 턴은 이어가지 않음(\"the turn will not be resumed\")."], "E30", new=4)
node("X6", 20, 0, 1980, 0, "unk", "⑫ 종료 사유 열거형 (앱 Java 쪽, 이름만 확인)",
     ["시간 초과: SESSION_TIMEOUT, MSS_INACTIVITY_TIMEOUT, MSS_START_TIMEOUT, SUB_INTERACTION_TIMEOUT, MAX_CONSECUTIVE_SUB_INTERACTION_TIMEOUT, PAUSED_TIMEOUT, AI_HOME_TIMEOUT, MWA_TIMEOUT, CAPTURE_TIMEOUT, AUDIO_START_TIMEOUT, TIMEOUT_WITH_USER_RECOVERY, LIVE_AI_APP_INITIATION_TIMEOUT, LIVE_AI_SERVER_INITIATION_TIMEOUT, LIVE_AI_SERVER_PAYLOAD_STALL, LIVE_AI_SERVER_HEALTH_UPDATE_TIMEOUT, SERVER_INITIATION_TIMEOUT",
      "침묵·끼어들기: SILENCE_TRIGGERED, CONSECUTIVE_SILENT_INTERACTIONS, FALSE_BARGE_IN, CONSECUTIVE_FALSE_BARGE_IN, WW_BARGE_IN, MKW_BARGE_IN, USER_INTERRUPT_BARGE_IN, CROSS_TALK_TRIGGERED, CONSECUTIVE_CROSS_TALK, PREVIOUS_TTS_RESUMED, WW_REJECT, WW_FAILURE, WW_DISABLED, NO_ACTIVE_SPEAKER",
      "사용자 조작: USER_CANCEL, USER_PAUSE, USER_NEGATE, USER_CONFIRM, USER_DISAMBIGUATE, MSS_USER_INITIATED, MSS_USER_PAUSE, MSS_HARDWARE_TOGGLE, HINGE_CLOSE, DOFF",
      "시스템·하드웨어·연결: LOW_BATTERY, THERMAL_THRESHOLD, MSS_PEAK_POWER_INTERRUPT, MSS_SYSTEM_SHUTDOWN(_BATTERY), SYSTEM_SHUTDOWN, MCU_CRASH, DEVICE_ABNORMAL, CAMERA_FAILURE, CAPTURE_LED_BLOCKED, BLUETOOTH_FAILURES, NON_REGRETTABLE_BLUETOOTH, REGRETTABLE_NETWORK, NON_REGRETTABLE_NETWORK, COMPANION_APP_UNREACHABLE, INACTIVE_DEVICE, MIC_STILL_ACTIVE, MIC_NOT_AVAILABLE, MIC_ALREADY_OCCUPIED",
      "우선순위·충돌: HIGHER_PRIORITY_APP_LAUNCH_PREEMPT, HIGHER_PRIORITY_AUDIO_INTERRUPT, PHONE_CALL, IN_CALL_CONCURRENCY_DISALLOWED_INTENT, EXISTING_INTERACTION_ACTIVE, MSS_SYSTEM_PREEMPT, NEW_INTERACTION, SESSION_MODE_SWITCH, CFC_REJECTED",
      "이름만 확인함. 클래스 이름이 난독화되어 있어 정확히 무엇의 종료 사유인지, 어느 쪽(폰·안경·서버)이 어떤 사유를 내는지, PREVIOUS_TTS_RESUMED가 실제로 폰에서 발생하는지는 분석에서 못 찾음. 다만 이 사유가 있다는 것은 오탐 뒤 이전 TTS를 재개하는 경로가 있을 수 있다는 뜻이라, '재개 코드를 못 찾았다'는 이전 판단은 확정이 아님."], "E30", new=5)
node("SRC", 40, 0, 1940, 0, "unk", "값이 어디서 오는지 구분",
     ["코드에 상수로 있음: 침묵 타이머 6000(ms로 보면 6초) 하나.",
      "서버에서 내려오는 값이라 앱에서 확인 불가(MobileConfig 키 이름만 앱에 있음): 후속 질문 창 길이, 재생 유지 사용 여부·상한·임대 시간, keep-alive 첫 전송 지연, Live AI 연결 정체 감시 값, 끼어들기 VAD 확률 임계값.",
      HL("이번 분석에서 못 찾음(코드에 있을 수 있음): ASR 타임아웃 값이 오는 설정 키(코드 상수는 아님), 끼어들기 확인 대기 시간, 연속 오탐 기준 횟수, 끼어들기 직후 침묵 타이머가 다시 걸리는 시점, 침묵 타이머를 설정이 덮어쓰는지 여부, PREVIOUS_TTS_RESUMED를 내는 코드.", 5),
      "안경 안에 있어 앱에서 확인 불가: 안경이 세션을 닫는 최종 시계."], "E30", new=4)

BIDIR = set()
def mid(ids):
    n = N[ids]; return n["y"] + n["h"] / 2
E = []
def edge(eid, s, d, ex, en, wps=(), label="", kind="obs", lp=None):
    E.append((eid, s, d, ex, en, list(wps), label, kind, lp))

LEGEND = [("obs", "코드·문자열에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 (검증 전)"),
          ("unk", "서버값·못 찾음·안경 쪽"), ("user", "입력")]
LEG_X, LEG_Y = 30, 1000
NOTES = [
    "※ 정적 분석 결과이며 안경을 연결한 실제 호출은 관찰하지 않았습니다. '서버에서 내려오는 값이라 앱에서 확인 불가'는 MobileConfig 키 이름만 앱에 있고 값은 서버가 내려준다는 뜻이고, '분석에서 못 찾음'은 코드에 있을 수 있으나 이번 정적 분석에서 찾지 못했다는 뜻입니다.",
    "※ 6000 상수가 끼어들기 직후의 무음 판정에 그대로 쓰이는지, 안경이 후속 질문 창 뒤에 세션을 닫는지는 추정입니다. 안경 펌웨어의 시계는 이 앱에 없습니다.",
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

# ---------- layout (autosize heights, stack columns, groups, edges) ----------
def autosize_stack(ids, x, y0, gap=22):
    y = y0
    for i in ids:
        n = N[i]; n["x"] = x; n["y"] = y; n["h"] = 10 ** 6
        lines = layout(n)
        n["h"] = 8 + 18 + 4 + len(lines) * 15 + (18 if n["tags"] else 0) + 10
        y += n["h"] + gap
    return y - gap

b1 = autosize_stack(["S1", "S2", "S3"], C1, 130)
b2 = autosize_stack(["F2", "F3", "F1", "F4"], C2, 130)
b3 = autosize_stack(["X1", "X2", "X3", "X4"], C3, 130)
col_bottom = max(b1, b2, b3)
GROUPS[:] = [
    ("g1", "폰이 직접 거는 시계 (폰 안)", 20, 80, 660, col_bottom + 20 - 80),
    ("g2", "안경이 세션을 쥐는 구간 (폰은 keep-alive·후속 질문 창만 요청)", 690, 80, 660, col_bottom + 20 - 80),
    ("g3", "그 밖의 중단·종료 조건", 1360, 80, 640, col_bottom + 20 - 80),
]
N["X6"]["y"] = col_bottom + 50; N["X6"]["h"] = 10 ** 6
_l6 = layout(N["X6"]); N["X6"]["h"] = 8 + 18 + 4 + len(_l6) * 15 + 18 + 10
N["SRC"]["x"] = 20; N["SRC"]["w"] = 1980
N["SRC"]["y"] = N["X6"]["y"] + N["X6"]["h"] + 22
N["SRC"]["h"] = 10 ** 6
_l = layout(N["SRC"]); N["SRC"]["h"] = 8 + 18 + 4 + len(_l) * 15 + 18 + 10
LEG_Y = N["SRC"]["y"] + N["SRC"]["h"] + 30
H = LEG_Y + 160

edge("f2_f1", "F2", "F1", ("l", .5), ("l", .3), [(700, mid("F2")), (700, N["F1"]["y"] + N["F1"]["h"] * .3)], "재생이 끝나면 창 시작", "obs", (700, mid("F2") - 8))
edge("f3_f1", "F3", "F1", ("b", .5), ("t", .5), [], "임대가 갱신 중이면 창은 대기", "obs", (1010, N["F1"]["y"] - 8))
edge("f1_f4", "F1", "F4", ("b", .5), ("t", .5), [], "창이 끝나면", "inf", (1010, N["F4"]["y"] - 8))

def build_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">']
    o.append('<defs>' + "".join(
        f'<marker id="a_{k}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" fill="{v["stroke"]}"/></marker>'
        for k, v in STYLE.items()) + '</defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<text x="30" y="30" font-size="20" font-weight="bold" fill="#212121">{escape(TITLE)}</text>')
    o.append(f'<text x="30" y="52" font-size="12" fill="#555">{escape(SUB)}</text>')
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f'형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})'), (R.PREV, f'연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}')])):
        bx = 1010 + k * 330
        o.append(f'<rect x="{bx}" y="14" width="30" height="16" rx="3" fill="{R.FILL[rv]}" stroke="#f9a825"/>')
        o.append(f'<text x="{bx+38}" y="27" font-size="11.5" fill="#333">{escape(lab)}</text>')
    for gid, name, x, y, w, h in GROUPS:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fafafa" stroke="#90a4ae" stroke-width="1.5" stroke-dasharray="6 4"/>')
        o.append(f'<text x="{x+12}" y="{y+22}" font-size="13" font-weight="bold" fill="#546e7a">{escape(name)}</text>')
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
            lx, ly = lp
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
        if n.get("new"):
            bw = 64
            o.append(f'<rect x="{n["x"]+n["w"]-bw-8}" y="{n["y"]-9}" width="{bw}" height="18" rx="9" fill="{R.FILL[n["new"]]}" stroke="#f9a825"/>')
            o.append(f'<text x="{n["x"]+n["w"]-bw/2-8}" y="{n["y"]+4}" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#6d4c00">신규 {R.REV_NAME[n["new"]]}</text>')
        y = n["y"] + 42
        for ln, rv in layout(n):
            if rv:
                tw = sum(cw(c) for c in ln) * 0.97 + 6
                o.append(f'<rect x="{n["x"]+9}" y="{y-12}" width="{tw:.0f}" height="16" rx="2" fill="{R.FILL[rv]}"/>')
            o.append(f'<text x="{n["x"]+12}" y="{y}" font-size="11.5" fill="#333">{escape(ln)}</text>')
            y += 15
        if n["tags"]:
            o.append(f'<text x="{n["x"]+n["w"]-10}" y="{n["y"]+n["h"]-8}" font-size="11" font-weight="bold" text-anchor="end" fill="{EV_TAG_COLOR}">근거: {escape(" ".join("["+t+"]" for t in n["tags"].split()))}</text>')
    lx, ly = LEG_X, LEG_Y
    o.append(f'<rect x="{lx}" y="{ly}" width="250" height="132" rx="8" fill="#ffffff" stroke="#9e9e9e"/>')
    o.append(f'<text x="{lx+12}" y="{ly+20}" font-size="13" font-weight="bold">범례</text>')
    for i, (k, t) in enumerate(LEGEND):
        st = STYLE[k]; yy = ly + 30 + i * 24
        dash = ' stroke-dasharray="5 3"' if st["dash"] else ""
        o.append(f'<rect x="{lx+12}" y="{yy}" width="34" height="16" rx="4" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        o.append(f'<text x="{lx+56}" y="{yy+12}" font-size="11.5" fill="#333">{escape(t)}</text>')
    for i, t in enumerate(NOTES):
        for j, ln in enumerate(wrap(t, 1560)):
            o.append(f'<text x="310" y="{LEG_Y+25+i*44+j*16}" font-size="11.5" fill="#b71c1c">{escape(ln)}</text>')
    o.append('</svg>')
    return "\n".join(o)

def hx(s):
    return escape(s, {'"': "&quot;"})

def label_html(n):
    tt = f"<b>{escape(n['title'])}</b>"
    if n.get("new"):
        tt = f'<span style="{R.CSS[n["new"]]}"><b>{escape(n["title"])}</b></span> <span style="{R.CSS[n["new"]]}"><b>[신규 {R.REV_NAME[n["new"]]}]</b></span>'
    parts = [tt] + [(f'<span style="{R.CSS[rv]}">{escape(l)}</span>' if rv else escape(l)) for l, rv in layout(n)]
    if n["tags"]:
        tag = '<div style="text-align:right"><b><font color="%s">근거: %s</font></b></div>' % (EV_TAG_COLOR, escape(" ".join("[" + t + "]" for t in n["tags"].split())))
        return "<br>".join(parts) + tag
    return "<br>".join(parts)

def build_drawio():
    cells = []
    for gid, name, x, y, w, h in GROUPS:
        cells.append(f'<mxCell id="{gid}" value="{hx("<b>"+escape(name)+"</b>")}" style="rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#fafafa;strokeColor=#90a4ae;dashed=1;dashPattern=6 4;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontSize=12;fontColor=#546e7a;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="title" value="{hx("<b>"+escape(TITLE)+"</b>")}" style="text;html=1;align=left;verticalAlign=middle;fontSize=20;" vertex="1" parent="1"><mxGeometry x="30" y="8" width="1200" height="30" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="subtitle" value="{hx(SUB)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#555555;" vertex="1" parent="1"><mxGeometry x="30" y="40" width="1500" height="22" as="geometry"/></mxCell>')
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f"형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})"), (R.PREV, f"연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}")])):
        bx = 1010 + k * 330
        cells.append(f'<mxCell id="hlsw{k}" value="" style="rounded=1;arcSize=15;html=1;fillColor={R.FILL[rv]};strokeColor=#f9a825;" vertex="1" parent="1"><mxGeometry x="{bx}" y="14" width="30" height="16" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="hllb{k}" value="{hx(lab)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{bx+38}" y="11" width="290" height="22" as="geometry"/></mxCell>')
    for n in N.values():
        st = STYLE[n["kind"]]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        style = f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={st['fill']};strokeColor={st['stroke']};strokeWidth=2;{dash}align=left;verticalAlign=top;spacingLeft=8;spacingRight=8;spacingTop=4;fontSize=11;"
        cells.append(f'<mxCell id="{n["id"]}" value="{hx(label_html(n))}" style="{style}" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
    def fr(side, f):
        return {"l": (0, f), "r": (1, f), "t": (f, 0), "b": (f, 1)}[side]
    for eid, s, d, ex, en, wps, label, kind, lp in E:
        st = STYLE[kind]
        dash = "dashed=1;dashPattern=7 4;" if st["dash"] else ""
        exx, exy = fr(*ex); enx, eny = fr(*en)
        sa = "startArrow=block;startFill=1;" if eid in BIDIR else ""
        style = (f"{sa}endArrow=block;endFill=1;html=1;edgeStyle=none;rounded=0;strokeWidth=2;strokeColor={st['stroke']};{dash}"
                 f"exitX={exx};exitY={exy};exitDx=0;exitDy=0;entryX={enx};entryY={eny};entryDx=0;entryDy=0;"
                 f"fontSize=10;fontColor={st['stroke']};labelBackgroundColor=#ffffff;")
        pts = "".join(f'<mxPoint x="{p[0]}" y="{p[1]}"/>' for p in wps)
        arr = f'<Array as="points">{pts}</Array>' if pts else ""
        cells.append(f'<mxCell id="{eid}" value="{hx(label)}" style="{style}" edge="1" parent="1" source="{s}" target="{d}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
    cells.append(f'<mxCell id="legend" value="&lt;b&gt;범례&lt;/b&gt;" style="rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#9e9e9e;verticalAlign=top;align=left;spacingLeft=12;fontSize=13;" vertex="1" parent="1"><mxGeometry x="{LEG_X}" y="{LEG_Y}" width="250" height="132" as="geometry"/></mxCell>')
    for i, (k, t) in enumerate(LEGEND):
        st = STYLE[k]; yy = LEG_Y + 30 + i * 24
        dash = "dashed=1;dashPattern=5 3;" if st["dash"] else ""
        cells.append(f'<mxCell id="lg{i}" value="" style="rounded=1;arcSize=20;html=1;fillColor={st["fill"]};strokeColor={st["stroke"]};strokeWidth=2;{dash}" vertex="1" parent="1"><mxGeometry x="{LEG_X+12}" y="{yy}" width="34" height="16" as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="lgt{i}" value="{hx(t)}" style="text;html=1;align=left;verticalAlign=middle;fontSize=11.5;" vertex="1" parent="1"><mxGeometry x="{LEG_X+56}" y="{yy-3}" width="190" height="22" as="geometry"/></mxCell>')
    cells.append(f'<mxCell id="caveat" value="{hx("<br>".join(escape(t) for t in NOTES))}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11.5;fontColor=#b71c1c;" vertex="1" parent="1"><mxGeometry x="310" y="{LEG_Y+20}" width="1560" height="90" as="geometry"/></mxCell>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="session" name="세션 유지·종료 조건"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

open(os.path.join(OUT, "meta-ai-session-lifetime.svg"), "w", encoding="utf-8").write(build_svg())
open(os.path.join(OUT, "meta-ai-session-lifetime.drawio"), "w", encoding="utf-8").write(build_drawio())
print("ok")
