#!/usr/bin/env python3
"""Sequence (time-order) diagrams: Gemini and Bixby, one page."""
import re
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from palette import C, BASE  # noqa

PATH = sys.argv[1]
cells = []
_id = [0]


def nid():
    _id[0] += 1
    return f"q{_id[0]}"


def esc(s):
    return escape(s, {'"': "&quot;"})


def vertex(x, y, w, h, value, style):
    i = nid()
    cells.append(f'<mxCell id="{i}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def line(x1, y1, x2, y2, value, style):
    i = nid()
    cells.append(f'<mxCell id="{i}" value="{esc(value)}" style="{style}" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
                 f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')


EB = "html=1;rounded=0;endArrow=block;endFill=1;fontSize=11;labelBackgroundColor=#ffffff;align=center;verticalAlign=bottom;"
KIND = {
    "c": EB + "strokeColor=#424242;strokeWidth=1.5;",
    "r": EB + "strokeColor=#424242;strokeWidth=1.2;dashed=1;endArrow=open;",
    "a": EB + "strokeColor=#ef6c00;strokeWidth=3;fontColor=#bf360c;",
    "v": EB + "strokeColor=#ad1457;strokeWidth=3;fontColor=#880e4f;",
}


def lbl(fn, desc=""):
    t = f"<b>{fn}</b>" if fn else ""
    if desc:
        t += ("<br>" if t else "") + f"<font color='#555555'>{desc}</font>"
    return t


def draw(top, title, parts, steps, colw=300, left=200):
    """parts: [(key, name, concept)], steps: list of tuples."""
    X = {k: left + i * colw + colw // 2 for i, (k, _, _) in enumerate(parts)}
    width = left + colw * len(parts) + 40
    vertex(10, top, width, 40, f"<b style='font-size:20px'>{title}</b>",
           "text;html=1;align=left;verticalAlign=middle;spacingLeft=4;")
    hy = top + 50
    for k, name, con in parts:
        f, s = C[con]
        if con in ("link", "server", "note"):
            f = "#f5f5f5"
        vertex(X[k] - colw // 2 + 15, hy, colw - 30, 54, f"<b>{name}</b>",
               f"rounded=1;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};strokeWidth=2;fontSize=13;align=center;verticalAlign=middle;")
    y = hy + 80
    n = 0
    alt = []
    sec_rows = []
    for st in steps:
        kind = st[0]
        if kind == "sec":
            y += 14
            sec_rows.append((y, st[1]))
            y += 40
            continue
        if kind == "alt":
            alt.append((y, st[1]))
            y += 30
            continue
        if kind == "end":
            y0, t = alt.pop()
            vertex(left - 10, y0, width - left - 20, y - y0 + 6, "",
                   "rounded=0;html=1;fillColor=none;strokeColor=#757575;dashed=1;strokeWidth=1.5;")
            vertex(left - 10, y0, 330, 24, f"<b>{t}</b>",
                   "rounded=0;html=1;fillColor=#eeeeee;strokeColor=#757575;fontSize=11;align=left;spacingLeft=6;")
            y += 16
            continue
        n += 1
        if kind == "note":  # (note, who, fn, desc, lines)
            _, who, fn, desc = st[:4]
            lines = 1 + desc.count("<br>") + (1 if desc else 0)
            h = 18 + 15 * lines
            f, s = C[dict((k, c) for k, _, c in parts)[who]]
            vertex(X[who] - colw // 2 + 25, y, colw - 50, h, f"<b>{n}.</b> " + lbl(fn, desc),
                   f"rounded=1;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=11;align=left;verticalAlign=middle;spacingLeft=6;")
            y += h + 14
        else:  # (k, src, dst, fn, desc)
            _, src, dst, fn, desc = st
            lines = 1 + desc.count("<br>") + (1 if desc else 0)
            y += 15 * lines + 6
            x1, x2 = X[src], X[dst]
            line(x1, y, x2, y, f"<b>{n}.</b> " + lbl(fn, desc), KIND[kind])
            y += 22
    bottom = y + 10
    # section labels (left column) + divider lines
    for sy, t in sec_rows:
        vertex(10, sy, left - 30, 34, f"<b>{t}</b>",
               "rounded=1;html=1;fillColor=#424242;fontColor=#ffffff;strokeColor=none;fontSize=12;align=center;verticalAlign=middle;whiteSpace=wrap;")
        line(left - 20, sy + 17, width - 10, sy + 17, "", "html=1;endArrow=none;strokeColor=#bdbdbd;dashed=1;")
    # lifelines (drawn last so they are under? draw.io z-order = order; put lifelines first by prepending)
    ll = []
    for k, _, _ in parts:
        i = nid()
        ll.append(f'<mxCell id="{i}" style="html=1;endArrow=none;strokeColor=#9e9e9e;strokeWidth=1.5;dashed=1;dashPattern=4 4;" edge="1" parent="1">'
                  f'<mxGeometry relative="1" as="geometry"><mxPoint x="{X[k]}" y="{hy + 54}" as="sourcePoint"/>'
                  f'<mxPoint x="{X[k]}" y="{bottom}" as="targetPoint"/></mxGeometry></mxCell>')
    cells[:0] = ll
    return bottom + 40, width


# ======================= Gemini =======================
GP = [("gl", "AI 안경", "glasses"), ("bt", "안드로이드\n블루투스 오디오", "link"), ("gc", "Glasses Core", "core"),
      ("gsa", "Google 앱 (Gemini)", "google"), ("srv", "Google 서버", "server")]
GS = [
    ("sec", "① 호출"),
    ("note", "gl", "핫워드 감지", "\"Hey Google\" — 안경 칩이 직접 판단"),
    ("c", "gl", "gc", "ObserveEvents → LaunchAssistant", "name=google, 세션 번호, 호출어 정보(프리롤 길이)"),
    ("note", "gc", "AssistantSessionManager", "google → Gemini 쪽으로 배정 · 세션 1개만<br>HotwordBuffer 준비 (3초 안에 안 가져가면 버림)"),
    ("sec", "② 마이크 수신"),
    ("a", "gl", "gc", "AudioCapture.CaptureStream", "마이크 4개 Opus 압축 · 호출어 직전 1.6~2초부터 계속"),
    ("note", "gc", "지터버퍼 → Opus 해제 → HotwordBuffer", "프리롤 + 실시간을 한 줄로 이어 붙여 쌓음"),
    ("sec", "③ 대화 시작"),
    ("note", "gc", "OverlayStandardActivity + 오디오 포커스 요청", "Gemini 화면 (디스플레이 기종만)<br>「일시적 독점」 포커스 → 폰 음악 일시정지"),
    ("c", "gc", "gsa", "ArStream: CONVERSATION_MODE_START", "세션 번호 · startCamera 포함"),
    ("c", "gsa", "gc", "AudioCaptureV2 → 오디오 요청", "16 kHz 1채널, source 1999(호출어 오디오)"),
    ("r", "gc", "gsa", "오디오 파이프 전달", "PFD = 앱끼리 데이터를 흘려보내는 파이프"),
    ("note", "gc", "HotwordBuffer 비우기 → SeaNet", "4채널 → 잡음 제거 → 1채널 16 kHz"),
    ("a", "gc", "gsa", "파이프로 오디오 계속 씀", "프리롤부터 실시간까지 연속"),
    ("note", "gc", "TinyGemma (동시에)", "같은 오디오로 간단 명령인지 판단"),
    ("sec", "④ 답변 만들기"),
    ("a", "gsa", "srv", "오디오 실시간 전송 + VerifiedHotwordEvent", "호출어 위치 · 길이 · 점수 → 서버가 재확인 (추정)"),
    ("c", "gsa", "gc", "ArResponse: LISTENING → TRANSCRIBING", "상태 · 자막 전달 → 안경 화면 갱신"),
    ("alt", "선택: 카메라를 쓰는 경우"),
    ("note", "gsa", "startCameraOnSessionActive", "대화 시작 설정 · TinyGemma 제안 · 버튼 중 하나"),
    ("c", "gsa", "gc", "ICameraProjectedService.openStream → start(Surface)", "카메라 열기 요청"),
    ("c", "gc", "gl", "Camera.OpenStream", "안경 카메라 켜기 (표시등)"),
    ("v", "gl", "gc", "Camera.ReceiveStream", "HEVC(H.265) · 기본 초당 1장 · 1024×768"),
    ("v", "gc", "gsa", "디코드 → Surface로 프레임", ""),
    ("v", "gsa", "srv", "영상 프레임 / 사진 전송", ""),
    ("end",),
    ("alt", "선택: 간단 명령 (\"볼륨 올려\")"),
    ("c", "gc", "gsa", "onCommandProposed(명령)", "TinyGemma가 찾은 명령 제안"),
    ("r", "gsa", "gc", "수락 / 거절", "사진·볼륨·시간 등 수락 · 카메라·번역은 Google 앱이 직접"),
    ("note", "gc", "OnPhoneCommandHandler", "폰에서 바로 실행"),
    ("c", "gc", "gl", "AudioPlayback.playSound(번호)", "안경 내장 음성으로 응답 (④)"),
    ("end",),
    ("sec", "⑤ 답변 소리"),
    ("r", "srv", "gsa", "답변 텍스트 · 음성", "(추정)"),
    ("c", "gsa", "gc", "ArResponse: RESPONDING", ""),
    ("note", "gsa", "AudioTrack (어시스턴트 음성 용도)", "통화 장치가 안경 SCO면 그쪽, 아니면 일반 재생 (보통 A2DP)<br>통화 장치를 설정하는 쪽이 없어 A2DP 가능성 큼"),
    ("a", "gsa", "bt", "AudioTrack 재생", "① 일반 안드로이드 오디오 경로"),
    ("a", "bt", "gl", "블루투스 HFP(통화용) 또는 A2DP(음악용)", "안경 스피커에서 재생"),
    ("note", "gc", "HostPlaybackAudioPolicy", "\"Gemini 말하기 시작\" 감지 · 출력이 안경인지 확인"),
    ("sec", "⑥ 종료"),
    ("c", "gsa", "gc", "onMicCloseRequest / ArResponse: STOPPED", "후속 질문이면 마이크 다시 열기"),
    ("c", "gl", "gc", "SessionClosed", "TIMED_OUT · DOFFED(벗음) · INTERRUPTED 등"),
    ("note", "gc", "세션 종료", "오디오 · 카메라 정리"),
]

# ======================= Bixby =======================
BP = [("gl", "AI 안경", "glasses"), ("bt", "안드로이드\n블루투스 오디오", "link"), ("gc", "Glasses Core", "core"),
      ("wk", "bixby.wakeup", "samsung"), ("arm", "ARManager", "samsung"), ("ag", "bixby.agent", "samsung"), ("srv", "Samsung 서버", "server")]
BS = [
    ("sec", "⓪ 미리 준비"),
    ("c", "arm", "gc", "vendor_assistant_package = bixby.wakeup", "Bixby 담당 앱 등록 (연결될 때마다)"),
    ("c", "wk", "gc", "registerListener(includePrewarmedAudio=true)", "\"호출되면 오디오와 함께 알려줘\""),
    ("sec", "① 호출"),
    ("note", "gl", "핫워드 감지", "\"Hi Bixby\" — 안경 칩이 직접 판단"),
    ("c", "gl", "gc", "ObserveEvents → LaunchAssistant", "name=samsung.bixby, 세션 번호, 호출어 정보"),
    ("note", "gc", "AssistantSessionManager", "google이 아님 → Bixby 쪽(VENDOR) 배정"),
    ("sec", "② 마이크 수신"),
    ("a", "gl", "gc", "AudioCapture.CaptureStream", "Opus · 호출어 직전부터"),
    ("note", "gc", "HotwordBuffer", "프리롤 + 실시간 이어 붙임 · 잡음 제거 안 함"),
    ("sec", "③ 대화 전달 · 재확인"),
    ("c", "gc", "wk", "onNewSession", "세션 번호 + 녹음 오디오 파이프(4채널 원본)"),
    ("a", "gc", "wk", "파이프로 4채널 오디오 계속 전달", ""),
    ("note", "wk", "GlassesKwdDetector + PostVerifier", "폰에서 재확인: 진짜 \"Hi Bixby\"? 내 목소리?"),
    ("c", "wk", "arm", "openTypedAssetFileDescriptor", "glasses_dss_enforced_4ch.v1 파이프 열기"),
    ("a", "wk", "arm", "4채널 오디오 쓰기", ""),
    ("note", "arm", "DSS 모델", "착용자 음성 분리: 목소리만 남김 → 1채널"),
    ("a", "arm", "wk", "1채널 16 kHz 읽기", ""),
    ("sec", "④ Bixby 실행"),
    ("c", "wk", "ag", "GlassAgentHandoff → startActivity(GlassReceiver)", "안경 화면에 실행 · 안경 BT 기기 정보"),
    ("note", "ag", "BixbyController 시작 + 오디오 포커스 요청", "\"안경 터치패드로 실행\" 표시 · 투명 창(제스처용)<br>「일시적 독점」 포커스 → 음악 일시정지"),
    ("c", "ag", "wk", "startService(UtteranceRecordService)", "\"안경 마이크 · 목소리 분리 켜고 녹음\""),
    ("a", "wk", "ag", "소켓 파이프로 1채널 16 kHz", "목소리 분리를 거친 오디오"),
    ("sec", "⑤ 답변 만들기"),
    ("a", "ag", "srv", "BixbyConversationManager: 오디오 전송", "음성 인식 · 이해 (서버)"),
    ("r", "srv", "ag", "답변 · 음성", ""),
    ("sec", "⑥ 답변 소리"),
    ("note", "ag", "setPreferredDevice(안경 HFP 장치)", "출력 장치를 안경의 통화용 블루투스로 직접 지정"),
    ("a", "ag", "bt", "AudioTrack 재생", "① 일반 안드로이드 오디오 경로"),
    ("a", "bt", "gl", "블루투스 HFP (통화용 연결)", "안경 스피커에서 재생"),
    ("note", "arm", "PlayStateObserver", "안경으로 재생 중 → 에코 제거에 반영"),
    ("alt", "반복: 이어서 말하기 (말 끊기 가능)"),
    ("c", "ag", "wk", "다시 녹음 요청", "같은 방식으로 반복"),
    ("end",),
    ("sec", "⑦ 종료"),
    ("c", "gl", "ag", "안경에서 뒤로 스와이프", "투명 창이 받아 Bixby 닫기"),
    ("c", "gl", "gc", "SessionClosed", "TIMED_OUT · DOFFED 등"),
]

y1, w1 = draw(10, "Gemini — 시간 순서 (위에서 아래로 진행 · 화살표 = 호출되는 함수)", GP, GS)
y2, w2 = draw(y1 + 30, "Bixby — 시간 순서 (위에서 아래로 진행 · 화살표 = 호출되는 함수)", BP, BS, colw=280)
leg = ("<b>읽는 법</b><br>세로 점선 = 각 앱 · 기기 (시간은 위 → 아래)<br>"
       "<b>━━ 검정</b> = 함수 호출 · 요청 · <b>╌╌ 점선</b> = 응답<br>"
       "<font color='#ef6c00'><b>━━ 주황</b></font> = 오디오 · <font color='#ad1457'><b>━━ 자주</b></font> = 카메라 영상<br>"
       "상자 = 그 앱 안에서 일어나는 처리 · 회색 점선 틀 = 경우에 따라 일어나는 일<br>"
       "<i>Google 서버 · Samsung 서버 쪽은 추정 · 모두 코드 분석 결과 (실제 연결 확인 전)</i>")
W = max(w1, w2)
vertex(W + 20, 60, 420, 170, leg, BASE + "fillColor=#fafafa;strokeColor=#9e9e9e;")
H = y2

page = ('<diagram id="seq" name="시간 순서도">'
        f'<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
        f'fold="1" page="1" pageScale="1" pageWidth="{W + 460}" pageHeight="{H}" math="0" shadow="0">'
        '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram>")
src = open(PATH, encoding="utf-8").read()
src = re.sub(r'<diagram id="seq".*?</diagram>', "", src, flags=re.S)
m = re.search(r'<diagram id="core".*?</diagram>', src, flags=re.S)
src = src[:m.end()] + page + src[m.end():]
open(PATH, "w", encoding="utf-8").write(src)
print("pages:", src.count("<diagram "), "cells:", len(cells), "size", W, H)
