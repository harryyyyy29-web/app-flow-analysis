#!/usr/bin/env python3
"""Audio buffers and barge-in diagram.
Usage: make_audio.py <outdir>   -> meta-ai-audio-bargein.svg / .drawio"""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
from rev import H as HL

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 2020, 1350
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"
EV_TAG_COLOR = "#455a64"
STYLE = {
    "obs":  dict(fill="#e8f5e9", stroke="#2e7d32", dash=False),
    "inf":  dict(fill="#fff3e0", stroke="#ef6c00", dash=True),
    "unk":  dict(fill="#eeeeee", stroke="#757575", dash=True),
    "user": dict(fill="#e3f2fd", stroke="#1565c0", dash=False),
    "note": dict(fill="#fffde7", stroke="#f9a825", dash=False),
}
TITLE = "Meta AI 앱: 입력 오디오 버퍼 경로와 끼어들기(barge-in) 흐름"
SUB = ("com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · 이 도면은 R3에서 신규 · E 도면과 겹치는 설명은 E에서 풀어 쓰고 여기서는 구조만 보여 줌")

GROUPS = [
    ("g_in", "① 입력 오디오가 지나는 버퍼 (안경 → 폰)", 20, 80, 1060, 830),
    ("g_bi", "② 끼어들기(barge-in) 흐름 — 응답 재생 중에 사용자가 말할 때", 1110, 80, 890, 894),
    ("g_v4", "③ Vad4BargeInDetector 내부 구조 (위 ②의 감지기를 층별로 확대)", 20, 980, 1980, 200),
]

N = {}
def node(i, x, y, w, h, kind, title, body, tags="", new=0):
    N[i] = dict(id=i, x=x, y=y, w=w, h=h, kind=kind, title=title, body=body, tags=tags, new=R.norm(new))

# ---- column: server-bound path (x=40)
node("B3", 40, 130, 300, 262, "obs", "서버 전송 버퍼 (ServerAudioSink)",
     ["연결 허브가 만든 sink가 프레임에 시간표(timestampMs, kFrameTime)를 붙여 서버 연결로 보냄.",
      "웨이크워드 승인 전엔 enableBuffering으로 보관하고, 한도(Wakeword audio buffer limit)를 넘기면 보관분을 버림. 승인되면 보관분을 한꺼번에 몰아서 전송(burstBufferedFrames).",
      "연결이 없을 때 온 프레임은 드롭하고 개수를 셈(첫 바이트 전 드롭 수)."], "E24 E27 E29", new=3)
# ---- column: ingress stages (x=420)
node("I1", 420, 130, 300, 150, "obs", "① 프레이밍 (EncodedAudioFrameAdapter)",
     ["안경 마이크 소리가 Opus 프레임으로 도착. 쪼개져 온 바이트를 프레임 하나가 될 때까지 모으고(bufferedBytes), 길이 정보가 이상하면 쌓인 바이트를 버림."], "E14 E29", new=3)
node("I3", 420, 300, 300, 150, "inf", "③ 엔진 입력 대기 (ActionPlanManager)",
     ["엔진의 오디오 입력부가 준비되기 전 도착분은 임시 버퍼에 두었다가 준비되면 공급(feeding audio buffer)하는 구조로 읽힘. 실시간 청크를 건너뛰는 분기도 있으나 조건은 미확인."], "E29", new=3)
node("I4", 420, 470, 300, 190, "obs", "④ 디코드 (Opus → PCM)",
     ["스트림 설명자(샘플레이트·인코딩)가 오기 전에는 바이트를 보관만 함. 디코드에 실패하면 해당 바이트를 버림. 길이가 이상한 청크는 거부. 이미 PCM이면 건너뜀. VAD·끝점 래퍼는 설명자 전 청크를 버림."], "E14 E29", new=3)
# ---- column: consumers (x=760)
node("B1", 760, 130, 300, 292, "obs", "프리롤 링버퍼 + ASR 가동",
     ["최근 오디오를 고정 길이 프리롤(setFixedPrerollDuration, MC phone_asr_preroll_audio_duration)만큼 계속 보관.",
      "VAD가 말 시작을 잡으면 프리롤과 함께 ASR을 켬. 높은 확신(vad_high_confidence)은 즉시, 낮은 확신(vad_low_confidence_confirmation)은 확인 후.",
      "startListening은 한 번에 하나만 유효. 새 요청이 이전 요청을 대체하고 낡은 중지 요청은 무시."], "E14 E28 E29", new=3)
node("B2", 760, 442, 300, 232, "obs", "ASR·STITO 입력 가공",
     ["ASR 요청에 voiceStartMs·voiceEndMs가 있으면 그 구간만 잘라 넣음(웨이크워드 끝 시각으로 자르는 방식과는 동시 불가).",
      "STITO는 고정 길이 청크로 넣고(audio_chunk_ms가 기대값과 맞아야 함) 남는 바이트는 0으로 채움. 첫 말소리 전 무음 청크는 버림. 모델이 듣기 상태가 아니면 오디오를 버림."], "E21 E29", new=3)
node("B4", 760, 694, 300, 196, "obs", "오디오 로깅 링버퍼",
     ["타임스탬프가 붙은 링버퍼에 오디오를 보관(MC ring_buffer_max_bytes, interaction_audio_max_bytes). 오래된 항목부터 밀어냄.",
      "ASR 시작·종료 시각으로 한 턴 구간을 표시. 업로드는 동의 조건(canLogAudioToServer)을 통과할 때만, LOCAL_ONLY+삭제 설정이면 폐기. 업로드 대기열이 차면 즉시 전송."], "E14 E29", new=3)
# ---- barge-in column (x=1130, w=850)
node("K1", 1130, 120, 850, 122, "obs", "응답 재생 중에도 입력이 이어지고 감지기가 돈다",
     ["TTS를 재생하는 동안에도 마이크 스트림은 계속 도착하고, 끼어들기 감지기(Vad4BargeInDetector)가 같은 오디오에서 돈다. 상태: SPEECH_NOT_STARTED → SPEECH_STARTED → DETECTED / WAIT_ASR_CONFIRM / CANCELLED.",
      "모델은 ExecuTorch vad_model.pte(또는 vad_jit.pt)와 설정 vad_bargein_config.json이며 언어별 ASR 리소스에서 로드. 둘 다 없으면 비활성 모듈이 되어 감지는 항상 '아님'."], "E28", new=3)
node("K2", 1130, 262, 850, 150, "inf", "감지기 두 종류와 임계값",
     ["VadOnly: VAD 확률이 임계값(vad_only_vad_prob_threshold) 이상이고 최근 구간 성공률·RMS 에너지 조건을 만족하면 바로 감지.",
      "VadAndAsr(추정): 더 낮은 임계값(vad_gated_vad_prob_threshold)으로 후보를 잡고, 낮은 확신이면 ASR을 켜서 말이 맞는지 확인(handleLowConfidenceBargeIn → WAIT_ASR_CONFIRM → AsrConfirmed). 확인이 끝나기 전엔 '감지 가능성' 단계(Potential)로 보고.",
      "실행 중 임계값을 바꾸는 함수가 있고 시작 임계값보다 낮으면 '상태 꼬임' 경고. 모델 lookahead만큼 말 시작은 앞당겨 보고되지만 감지 지연은 길어짐. 대기 시간 초과는 '아님'."], "E28", new=3)
node("K3", 1130, 432, 850, 168, "inf", "웨이크워드 게이트 (일부 턴에만 적용)",
     ["진행 중 턴이 '웨이크워드로 시작하는 끼어들기'를 요구하면 SpeechDetected를 보류(StartListeningDeferral=BargeInWakeword)하고, ASR 결과가 웨이크워드로 시작할 때만 통과. '정지' 같은 단독 정지어는 웨이크워드 없이 통과.",
      "요구 조건으로 확인된 것: 서버 중심 세션의 최종 PLLM 턴(\"Final PLLM turn requires a wakeword to barge in\"; 이 턴의 SpeechDetected는 무시), 텔레메트리 gate_reason 값 last_pllm_turn·unresponded_turn(응답 전 턴으로 읽힘). 통화 최종 턴의 끼어들기 자체를 끄는 설정(disable_barge_in_on_final_comms_turn)도 있음.",
      "턴이 응답 없이 닫히면 게이트 해제. 응답 음성이 시작됐는데 게이트가 아직이면 '응답에 겹쳐 말함'으로 집계. 그 밖의 턴 규칙은 미확인."], "E27 E28", new=3)
node("K4", 1130, 620, 850, 168, "obs", "통과 → 재생 중지 (폰 턴)와 서버 턴 경로",
     ["폰 턴: AipcSpeechDetectedHandler가 SpeechDetected를 받아, 맞는 서브 인터랙션과 재생 중 TTS가 있으면 sendBargeInTtsStop으로 TtsControl을 보내 재생을 끊고 감지 방식(BargeIn / AsrConfirmed)과 끼어들기 지연(bargeInLatencyMs)을 기록. 재생 중인 폰 턴 TTS가 없으면 무시(\"no playing phone turn TTS to interrupt\"). 로컬 끼어들기로 새 서브 인터랙션을 만드는 함수에는 재생 중이던 서버 TTS를 끊는 로그(\"Interrupted server tts\")도 있음.",
      "서버 턴은 다른 진입점: StartOfUserSpeech 메시지를 받으면(processStartOfUserSpeechServerMode) 폰이 TtsControl을 보내 끊음. 안경이 서버 턴을 멈추면 중재기가 턴을 폐기(recordServerTurnInterruption). 즉 폰 VAD 감지기 경로와 같은 규칙으로 보이지 않음. 서버가 자체로 끼어들기를 판단하는지는 앱에서 안 보임."], "E28", new=3)
node("K5", 1130, 808, 850, 164, "obs", "오탐(false barge-in): 말이 없었는데 끼어들기로 판정",
     ["닫히는 대상은 끼어들기로 새로 만든 서브 인터랙션(사용자 발화 턴)이고, 끊긴 응답이 아님. 재생 중지(TtsControl)는 SpeechDetected 시점에 이미 나가므로 응답은 이미 끊겼을 가능성이 높음. 발화가 이어지지 않아 무음으로 끝나면 사유 \"False barge-in: Silence\"로 닫고 연속 횟수를 셈. 오탐 여부를 가르는 조건 코드는 미확인(침묵 타이머→IN:SILENCE 턴 경로와 이어지는 것으로 보임, 추정). 오탐을 부르는 원인(소음·주변 소리·재생음 유입 등)은 코드에 없어 추정. 연속 무음이 이어지면 세션 종료(횟수 기준 미확인). 정상 종료가 오면 횟수 초기화. 웨이크워드 끼어들기가 무음이면 안내음 생략.",
     HL("이전 TTS를 재개하는 경로: 종료 사유 열거형에 PREVIOUS_TTS_RESUMED가 있어 오탐 뒤 재개가 있을 수 있음. 해당 코드는 분석에서 못 찾음(D의 ⑬).", 5)], "E28", new=3)


node("L1", 40, 1022, 440, 146, "obs", "① 래퍼 (runtime_vad/…ModuleWrapper)",
     ["AIR 인터랙션 매니저가 마이크 PCM 청크를 이 래퍼에 넣음. 스트림 설명자가 정해지기 전 청크는 버림. run()으로 구동하고 cleanup()으로 정리. 결과는 \"VAD barge-in detection returned {}\"로 보고."], "E28 E29", new=3)
node("L2", 540, 1022, 440, 146, "obs", "② 모듈·API (ml_service/modules/bargein)",
     ["비동기 잡으로 실행(성공·예외·취소 로그). 시작 때 설정(vad_bargein_config.json)과 모델(vad_model.pte 또는 vad_jit.pt)을 언어 리소스에서 읽어 감지기를 만듦. 질의 API: 말 시작 시각, 끼어들기 지연, 최근 VAD 확률. 리셋(프리롤 재생 여부 선택)은 SPEECH_NOT_STARTED일 때만 적용, 임계값은 실행 중 갱신 가능."], "E28", new=3)
node("L3", 1040, 1022, 440, 146, "obs", "③ 감지기 (langtech/bargein)",
     ["VadModel(PySpeechEncoderModelET: 상태 텐서를 가진 스트리밍 인코더, et_chunk_size 단위, lookahead_ms)이 청크마다 VAD 확률을 냄. VadProbSmoothingDeque가 윈도우 안에서 임계값을 넘은 비율(성공률)을 계산하고 RMS 에너지 조건(선택)까지 봐서 판정. VadOnly 또는 VadAndAsr 감지기가 이 결과로 상태기계를 굴림."], "E28", new=3)
node("L4", 1540, 1022, 440, 146, "inf", "④ 출력",
     ["BargeInState를 채널로 발행(sendBargeInState). 후보(Potential)와 확정(Detected) 두 단계를 평균 RMS·지연과 함께 기록. 소비자는 AipcSpeechDetectedHandler(재생 중지), AsrAction(게이트), 텔레메트리로 읽힘. SimpleNeuralEndpointer 안에도 같은 종류의 VAD 끼어들기 감지기를 구성하는 경로가 있으나 어느 쪽이 실제로 쓰이는지는 미확인."], "E28", new=3)

BIDIR = set()
def mid(ids):
    n = N[ids]; return n["y"] + n["h"] / 2
E = []
def edge(eid, s, d, ex, en, wps=(), label="", kind="obs", lp=None):
    E.append((eid, s, d, ex, en, list(wps), label, kind, lp))

# ingress chain
edge("i13", "I1", "I3", ("b", .5), ("t", .5), [], "", "obs")
edge("i34", "I3", "I4", ("b", .5), ("t", .5), [], "", "inf")
# server-bound branch (left of ingress column)
edge("i1_b3", "I1", "B3", ("l", .5), ("r", .62), [(380, mid("I1")), (380, 130 + 262 * .62)], "서버용(Opus, 추정)", "inf", (380, 118))
# PCM fan-out to consumers (trunk x=740)
for nid in ["B1", "B2", "B4"]:
    edge(f"i4_{nid}", "I4", nid, ("r", .5), ("l", .5), [(740, mid("I4")), (740, mid(nid))], "", "obs")
# barge-in chain
edge("k12", "K1", "K2", ("b", .5), ("t", .5), [], "", "obs")
edge("k23", "K2", "K3", ("b", .5), ("t", .5), [], "", "inf")
edge("k34", "K3", "K4", ("b", .5), ("t", .5), [], "통과", "obs", (1560, N["K4"]["y"] - 8))
edge("k45", "K4", "K5", ("b", .5), ("t", .5), [], "무음으로 끝나면", "obs", (1580, N["K5"]["y"] - 8))
edge("l12", "L1", "L2", ("r", .5), ("l", .5), [], "", "obs")
edge("l23", "L2", "L3", ("r", .5), ("l", .5), [], "", "obs")
edge("l34", "L3", "L4", ("r", .5), ("l", .5), [], "", "inf")
# cross-group links
def fr(nid, y):
    n = N[nid]; return min(.9, max(.1, (y - n["y"]) / n["h"]))
edge("b1_k2", "B1", "K2", ("r", .5), ("l", fr("K2", mid("B1"))), [(1095, mid("B1")), (1095, N["K2"]["y"] + N["K2"]["h"] * fr("K2", mid("B1")))], "같은 PCM에서 VAD 구동", "obs", (1095, mid("B1") - 8))
edge("b2_k3", "B2", "K3", ("r", .5), ("l", fr("K3", mid("B2"))), [(1095, mid("B2")), (1095, N["K3"]["y"] + N["K3"]["h"] * fr("K3", mid("B2")))], "ASR 확인", "inf", (1095, mid("B2") - 8))

LEGEND = [("obs", "코드·스키마에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 (검증 전)"),
          ("unk", "분기 조건·설정 의존, 미확인"), ("user", "입력")]
LEG_X, LEG_Y = 30, 1200
NOTES = [
    "※ 정적 분석 결과이며 안경을 연결한 실제 호출은 관찰하지 않았습니다. 버퍼 크기·프리롤 길이·VAD 임계값 같은 숫자는 서버에서 내려오는 설정값(MobileConfig)이라 앱에서 확인할 수 없습니다. '미확인'은 이번 분석에서 코드를 못 찾았다는 뜻입니다.",
    "※ 서버 턴의 끼어들기는 별도 진입점(StartOfUserSpeech)이 확인될 뿐, 서버 쪽 판단은 앱에서 보이지 않습니다. 오탐의 원인(소음·재생음 유입 등)은 이름과 구조에서의 추정입니다.",
    "※ 입력부 ①~④의 연결 순서와 서버 전송이 인코딩된 프레임에서 갈라지는지 여부는 각 함수의 문자열로 이은 것이라 일부는 추정입니다. 끼어들기 게이트가 서버 턴에도 같은 규칙인지는 미확인입니다.",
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
            o.append(f'<text x="310" y="{1225+i*44+j*16}" font-size="11.5" fill="#b71c1c">{escape(ln)}</text>')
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
    cells.append(f'<mxCell id="caveat" value="{hx("<br>".join(escape(t) for t in NOTES))}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11.5;fontColor=#b71c1c;" vertex="1" parent="1"><mxGeometry x="310" y="1220" width="1560" height="90" as="geometry"/></mxCell>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="audiobarge" name="입력 버퍼와 끼어들기"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

open(os.path.join(OUT, "meta-ai-audio-bargein.svg"), "w", encoding="utf-8").write(build_svg())
open(os.path.join(OUT, "meta-ai-audio-bargein.drawio"), "w", encoding="utf-8").write(build_drawio())
print("ok")
