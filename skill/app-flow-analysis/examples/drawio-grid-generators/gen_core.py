#!/usr/bin/env python3
"""Core page: Gemini + Bixby voice path, audio output paths, AI camera — key facts only."""
import re
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from palette import *  # noqa
from core_texts import T  # per-box texts (GSA / Bixby agent filled from analysis)

PATH = sys.argv[1]
cells = []
_id = [0]


def nid():
    _id[0] += 1
    return f"k{_id[0]}"


def esc(s):
    return escape(s, {'"': "&quot;"})


def html(title, body="", ref=""):
    t = f"<b>{title}</b>"
    if body:
        t += "<br>" + body.replace("\n", "<br>")
    if ref:
        t += f"<br><font color='#757575' style='font-size:9px'>{ref}</font>"
    return t


def box(x, y, w, h, value, style):
    i = nid()
    cells.append(f'<mxCell id="{i}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def edge(src, dst, label="", style="", pts=None):
    i = nid()
    geo = '<mxGeometry relative="1" as="geometry"/>'
    if pts:
        arr = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
        geo = f'<mxGeometry relative="1" as="geometry"><Array as="points">{arr}</Array></mxGeometry>'
    cells.append(f'<mxCell id="{i}" value="{esc(label)}" style="{style}" edge="1" parent="1" source="{src}" target="{dst}">{geo}</mxCell>')
    return i


def B(key, x, y, w, h, style):
    t = T[key]
    return box(x, y, w, h, html(*t), style)


D = "dashed=1;dashPattern=6 4;"
BOTH = "startArrow=block;startFill=1;"
J = "jumpStyle=arc;jumpSize=10;"
L, R, T_, Bt = "exitX=0;exitY=0.5;", "exitX=1;exitY=0.5;", "exitX=0.5;exitY=0;", "exitX=0.5;exitY=1;"

LX, LW = 10, 150
COL0, COLW, NW = 170, 400, 375
NCOL = 6
WIDTH = COL0 + COLW * NCOL + 20


def cx(c):
    return COL0 + c * COLW + 12


# lanes (y, h)
LANES = [
    ("AI 안경", "glasses", 100, 150),
    ("무선 연결\n(블루투스 · Wi-Fi)", "link", 250, 70),
    ("폰: Glasses Core\n(안경 연결 담당\nGoogle 앱)", "core", 320, 290),
    ("폰: Google 앱\n(Gemini)", "google", 610, 170),
    ("폰: Samsung 앱\n(Bixby ·\nARManager)", "samsung", 780, 290),
]
Y = {k: (y, h) for _, k, y, h in LANES}

box(10, 8, WIDTH, 44,
    "<b style='font-size:20px'>AI 안경 — Gemini · Bixby가 호출되어 답하기까지 (호출 → 마이크 → 처리 → 답변 소리 · 카메라)</b>"
    "<span style='font-size:11px'>   Glasses Core 300403276 · GSA 17.84.12 · bixby.wakeup 4.1.50.0 · bixby.agent 4.1.30.2 · ARManager · 정적분석 2026-12-15</span>",
    "text;html=1;align=left;verticalAlign=middle;spacingLeft=4;")
for name, k, y, h in LANES:
    f, s = C[k]
    if k in ("link", "server"):
        f = "#f5f5f5"
    box(LX + LW, y, WIDTH - LW, h, "", f"rounded=0;html=1;fillColor={f};strokeColor={s};opacity=35;")
    box(LX, y, LW, h, "<b>" + name.replace("\n", "<br>") + "</b>",
        f"rounded=0;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=12;align=center;verticalAlign=middle;")
PH = ["① 호출 · 어시스턴트 배정", "② 대화 시작", "③ 마이크 오디오 받기", "④ 오디오 정리 · 답변 만들기", "⑤ 답변 소리 내보내기", "⑥ 카메라 (AI가 보면서 대답)"]
for c, p in enumerate(PH):
    box(COL0 + c * COLW + 4, 60, COLW - 8, 34, f"<b>{p}</b>",
        f"rounded=1;html=1;fillColor={HEADER_FILL};fontColor=#ffffff;strokeColor=none;fontSize=13;align=center;verticalAlign=middle;")

gy, gh = Y["glasses"]; ly, lh = Y["link"]; cy_, ch = Y["core"]; oy, oh = Y["google"]; sy, sh = Y["samsung"]
G = (gy + 10, gh - 20); Lk = (ly + 8, lh - 16)
C1 = (cy_ + 10, 130); C2 = (cy_ + 150, 130)
O = (oy + 10, oh - 20)
S1 = (sy + 10, 130); S2 = (sy + 150, 130)

# ---- glasses ----
g_trig = B("g_trig", cx(0), *G[:1], NW, G[1], S_GLASSES)
g_mic = B("g_mic", cx(2), *G[:1], NW, G[1], S_GLASSES)
g_out = B("g_out", cx(4), *G[:1], NW, G[1], S_GLASSES)
g_cam = B("g_cam", cx(5), *G[:1], NW, G[1], S_GLASSES)
# ---- link ----
l_evt = B("l_evt", cx(0), *Lk[:1], NW, Lk[1], S_LINKS)
l_aud = B("l_aud", cx(2), *Lk[:1], NW, Lk[1], S_LINKS)
l_out = B("l_out", cx(4), *Lk[:1], NW, Lk[1], S_LINKS)
l_cam = B("l_cam", cx(5), *Lk[:1], NW, Lk[1], S_LINKS)
# ---- glasses core ----
c_router = B("c_router", cx(0), C1[0], NW, C1[1], S_CORE_KEY)
c_cfg = B("c_cfg", cx(0), C2[0], NW, C2[1], S_CORE)
c_gem = B("c_gem", cx(1), C1[0], NW, C1[1], S_CORE)
c_bix = B("c_bix", cx(1), C2[0], NW, C2[1], S_CORE)
c_buf = B("c_buf", cx(2), C1[0], NW, C1[1], S_CORE_KEY)
c_pol = B("c_pol", cx(2), C2[0], NW, C2[1], S_POLICYS)
c_goo = B("c_goo", cx(3), C1[0], NW, C1[1], S_CORE_KEY)
c_ven = B("c_ven", cx(3), C2[0], NW, C2[1], S_CORE)
c_out = B("c_out", cx(4), C1[0], NW, C2[0] + C2[1] - C1[0], S_CORE)
c_cam = B("c_cam", cx(5), C1[0], NW, C2[0] + C2[1] - C1[0], S_CORE)
# ---- google ----
o_ep = B("o_ep", cx(1), O[0], NW, O[1], S_GOOGLE)
o_eng = B("o_eng", cx(3), O[0], NW, O[1], S_GOOGLE_KEY)
o_tts = B("o_tts", cx(4), O[0], NW, O[1], S_GOOGLE)
o_cam = B("o_cam", cx(5), O[0], NW, O[1], S_GOOGLE)
# ---- samsung ----
s_arm = B("s_arm", cx(0), S1[0], NW, S1[1], S_SAMSUNG)
s_wk = B("s_wk", cx(1), S1[0], NW, S1[1], S_SAMSUNG)
s_aud = B("s_aud", cx(2), S1[0], NW, S1[1], S_SAMSUNG)
s_dss = B("s_dss", cx(2), S2[0], NW, S2[1], S_SAMSUNG_KEY)
s_ag = B("s_ag", cx(3), S1[0], NW, S1[1], S_SAMSUNG_KEY)
s_agin = B("s_agin", cx(3), S2[0], NW, S2[1], S_SAMSUNG)
s_tts = B("s_tts", cx(4), S1[0], NW, S1[1], S_SAMSUNG)
s_cam = B("s_cam", cx(5), S1[0], NW, S1[1], S_SAMSUNG)
# ---- servers ----
v_goo = B("v_goo", cx(2), O[0] + 30, NW, 90, S_SERVER)
v_sam = B("v_sam", cx(4), S2[0], NW, S2[1], S_SERVER)

# ---- edges ----
edge(g_trig, l_evt, "", E_CTRL_)
edge(l_evt, c_router, "", E_CTRL_)
edge(s_arm, c_cfg, "기본 어시스턴트\n선택값", E_CTRL_ + "exitX=0.5;exitY=0;entryX=0.5;entryY=1;")
edge(c_cfg, c_router, "", E_CTRL_)
edge(c_router, c_gem, "Gemini", E_CTRL_)
edge(c_router, c_bix, "Bixby", E_CTRL_ + "exitX=1;exitY=0.8;entryX=0;entryY=0.3;")
edge(c_gem, o_ep, "대화 시작 요청", E_CTRL_ + J + "exitX=0;exitY=0.85;entryX=0;entryY=0.5;", [(cx(1) - 6, C1[0] + 110), (cx(1) - 6, O[0] + 75)])
edge(c_bix, s_wk, "대화 시작 알림\n+ 녹음 오디오", E_CTRL_ + J + "exitX=1;exitY=0.85;entryX=1;entryY=0.3;", [(cx(2) - 6, C2[0] + 110), (cx(2) - 6, S1[0] + 39)])
edge(g_mic, l_aud, "", E_AUDIO_)
edge(l_aud, c_buf, "", E_AUDIO_)
edge(c_buf, c_goo, "", E_AUDIO_)
edge(c_buf, c_ven, "", E_AUDIO_ + "exitX=1;exitY=0.8;entryX=0;entryY=0.3;")
edge(c_goo, o_eng, "정리된 1채널 오디오", E_AUDIO_ + J + "exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
edge(c_ven, s_aud, "4채널 원본 오디오", E_AUDIO_ + J + "exitX=0;exitY=0.85;entryX=1;entryY=0.3;", [(cx(3) - 6, C2[0] + 110), (cx(3) - 6, S1[0] + 39)])
edge(s_aud, s_dss, "", E_AUDIO_ + BOTH)
edge(s_aud, s_ag, "Bixby 본체 실행", E_CTRL_ + J)
edge(s_dss, s_agin, "목소리만 남긴\n1채널 오디오", E_AUDIO_)
edge(o_eng, v_goo, "실시간 전송", E_AUDIO_ + D + BOTH + "exitX=0;exitY=0.6;entryX=1;entryY=0.5;")
edge(s_ag, v_sam, "실시간 전송", E_AUDIO_ + D + BOTH + "exitX=1;exitY=0.8;entryX=0;entryY=0.3;")
edge(o_eng, o_tts, "응답", E_CTRL_)
edge(s_ag, s_tts, "응답", E_CTRL_ + "exitX=1;exitY=0.3;entryX=0;entryY=0.3;")
edge(o_tts, l_out, "① 블루투스 오디오", E_AUDIO_ + J + "exitX=1;exitY=0.25;entryX=1;entryY=0.5;", [(cx(5) - 6, O[0] + 37), (cx(5) - 6, ly + lh // 2)])
edge(c_out, l_out, "②③④ 데이터 통신", E_AUDIO_ + "exitX=0.8;exitY=0;entryX=0.8;entryY=1;")
edge(l_out, g_out, "", E_AUDIO_)
edge(o_cam, c_cam, "카메라 열기 요청", E_CTRL_ + "exitX=0.3;exitY=0;entryX=0.3;entryY=1;")
edge(c_cam, l_cam, "", E_CTRL_ + "exitX=0.3;exitY=0;entryX=0.3;entryY=1;")
edge(l_cam, g_cam, "", E_CTRL_ + "exitX=0.3;exitY=0;entryX=0.3;entryY=1;")
edge(g_cam, l_cam, "영상", E_VIDEO_ + "exitX=0.7;exitY=1;entryX=0.7;entryY=0;")
edge(l_cam, c_cam, "", E_VIDEO_ + "exitX=0.7;exitY=1;entryX=0.7;entryY=0;")
edge(c_cam, o_cam, "영상 프레임", E_VIDEO_ + J + "exitX=0.75;exitY=1;entryX=0.75;entryY=0;")

# ---- bottom panels ----
PY = sy + sh + 20
W3 = (WIDTH - COL0) // 3 - 10
B("p_pipe", COL0, PY, W3 * 2 + 15, 330, S_NOTES)
B("p_diff", COL0 + 2 * (W3 + 15), PY, W3, 330, S_NOTES)
PY2 = PY + 330 + 15
B("p_vd", COL0, PY2, W3, 560, S_NOTES)
B("p_open", COL0 + (W3 + 15), PY2, W3, 560, S_NOTES)
box(COL0 + 2 * (W3 + 15), PY2, W3, 560, html("색 · 선 읽는 법", LEGEND.replace("\n", "<br>")), S_NOTES)
HEIGHT = PY2 + 560 + 20

page = ('<diagram id="core" name="핵심 구조도">'
        f'<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
        f'fold="1" page="1" pageScale="1" pageWidth="{WIDTH + 20}" pageHeight="{HEIGHT}" math="0" shadow="0">'
        '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram>")
src = open(PATH, encoding="utf-8").read()
src = re.sub(r'<diagram id="core".*?</diagram>', "", src, flags=re.S)
src = re.sub(r'<diagram id="all".*?</diagram>', "", src, flags=re.S)
src = re.sub(r'(<mxfile[^>]*>)', lambda m: m.group(1) + page, src, count=1)
open(PATH, "w", encoding="utf-8").write(src)
print("pages:", src.count("<diagram "), "cells:", len(cells), "size", WIDTH, HEIGHT)
