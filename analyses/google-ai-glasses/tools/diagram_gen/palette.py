"""One colour per concept, shared by every page."""
BASE = "rounded=1;whiteSpace=wrap;html=1;arcSize=6;fontSize=11;align=left;verticalAlign=top;spacingLeft=6;spacingTop=4;spacingRight=4;"

# concept -> (light fill, stroke)
C = {
    "glasses": ("#f3eef8", "#7e57c2"),   # AI 안경 (하드웨어·펌웨어)
    "core":    ("#fff8e1", "#b8860b"),   # Glasses Core (Google 플랫폼 앱)
    "google":  ("#e8f0fe", "#1a73e8"),   # GSA / Gemini
    "samsung": ("#e6f4ea", "#2e7d32"),   # bixby.wakeup / bixby.agent / ARManager
    "link":    ("#ffffff", "#757575"),   # 프로토콜 / 링크
    "server":  ("#ffffff", "#757575"),   # 서버
    "policy":  ("#ffffff", "#c62828"),   # 정책 · 제약
    "note":    ("#fafafa", "#9e9e9e"),   # 설명 · 패널
}


def S(concept, extra=""):
    f, s = C[concept]
    return BASE + f"fillColor={f};strokeColor={s};strokeWidth=2;" + extra


S_GLASSES = S("glasses")
S_CORE = S("core")
S_CORE_KEY = S("core", "strokeWidth=3;")          # 강조 (모델·라우터)
S_GOOGLE = S("google")
S_GOOGLE_KEY = S("google", "strokeWidth=3;")
S_SAMSUNG = S("samsung")
S_SAMSUNG_KEY = S("samsung", "strokeWidth=3;")
S_SAMSUNG_INF = S("samsung", "dashed=1;")
S_LINKS = BASE + "fillColor=#ffffff;strokeColor=#757575;dashed=1;"
S_SERVER = BASE + "fillColor=#ffffff;strokeColor=#757575;dashed=1;"
S_POLICYS = BASE + "fillColor=#ffffff;strokeColor=#c62828;strokeWidth=2;"
S_NOTES = BASE + "fillColor=#fafafa;strokeColor=#9e9e9e;"
S_GHOSTS = BASE + "fillColor=#f5f5f5;strokeColor=#9e9e9e;dashed=1;fontColor=#616161;"

EB = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;fontSize=10;labelBackgroundColor=#ffffff;endArrow=block;endFill=1;"
E_CTRL_ = EB + "strokeColor=#424242;strokeWidth=1.5;"
E_AUDIO_ = EB + "strokeColor=#ef6c00;strokeWidth=3.5;fontColor=#e65100;"   # 오디오
E_VIDEO_ = EB + "strokeColor=#ad1457;strokeWidth=3.5;fontColor=#ad1457;"   # 카메라 영상
E_FILE_ = EB + "strokeColor=#6d4c41;strokeWidth=3;fontColor=#6d4c41;"      # 파일
E_GHOST_ = EB + "strokeColor=#9e9e9e;strokeWidth=1.5;dashed=1;dashPattern=2 4;fontColor=#757575;"
E_NOTE_ = EB + "strokeColor=#9e9e9e;strokeWidth=1;dashed=1;endArrow=none;"

HEADER_FILL = "#424242"


def lane_colors(name):
    n = name.replace("\n", " ")
    if "Samsung" in n:
        k = "samsung"
    elif "서버" in n:
        k = "server"
    elif "링크" in n or "프로토콜" in n:
        k = "link"
    elif "Glasses Core" in n:
        k = "core"
    elif "Google" in n or "GSA" in n:
        k = "google"
    elif "Glasses" in n or "안경" in n:
        k = "glasses"
    else:
        k = "note"
    f, s = C[k]
    if k in ("link", "server", "note"):
        f = "#f5f5f5"
    return f, s


LEGEND = ("상자 색 = 주체: <font color='#7e57c2'><b>■</b></font> 안경 · <font color='#b8860b'><b>■</b></font> Glasses Core · "
          "<font color='#1a73e8'><b>■</b></font> Google 앱 · <font color='#2e7d32'><b>■</b></font> Samsung 앱 · "
          "<font color='#757575'><b>□</b></font> 서버/프로토콜(점선) · <font color='#c62828'><b>□</b></font> 정책·제약 · 굵은 테두리 = 핵심 처리/모델\n"
          "선 색 = 데이터: <font color='#ef6c00'><b>━━</b></font> 오디오 · <font color='#ad1457'><b>━━</b></font> 카메라 영상 · "
          "<font color='#6d4c41'><b>━━</b></font> 파일 · <b>━━</b> 제어 · <b>╍╍</b> 추정 · <font color='#9e9e9e'><b>┈┈</b></font> 보조/미사용")
