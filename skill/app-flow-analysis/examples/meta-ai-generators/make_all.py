#!/usr/bin/env python3
"""Merge the three diagrams (A flow, B intent detail, C audio/barge-in) into one SVG + one drawio.

usage: python3 -I make_all.py <outdir>
The three source files must already exist in <outdir> (run make_diagram / make_detail / make_audio first).
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

OUT = sys.argv[1]
PARTS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, "parts")   # 개별 도면(.svg/.drawio)이 있는 폴더
SRC = {
    "B": "meta-ai-intent-detail",
    "C": "meta-ai-audio-bargein",
    "D": "meta-ai-session-lifetime",
    "E": "meta-ai-timeline",
    "F": "meta-ai-logcheck",
}
ORDER = "EBCDF"
SIZE = {"B": (2020, 1180), "C": (2020, 1320), "D": (2020, 1166), "E": (2040, 2500), "F": (2040, 1800)}  # re-read below to stay in sync
COL = {"B": "#6a1b9a", "C": "#00838f", "D": "#ad1457", "E": "#283593", "F": "#6d4c41"}
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"

MARGIN = 40
TITLE_H = 150
BANNER_H = 70
GAP = 40


def read_svg(key):
    s = open(os.path.join(PARTS, SRC[key] + ".svg"), encoding="utf-8").read()
    m = re.search(r'<svg [^>]*width="(\d+)" height="(\d+)"[^>]*>', s)
    SIZE[key] = (int(m.group(1)), int(m.group(2)))
    body = s[m.end():s.rindex("</svg>")]
    # marker ids must stay unique after merge
    body = body.replace('id="a_', f'id="{key}_a_').replace("url(#a_", f"url(#{key}_a_")
    return body


BODY = {k: read_svg(k) for k in SRC}
W = MARGIN * 2 + max(w for w, _ in SIZE.values())

Y = {}
y = TITLE_H
for k in ORDER:
    Y[k + "_banner"] = y
    Y[k] = y + BANNER_H + 10
    y = Y[k] + SIZE[k][1] + GAP
H = y

BANNER = {
    "B": ("B", "의도 판별기 상세 — E의 ⑧ '판별기 병렬 실행'을 확대",
          "오디오를 그대로 받는 처리와 ASR 텍스트를 받는 처리를 나눠, RBC·FLLM·PLLM·NLU·STITO가 어떻게 이어지는지 보여 줍니다."),
    "C": ("C", "입력 오디오 버퍼와 끼어들기(barge-in) — E의 ④~⑥·⑮~⑱을 확대",
          "① 안경→폰 오디오가 지나는 버퍼들  ② 응답 재생 중 끼어들기 흐름  ③ Vad4BargeInDetector 내부 구조"),
    "E": ("E", "시간 순서도 — 한 번의 호출을 처음부터 끝까지 (먼저 읽기 추천)",
          "호출·검증 → 오디오 입력 → 판별·촬영 → 처리·응답 → 끼어들기 → 후속·종료 순서로 A~D의 내용을 이어 주고, 오른쪽 막대로 시계·버퍼가 켜진 구간을 보여 줍니다"),
    "F": ("F", "안경이 생겼을 때의 확인 체크리스트 — 아직 못 찾은 것을 logcat으로 확인",
          "시나리오 S0~S10과 항목 Q1~Q17(각 항목에 E 도면 위치 표시): 지금까지 아는 것, 안경으로 해 볼 것, 볼 로그 문자열(앱 안에서 존재 확인), 읽는 법. 같은 내용이 logcat-checklist.md에도 있습니다"),
    "D": ("D", "세션 유지·종료·타임아웃 조건 — E의 ⑭·⑲~㉑·㉗을 확대",
          "폰이 거는 침묵 타이머, 안경이 세션을 쥐는 후속 질문 창·재생 유지·keep-alive 임대, 그 밖의 중단 조건. 값의 출처(서버값/못 찾음)를 구분해 표기"),
}
# marked regions in A (x, y, w, h) -> target section
MARKS = []

# ----------------------------------------------------------------- SVG
o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
o.append(f'<rect width="{W}" height="{H}" fill="#eceff1"/>')
o.append(f'<text x="{MARGIN}" y="56" font-size="30" font-weight="bold" fill="#212121">Meta AI 앱: 스마트 글래스 음성·비전 질문 처리 — 통합 도면</text>')
o.append(f'<text x="{MARGIN}" y="88" font-size="14" fill="#546e7a">com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · 변경 이력은 CHANGELOG.md · 노란 형광펜 = 바뀐 부분(진한 노랑 {R.REV_NAME[R.REV]}, 연한 노랑 {R.REV_NAME[R.PREV]}) · E를 먼저 읽고, ▶ 표시가 있는 박스는 B·C·D에서 확대</text>')
# index chips
cx = MARGIN
for k in ORDER:
    label = {"B": "B 의도 판별기 상세", "C": "C 입력 버퍼·끼어들기·VAD 구조", "D": "D 세션 유지·종료·타임아웃", "E": "E 시간 순서도(먼저 읽기)", "F": "F 안경 확인 체크리스트"}[k]
    wch = 34 + len(label) * 14
    o.append(f'<rect x="{cx}" y="104" width="{wch}" height="30" rx="15" fill="{COL[k]}"/>')
    o.append(f'<text x="{cx + wch/2}" y="124" font-size="14" font-weight="bold" fill="#fff" text-anchor="middle">{escape(label)}</text>')
    cx += wch + 14
for k in ORDER:
    bx, by = MARGIN, Y[k + "_banner"]
    letter, t1, t2 = BANNER[k]
    bw = W - 2 * MARGIN
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{BANNER_H}" rx="8" fill="{COL[k]}"/>')
    o.append(f'<circle cx="{bx + 38}" cy="{by + BANNER_H/2}" r="22" fill="#fff"/>')
    o.append(f'<text x="{bx + 38}" y="{by + BANNER_H/2 + 8}" font-size="24" font-weight="bold" fill="{COL[k]}" text-anchor="middle">{letter}</text>')
    o.append(f'<text x="{bx + 76}" y="{by + 30}" font-size="20" font-weight="bold" fill="#fff">{escape(t1)}</text>')
    o.append(f'<text x="{bx + 76}" y="{by + 54}" font-size="13.5" fill="#eceff1">{escape(t2)}</text>')
    sw, sh = SIZE[k]
    o.append(f'<rect x="{MARGIN - 2}" y="{Y[k] - 2}" width="{sw + 4}" height="{sh + 4}" fill="none" stroke="{COL[k]}" stroke-width="2"/>')
    o.append(f'<g transform="translate({MARGIN},{Y[k]})">{BODY[k]}</g>')
# marks on A
for tgt, x, yy, w, h, label in MARKS:
    ax, ay = MARGIN + x, Y["A"] + yy
    c = COL[tgt]
    o.append(f'<rect x="{ax - 4}" y="{ay - 4}" width="{w + 8}" height="{h + 8}" rx="10" fill="none" stroke="{c}" stroke-width="3.5" stroke-dasharray="10 5"/>')
    pw = 40 + len(label) * 11
    px, py = ax + w - pw + 4, ay - 18
    o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="26" rx="13" fill="{c}"/>')
    o.append(f'<text x="{px + pw/2}" y="{py + 18}" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle">{escape(label)}</text>')
o.append("</svg>")
open(os.path.join(OUT, "meta-ai-all-in-one.svg"), "w", encoding="utf-8").write("\n".join(o))

# ----------------------------------------------------------------- drawio
def shift_geo(geo, dx, dy):
    if geo is None:
        return
    if geo.get("x") is not None:
        geo.set("x", f'{float(geo.get("x")) + dx:g}')
    if geo.get("y") is not None:
        geo.set("y", f'{float(geo.get("y")) + dy:g}')
    for p in geo.iter("mxPoint"):
        if p.get("x") is not None:
            p.set("x", f'{float(p.get("x")) + dx:g}')
        if p.get("y") is not None:
            p.set("y", f'{float(p.get("y")) + dy:g}')


cells_out = []
ids = set()
for k in ORDER:
    root = ET.parse(os.path.join(PARTS, SRC[k] + ".drawio")).getroot()
    mg = root.findall("diagram")[0].find("mxGraphModel").find("root")
    for c in mg.findall("mxCell"):
        cid = c.get("id")
        if cid in ("0", "1"):
            continue
        c.set("id", f"{k}_{cid}")
        if c.get("parent") not in (None, "0", "1"):
            c.set("parent", f"{k}_{c.get('parent')}")
        for a in ("source", "target"):
            if c.get(a):
                c.set(a, f"{k}_{c.get(a)}")
        if c.get("parent") == "1":
            shift_geo(c.find("mxGeometry"), MARGIN, Y[k])
        cells_out.append(c)
        ids.add(c.get("id"))


def vertex(cid, value, style, x, y, w, h):
    c = ET.Element("mxCell", id=cid, value=value, style=style, vertex="1", parent="1")
    ET.SubElement(c, "mxGeometry", x=f"{x:g}", y=f"{y:g}", width=f"{w:g}", height=f"{h:g}", **{"as": "geometry"})
    return c


new_cells = []
new_cells.append(vertex("T_title", "<b>Meta AI 앱: 스마트 글래스 음성·비전 질문 처리 — 통합 도면</b>",
                        "text;html=1;align=left;verticalAlign=middle;fontSize=24;fontColor=#212121;", MARGIN, 20, 1400, 44))
new_cells.append(vertex("T_sub", f"com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · 변경 이력은 CHANGELOG.md · 노란 형광펜 = 바뀐 부분(진한 노랑 {R.REV_NAME[R.REV]}, 연한 노랑 {R.REV_NAME[R.PREV]}) · E를 먼저 읽고, ▶ 표시가 있는 박스는 B·C·D에서 확대",
                        "text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#546e7a;", MARGIN, 68, 1900, 24))
for k in ORDER:
    letter, t1, t2 = BANNER[k]
    val = f"<b>{letter}&nbsp;&nbsp;{escape(t1)}</b><br><font style=\"font-size:12px\">{escape(t2)}</font>"
    new_cells.append(vertex(f"BN_{k}", val,
                            f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor={COL[k]};strokeColor=none;fontColor=#ffffff;fontSize=17;align=left;spacingLeft=18;verticalAlign=middle;",
                            MARGIN, Y[k + "_banner"], W - 2 * MARGIN, BANNER_H))
for i, (tgt, x, yy, w, h, label) in enumerate(MARKS):
    c = COL[tgt]
    new_cells.append(vertex(f"MK_{tgt}", "",
                            f"rounded=1;arcSize=2;html=1;fillColor=none;strokeColor={c};strokeWidth=3;dashed=1;dashPattern=10 5;",
                            MARGIN + x - 4, Y["A"] + yy - 4, w + 8, h + 8))
    pw = 40 + len(label) * 11
    new_cells.append(vertex(f"MKL_{tgt}", f"<b>{escape(label)}</b>",
                            f"rounded=1;arcSize=50;html=1;fillColor={c};strokeColor=none;fontColor=#ffffff;fontSize=12;",
                            MARGIN + x + w - pw + 4, Y["A"] + yy - 18, pw, 26))

mx = ET.Element("mxfile", host="app.diagrams.net", agent="claude-code", version="24.0.0")
d1 = ET.SubElement(mx, "diagram", id="all", name="통합 도면 (E+B+C+D+F)")
model = ET.SubElement(d1, "mxGraphModel", dx="1200", dy="800", grid="1", gridSize="10", guides="1", tooltips="1",
                      connect="1", arrows="1", fold="1", page="1", pageScale="1", pageWidth=str(W), pageHeight=str(H),
                      math="0", shadow="0", background="#eceff1")
root = ET.SubElement(model, "root")
ET.SubElement(root, "mxCell", id="0")
ET.SubElement(root, "mxCell", id="1", parent="0")
for c in new_cells[:2 + len(ORDER)]:  # title, subtitle, banners first (behind)
    root.append(c)
for c in cells_out:
    root.append(c)
for c in new_cells[2 + len(ORDER):]:  # marks on top
    root.append(c)
ET.indent(mx)
ET.ElementTree(mx).write(os.path.join(OUT, "meta-ai-all-in-one.drawio"), encoding="utf-8", xml_declaration=True)
print("ok", W, H, {k: Y[k] for k in Y})
