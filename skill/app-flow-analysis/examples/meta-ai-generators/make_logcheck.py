#!/usr/bin/env python3
"""Glasses-day verification checklist: svg + drawio + logcat-checklist.md.
Usage: make_logcheck.py <outdir>"""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
import logcheck_data as D

OUT = sys.argv[1]
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"
NEWREV = 7
NEW9 = {"Q16", "Q17"}
NEW11 = {"Q18", "Q19", "Q20"}
W = 2040
TITLE = "Meta AI 앱: 안경이 생겼을 때의 확인 체크리스트 — 아직 못 찾은 것을 logcat으로 확인하는 방법"
SUB = ("com.facebook.stella 303.0.0.32.161 · 이 도면은 R7에서 신규(R10에서 'E 도면 위치' 열 추가) · 아래 로그 문자열은 앱 안에서 모두 존재를 확인한 것(실제 태그·로그 레벨은 미확인) · "
       "'분석에서 못 찾음'과 '서버에서 내려오는 값'을 나눠 적음")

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

COLS = [("질문", 260), ("지금까지 아는 것", 370), ("시나리오", 110), ("볼 로그 (앱 안의 형식 문자열)", 720), ("읽는 법", 400), ("E 도면 위치", 110)]
X0 = 30
LH = 15
colx = []
x = X0
for _, w in COLS:
    colx.append(x); x += w
TABLE_W = x - X0

def cell_lines(row):
    qid, q, known, sc, logs, how = row
    c0 = wrap(f"{qid}  {q}", COLS[0][1] - 20)
    c1 = wrap(known, COLS[1][1] - 20)
    c2 = wrap(sc, COLS[2][1] - 20)
    c3 = []
    for s in logs:
        ls = wrap(s, COLS[3][1] - 34)
        c3 += [("▸ " if i == 0 else "   ") + l for i, l in enumerate(ls)]
    c4 = wrap(how, COLS[4][1] - 20)
    c5 = wrap(D.BOX.get(qid, ""), COLS[5][1] - 20)
    return [c0, c1, c2, c3, c4, c5]

# ---- vertical layout
y = 76
SC_Y = y
sc_lines = []
for sid, name, desc in D.SCENARIOS:
    ls = wrap(f"{sid}  {name} — {desc}", TABLE_W - 28)
    sc_lines.append(ls)
SC_H = 34 + sum(len(l) for l in sc_lines) * LH + 12
y += SC_H + 16
SET_Y = y
set_lines = list(D.SETUP)
cav_lines = []
for c in D.CAVEATS:
    cav_lines.append(wrap("※ " + c, TABLE_W - 28))
SET_H = 34 + len(set_lines) * LH + 10 + sum(len(l) for l in cav_lines) * LH + 12
y += SET_H + 16
HEAD_Y = y
HEAD_H = 30
y += HEAD_H
ROWPOS = []
for ri, row in enumerate(D.ROWS):
    cl = cell_lines(row)
    h = max(len(c) for c in cl) * LH + 16
    ROWPOS.append((y, h, cl))
    y += h
TABLE_END = y
H = TABLE_END + 40

def svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">']
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<text x="30" y="30" font-size="20" font-weight="bold" fill="#212121">{escape(TITLE)}</text>')
    o.append(f'<text x="30" y="52" font-size="12" fill="#555">{escape(SUB)}</text>')
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f'형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})'), (R.PREV, f'연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}')])):
        bx = 1330 + k * 330
        o.append(f'<rect x="{bx}" y="14" width="30" height="16" rx="3" fill="{R.FILL[rv]}" stroke="#f9a825"/>')
        o.append(f'<text x="{bx+38}" y="26" font-size="11.5" fill="#333">{escape(lab)}</text>')
    # scenarios
    o.append(f'<rect x="{X0}" y="{SC_Y}" width="{TABLE_W}" height="{SC_H}" rx="8" fill="#f3f6f8" stroke="#b0bec5"/>')
    o.append(f'<rect x="{X0+10}" y="{SC_Y+8}" width="250" height="20" rx="3" fill="{R.FILL[NEWREV]}"/>')
    o.append(f'<text x="{X0+14}" y="{SC_Y+23}" font-size="13" font-weight="bold" fill="#212121">안경으로 해 볼 시나리오 (S0~S9)</text>')
    yy = SC_Y + 46
    for ls in sc_lines:
        for ln in ls:
            o.append(f'<text x="{X0+14}" y="{yy}" font-size="11.5" fill="#263238">{escape(ln)}</text>'); yy += LH
    # setup
    o.append(f'<rect x="{X0}" y="{SET_Y}" width="{TABLE_W}" height="{SET_H}" rx="8" fill="#fafafa" stroke="#b0bec5"/>')
    o.append(f'<rect x="{X0+10}" y="{SET_Y+8}" width="250" height="20" rx="3" fill="{R.FILL[NEWREV]}"/>')
    o.append(f'<text x="{X0+14}" y="{SET_Y+23}" font-size="13" font-weight="bold" fill="#212121">로그 보는 방법과 주의</text>')
    yy = SET_Y + 46
    for s in set_lines:
        o.append(f'<text x="{X0+14}" y="{yy}" font-size="11.5" fill="#1b5e20" font-family="Menlo, Consolas, monospace">{escape(s)}</text>'); yy += LH
    yy += 10
    for ls in cav_lines:
        for ln in ls:
            o.append(f'<text x="{X0+14}" y="{yy}" font-size="11.5" fill="#b71c1c">{escape(ln)}</text>'); yy += LH
    # table header
    for (name, w), cx in zip(COLS, colx):
        o.append(f'<rect x="{cx}" y="{HEAD_Y}" width="{w}" height="{HEAD_H}" fill="#37474f" stroke="#ffffff"/>')
        o.append(f'<text x="{cx+10}" y="{HEAD_Y+20}" font-size="13" font-weight="bold" fill="#ffffff">{escape(name)}</text>')
    for ri, (ry, rh, cl) in enumerate(ROWPOS):
        fill = "#f7fbf7" if ri % 2 == 0 else "#ffffff"
        for ci, ((name, w), cx) in enumerate(zip(COLS, colx)):
            o.append(f'<rect x="{cx}" y="{ry}" width="{w}" height="{rh}" fill="{fill}" stroke="#cfd8dc"/>')
            yy = ry + 20
            for li, ln in enumerate(cl[ci]):
                if ci == 0:
                    if li == 0:
                        pass
                    tw = min(sum(cw(c) * 1.08 for c in ln) + 8, w - 12)
                    o.append(f'<rect x="{cx+7}" y="{yy-13}" width="{tw:.0f}" height="17" rx="3" fill="{R.FILL[11 if D.ROWS[ri][0] in NEW11 else (9 if D.ROWS[ri][0] in NEW9 else NEWREV)]}"/>')
                    o.append(f'<text x="{cx+10}" y="{yy}" font-size="12" font-weight="bold" fill="#212121">{escape(ln)}</text>')
                elif ci == 3:
                    o.append(f'<text x="{cx+10}" y="{yy}" font-size="11" fill="#1b5e20" font-family="Menlo, Consolas, monospace">{escape(ln)}</text>')
                elif ci == 5:
                    o.append(f'<rect x="{cx+7}" y="{yy-13}" width="{min(sum(cw(c) * 1.3 for c in ln) + 8, w - 12):.0f}" height="17" rx="3" fill="{R.FILL[10]}"/>')
                    o.append(f'<text x="{cx+10}" y="{yy}" font-size="13" font-weight="bold" fill="#212121">{escape(ln)}</text>')
                else:
                    o.append(f'<text x="{cx+10}" y="{yy}" font-size="11.5" fill="#263238">{escape(ln)}</text>')
                yy += LH
    o.append('</svg>')
    return "\n".join(o)

def hx(s):
    return escape(s, {'"': "&quot;"})

def drawio():
    cells = []
    def vert(cid, value, style, x, y, w, h):
        cells.append(f'<mxCell id="{cid}" value="{hx(value)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    vert("title", "<b>" + escape(TITLE) + "</b>", "text;html=1;align=left;verticalAlign=middle;fontSize=20;", 30, 8, 1900, 30)
    vert("sub", SUB, "text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#555555;", 30, 40, 1980, 22)
    for k, (rv, lab) in enumerate(R.legend([(R.REV, f"형광펜 진한 노랑: 이번 수정 {R.REV_NAME[R.REV]} ({R.REV_DATE[R.REV]})"), (R.PREV, f"연한 노랑: 직전 수정 {R.REV_NAME[R.PREV]}")])):
        bx = 1330 + k * 330
        vert(f"hlsw{k}", "", f"rounded=1;arcSize=15;html=1;fillColor={R.FILL[rv]};strokeColor=#f9a825;", bx, 14, 30, 16)
        vert(f"hllb{k}", lab, "text;html=1;align=left;verticalAlign=middle;fontSize=11.5;", bx + 38, 11, 290, 22)
    hl = f"background-color:{R.FILL[NEWREV]};"
    hl9 = f"background-color:{R.FILL[9]};"
    hl11 = f"background-color:{R.FILL[11]};"
    sc_html = f'<span style="{hl}"><b>안경으로 해 볼 시나리오 (S0~S9)</b></span><br>' + "<br>".join(escape(f"{sid}  {name} — {desc}") for sid, name, desc in D.SCENARIOS)
    vert("scen", sc_html, "rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#f3f6f8;strokeColor=#b0bec5;align=left;verticalAlign=top;spacingLeft=10;spacingTop=6;fontSize=11.5;", X0, SC_Y, TABLE_W, SC_H)
    set_html = (f'<span style="{hl}"><b>로그 보는 방법과 주의</b></span><br><font color="#1b5e20" face="Courier New">' + "<br>".join(escape(s) for s in D.SETUP)
                + '</font><br><br><font color="#b71c1c">' + "<br>".join(escape("※ " + c) for c in D.CAVEATS) + "</font>")
    vert("setup", set_html, "rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor=#fafafa;strokeColor=#b0bec5;align=left;verticalAlign=top;spacingLeft=10;spacingTop=6;fontSize=11.5;", X0, SET_Y, TABLE_W, SET_H)
    for ci, ((name, w), cx) in enumerate(zip(COLS, colx)):
        vert(f"th{ci}", "<b>" + escape(name) + "</b>", "rounded=0;html=1;fillColor=#37474f;strokeColor=#ffffff;fontColor=#ffffff;fontSize=13;align=left;spacingLeft=10;", cx, HEAD_Y, w, HEAD_H)
    for ri, (row, (ry, rh, cl)) in enumerate(zip(D.ROWS, ROWPOS)):
        qid, q, known, sc, logs, how = row
        fill = "#f7fbf7" if ri % 2 == 0 else "#ffffff"
        base = f"rounded=0;html=1;whiteSpace=wrap;fillColor={fill};strokeColor=#cfd8dc;align=left;verticalAlign=top;spacingLeft=8;spacingRight=8;spacingTop=4;fontSize=11.5;"
        vert(f"r{ri}c0", f'<span style="{hl11 if qid in NEW11 else (hl9 if qid in NEW9 else hl)}"><b>{escape(qid + "  " + q)}</b></span>', base, colx[0], ry, COLS[0][1], rh)
        vert(f"r{ri}c1", known, base, colx[1], ry, COLS[1][1], rh)
        vert(f"r{ri}c2", sc, base, colx[2], ry, COLS[2][1], rh)
        vert(f"r{ri}c3", "<br>".join("▸ " + escape(s) for s in logs), base.replace("fontSize=11.5;", "fontSize=11;fontColor=#1b5e20;fontFamily=Courier New;"), colx[3], ry, COLS[3][1], rh)
        vert(f"r{ri}c4", how, base, colx[4], ry, COLS[4][1], rh)
        vert(f"r{ri}c5", f'<span style="background-color:{R.FILL[10]};"><b>{escape(D.BOX.get(qid, ""))}</b></span>', base, colx[5], ry, COLS[5][1], rh)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="logcheck" name="확인 체크리스트"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

def md():
    o = ["# 안경이 생겼을 때의 확인 체크리스트 (logcat)", "",
         "정적 분석에서 '분석에서 못 찾음'으로 남은 것과 '서버에서 내려오는 값'을 안경으로 직접 확인하기 위한 목록입니다. 아래 로그 문자열은 앱 안에서 모두 존재를 확인했습니다(실제 logcat 태그·로그 레벨은 미확인).", "",
         "## 준비", "", "```"] + D.SETUP + ["```", ""] + ["- " + c for c in D.CAVEATS] + ["", "## 시나리오", "", "| ID | 이름 | 할 일 |", "|---|---|---|"]
    for sid, name, desc in D.SCENARIOS:
        o.append(f"| {sid} | {name} | {desc} |")
    o += ["", "## 항목별 확인", ""]
    for qid, q, known, sc, logs, how in D.ROWS:
        o += [f"### {qid}. {q}", "", f"- 지금까지 아는 것: {known}", f"- 시나리오: {sc}", "- 볼 로그:"]
        o += [f"  - `{s}`" for s in logs]
        o += [f"- 읽는 법: {how}", "- 결과: (여기에 기록)", ""]
    return "\n".join(o)

open(os.path.join(OUT, "meta-ai-logcheck.svg"), "w", encoding="utf-8").write(svg())
open(os.path.join(OUT, "meta-ai-logcheck.drawio"), "w", encoding="utf-8").write(drawio())
open(os.path.join(os.path.dirname(OUT) if os.path.basename(os.path.normpath(OUT)) == "parts" else OUT, "logcat-checklist.md"), "w", encoding="utf-8").write(md())
print("ok", W, H)
