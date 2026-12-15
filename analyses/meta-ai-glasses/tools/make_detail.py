#!/usr/bin/env python3
"""Detail diagram: on-phone intent classifiers (RBC/FLLM/PLLM/NLU/STITO), audio-direct vs ASR-text inputs.
Usage: make_detail.py <outdir>   -> meta-ai-intent-detail.svg / .drawio"""
import sys, os
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rev as R
from rev import H as HL

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1680, 1180
FONT = "Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, sans-serif"
EV_TAG_COLOR = "#455a64"
STYLE = {
    "obs":  dict(fill="#e8f5e9", stroke="#2e7d32", dash=False),
    "inf":  dict(fill="#fff3e0", stroke="#ef6c00", dash=True),
    "unk":  dict(fill="#eeeeee", stroke="#757575", dash=True),
    "user": dict(fill="#e3f2fd", stroke="#1565c0", dash=False),
    "note": dict(fill="#fffde7", stroke="#f9a825", dash=False),
}
TITLE = "Meta AI 앱: 폰 안 의도 판별기(RBC·FLLM·PLLM·NLU·STITO) 호출 구조"
SUB = ("com.facebook.stella 303.0.0.32.161 · 정적 분석(실행 검증 전) · [E#]는 evidence.md · "
       "입력 종류별 구분: ① 오디오 그대로 / ② ASR 텍스트 · 처리 결과가 답으로 이어지는 갈래는 E 도면(⑪)에서 설명")

GROUPS = [
    ("g_audio", "① 오디오를 입력으로 받는 처리", 262, 80, 368, 820),
    ("g_text", "② ASR 텍스트를 입력으로 받는 판별기", 940, 80, 350, 656),
]

N = {}
def node(i, x, y, w, h, kind, title, body, tags="", new=0):
    N[i] = dict(id=i, x=x, y=y, w=w, h=h, kind=kind, title=title, body=body, tags=tags, new=R.norm(new))

# ---- input
node("A0", 30, 400, 210, 135, "user", "마이크 오디오",
     ["안경 마이크 소리가 Opus로 폰에 도착해 PCM으로 풀림. 아래 모든 처리의 출발점"], "E14")
# ---- audio-direct group (x=280, w=330)
node("VAD", 280, 120, 330, 120, "obs", "VAD · 끝점 판정",
     ["무음 길이와 신경망 점수로 말 시작과 끝을 판단(언어별 임계값). 확정 전 '추측성 끝점'이 나오면 시각 의도 선판단(⑧)이 시작됨"], "E3 E19 E20")
node("WAKE", 280, 254, 330, 118, "obs", "웨이크워드 재검증 (미니 ASR)",
     [HL("상시 감지가 아니라 세션마다 확인(없으면 종료). 응답 중 끼어들기 감지는 따로 돌고, 웨이크워드를 요구하는 건 일부 턴만", 3)], "E2 E11 E27 E28")
node("ASR", 280, 386, 330, 160, "obs", "로컬 ASR (오디오 → 텍스트)",
     ["ExecuTorch 모델이 받아쓰기. 컴패니언 처리가 켜진 언어(서버 설정 목록)이고 언어 리소스가 받아져 있을 때만 동작. 출력: 1등 후보, N-best, 중간 결과"], "E3 E19 E22 E24")
node("STITO", 280, 560, 330, 150, "obs", "STITO (온디바이스 오디오 LLM)",
     ["오디오 청크를 모델에 직접 넣어 받아쓰기·끝점·의도(툴 호출)를 한 번에 냄. 통화·메시지 중심, 일부 언어만. 못 쓰면 일반 ASR로 대체"], "E21 E23 E24")
node("SEND", 280, 724, 330, 166, "obs", "서버로 오디오 전송 (ServerAudioSink)",
     [HL("서버 중심 세션의 연결 허브가 원본 음성(Opus)을 서버로 스트리밍. 폰 ASR·판별과 병행하되 안경 통화·메시지 턴은 일시 중지. 컴패니언 처리가 꺼진 언어면 이 전송만 남음(추정)", 2),
      HL("웨이크워드 승인 전엔 보관(한도 초과 시 버림), 승인 후 몰아서 전송. 드롭 길이는 세션 내내 누적해 보정(E29)", 3)], "E23 E24 E29")
# ---- text hub
node("T0", 655, 430, 250, 150, "obs", "ASR 텍스트 합류점",
     ["폰 ASR 결과, 서버 ASR 결과, STITO 받아쓰기(추정)가 같은 처리기로 합류. 먼저 확정된 것을 쓰고 늦은 결과는 버림(추정)"], "E19 E22")
# ---- text group (x=960, w=310)
node("RBC", 960, 120, 310, 118, "obs", "RBC: 규칙 매칭",
     ["발화를 규칙 오토마톤으로 매칭해 의도 후보를 즉시 냄(가장 가벼움). 통화·타이머류 감지에도 쓰임. 일부 발화는 OOD로 돌리는 우회 정책 있음"], "E21")
node("FLLM", 960, 252, 310, 135, "obs", "FLLM: 안경용 LLM (폰에서 실행)",
     ["RBC와 병렬. 의도 프레임과 vision score(시각이 필요한 정도), 자연 호출 점수(웨이크워드 없이 건 말인지, 추정)를 함께 냄. 임계값으로 촬영 여부와 호출 인정 여부를 정함"], "E21 E25")
node("PLLM", 960, 401, 310, 150, "obs", "PLLM: 폰 LLM (통화·메시지)",
     ["통화·메시지 중재와 스마트 답장·연락처 선택 실행을 맡고 위치 공유·음성 메시지에도 쓰임. 투기적 패스 후 확정. primary 모드면 NLU 대신 이 프레임을 씀"], "E21 E25")
node("NLU", 960, 565, 310, 150, "obs", "온디바이스 NLU",
     ["RBC·FLLM이 통화·타이머류(TAR)로 판단하면 건너뛸 수 있음(통화는 PLLM·STITO에 위임). 아니면 발화 임베딩으로 의도(IN:)와 슬롯(SL:)을 뽑고 연락처 N-best로 보정"], "E21 E25")
# ---- merge / arbitration
node("M1", 1330, 110, 300, 250, "obs", "병합 · 덮어쓰기 규칙",
     ["의도 프레임의 출처는 규칙 / FLLM / 폰 LLM / STITO / NLU 중 하나",
      "FLLM과 NLU 결과가 다르면 NLU로 교체",
      "vision score가 높음·중간·낮음에 따라 의도를 바꾸거나 확인 플래그를 붙임(예: 리마인더 → 촬영해서 기억)",
      "PLLM·STITO가 primary면 그 프레임 우선, 프레임이 없으면 기존 NLU 또는 OOD",
      "타이머·메시지 슬롯 보정. 아무도 못 맞추면 OOD(범위 밖)"], "E13 E21")
node("M2", 1330, 382, 300, 132, "obs", "처리 주체 결정 (중재)",
     ["의도 프레임과 세션 모드(서버 중심 / 기기 중심)로 폰 로컬, 온디바이스 LLM, 서버, 안경 중 고름. 폰이 턴을 선점하면 서버 턴 폐기, 서버가 이미 응답 중이면 로컬 응답 폐기"], "E16 E23")
# ---- timing note
node("NOTE", 1330, 540, 255, 300, "note", "실행 순서와 로드 시점 (발화 1회)",
     ["① 세션 시작: 리소스가 받아져 있는지 확인 후 모델 로드(prefetch). 앱 시작 때 상시 로드가 아니고 세션 끝에 언로드",
      "② 말하는 중: VAD·로컬 ASR·STITO가 같은 오디오를 동시에 받음. STITO·PLLM·시각 의도는 부분 입력으로 투기적 패스를 먼저 돌림",
      "③ 최종 전사 후: RBC와 FLLM을 병렬로 시작 → 통화·타이머류가 아니면 NLU → 병합 → 처리 주체 결정",
      "④ 확정본이 투기적 결과를 대체. 모델 파일은 APK에 없고 언어별 리소스로 내려받음(E26)"], "E22 E25 E26", new=2)
# ---- results
# ---- server
node("S1", 650, 920, 970, 100, "inf", "서버 (Meta 클라우드)",
     ["받은 오디오를 서버 ASR로 받아쓰고 서버 모델이 응답을 만듦. 서버 ASR 결과는 폰에도 돌아옴. 폰이 거절당하거나(CFC rejection) 폰 판별이 실패하면 서버가 오디오 또는 전사로 이어받음(recovery). 서버 내부는 앱에서 안 보임(추정)"], "E19 E23 E24")

BIDIR = {"m2s"}
def mid(ids):  # center y of node
    n = N[ids]; return n["y"] + n["h"] / 2
E = []
def edge(eid, s, d, ex, en, wps=(), label="", kind="obs", lp=None):
    E.append((eid, s, d, ex, en, list(wps), label, kind, lp))

# input fan-out (trunk x=255)
for k, nid in enumerate(["VAD", "WAKE", "ASR", "STITO", "SEND"]):
    edge(f"in{k}", "A0", nid, ("r", .5), ("l", .5), [(255, mid("A0")), (255, mid(nid))], "", "obs")
# ASR/STITO -> text hub
edge("asr_t0", "ASR", "T0", ("r", .5), ("l", (mid("ASR") - N["T0"]["y"]) / N["T0"]["h"]), [], "", "obs")
edge("st_t0", "STITO", "T0", ("r", .5), ("l", .85), [(632, mid("STITO")), (632, N["T0"]["y"] + N["T0"]["h"] * .85)], "", "inf")
edge("sv_t0", "S1", "T0", ("t", (780 - 650) / 970), ("b", .5), [], "서버 ASR 결과(서버 중심 세션)", "obs", (780, 840))
# hub -> 4 classifiers (trunk x=922)
for nid in ["RBC", "FLLM", "PLLM", "NLU"]:
    edge(f"t0_{nid}", "T0", nid, ("r", .5), ("l", .5), [(922, mid("T0")), (922, mid(nid))], "", "obs")
# classifiers -> merge (bus x=1300)
for nid in ["RBC", "FLLM", "PLLM", "NLU"]:
    edge(f"{nid}_m1", nid, "M1", ("r", .5), ("l", .5), [(1300, mid(nid)), (1300, mid("M1"))], "", "obs")
# STITO frame directly (audio-in) -> merge, around below the text group
edge("st_m1", "STITO", "M1", ("r", .88), ("l", .5), [(630, 560 + 150 * .88), (630, 765), (1300, 765), (1300, mid("M1"))],
     "의도 프레임·툴콜 (오디오에서 직접)", "obs", (960, 779))
edge("m1m2", "M1", "M2", ("b", .5), ("t", .5), [], "", "obs")
# server links
edge("send_s1", "SEND", "S1", ("b", .5), ("l", .5), [(445, mid("S1"))], "원본 오디오(Opus)", "obs", (548, 964))
edge("m2s", "M2", "S1", ("b", (1605 - 1330) / 300), ("t", (1605 - 650) / 970), [], "서버 턴과 경쟁·위임", "obs", (1580, 902))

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

LEGEND = [("obs", "코드·스키마에서 존재를 직접 확인"), ("inf", "이름·구조에서 추정 (검증 전)"),
          ("unk", "분기 조건·설정 의존, 미확인"), ("user", "입력")]
LEG_X, LEG_Y = 30, 1050
NOTES = [
    "※ 정적 분석 결과이며 안경을 연결한 실제 호출은 관찰하지 않았습니다. 병렬 실행이 로그로 확인된 것은 RBC와 FLLM뿐이고, 나머지는 서버 설정(모드·언어)과 모델 리소스 준비 여부에 따라 일부만 실행됩니다.",
    "※ 이 런타임은 글래스 음성 호출 외에도 EMG 필기(손목 밴드), 오디오 전용 글래스, 타사 연동(passthrough) 입력을 같은 중재 코드로 처리합니다. 각 호출이 글래스 음성 시나리오에서 실제로 불리는지는 로그로 확인하기 전까지 추정입니다.",
]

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
            o.append(f'<text x="310" y="{1075+i*44+j*16}" font-size="11.5" fill="#b71c1c">{escape(ln)}</text>')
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
    cells.append(f'<mxCell id="caveat" value="{hx("<br>".join(escape(t) for t in NOTES))}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11.5;fontColor=#b71c1c;" vertex="1" parent="1"><mxGeometry x="310" y="1060" width="1560" height="90" as="geometry"/></mxCell>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="claude-code" version="24.0.0">'
            f'<diagram id="intent" name="의도 판별기 호출 구조"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

open(os.path.join(OUT, "meta-ai-intent-detail.svg"), "w", encoding="utf-8").write(build_svg())
open(os.path.join(OUT, "meta-ai-intent-detail.drawio"), "w", encoding="utf-8").write(build_drawio())
print("ok")
