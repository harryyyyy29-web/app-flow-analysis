#!/usr/bin/env python3
"""Glossary page: abbreviations and terms used in the diagrams."""
import re
import sys
from xml.sax.saxutils import escape

PATH = sys.argv[1]
TERMS = [
    ("앱 · 구성요소", [
        ("Glasses Core", "Google이 만든 '안경 연결 담당' 폰 앱. 안경과 통신하고, 호출을 받아 Gemini/Bixby로 나눠주고, 마이크·카메라를 중계"),
        ("Google 앱 (GSA)", "Google Search App. 폰의 Google 앱이며 Gemini 대화 엔진이 이 안에 있음"),
        ("Gemini / Gemini Live", "Google의 AI 어시스턴트 / 실시간 음성 대화 모드"),
        ("bixby.wakeup", "Samsung 앱. 'Hi Bixby' 호출을 받고, 폰에서 호출어·목소리를 재확인하고, 오디오를 준비"),
        ("bixby.agent", "Samsung Bixby 본체 앱. 음성 인식·이해·답변을 서버와 함께 처리"),
        ("ARManager (글라스)", "Samsung의 안경용 설정 앱. 기본 어시스턴트 선택, 착용자 음성 분리, 사진 촬영·보정 담당"),
        ("TinyGemma", "폰 안에서 도는 작은 AI 모델. '볼륨 올려' 같은 간단 명령을 인터넷 없이 알아들음"),
        ("SeaNet", "Glasses Core의 잡음 제거 모델. 마이크 4개 소리 → 깨끗한 1채널 (Gemini용)"),
        ("DSS", "착용자 음성 분리 모델 (ARManager). 주변 사람 말소리를 빼고 착용자 목소리만 남김 (Bixby용)"),
        ("빔포머", "여러 마이크의 소리 차이로 특정 방향(입 쪽) 소리만 키우는 처리"),
        ("가상 기기 (Virtual Device)", "안경을 폰의 '두 번째 기기'로 등록하는 안드로이드 기능. 안경 화면·소리·카메라를 앱이 쓸 수 있게 함"),
    ]),
    ("통신 · 블루투스", [
        ("gRPC", "기기끼리 메시지를 주고받는 형식. 안경이 '서버', 폰이 '클라이언트'로 동작"),
        ("블루투스 데이터 채널", "파일 전송처럼 데이터를 보내는 블루투스 통로 (RFCOMM, L2CAP 등). gRPC가 이 위로 다님"),
        ("A2DP", "음악용 블루투스 오디오 규격. 음질 좋음, 출력만 가능, 약간의 지연"),
        ("HFP", "통화용 블루투스 오디오 규격. 마이크+스피커 동시, 지연 짧음, 사람 목소리용 음질"),
        ("SCO", "HFP가 실제 소리를 실어 나르는 음성 전용 연결. 'HFP로 재생' = 'SCO 연결로 재생'"),
        ("LE Audio", "신형 저전력 블루투스 오디오 규격. 음악과 마이크를 동시에 좋은 음질로"),
        ("통화 장치", "안드로이드가 '통화 소리를 어디로 보낼지' 정해둔 기기. 음악 출력과 별도로 관리됨"),
    ]),
    ("오디오 · 영상", [
        ("호출어 / 핫워드", "'Hey Google', 'Hi Bixby' 같은 부르는 말"),
        ("프리롤", "호출어 직전 1.6~2초 녹음. 말의 앞부분이 잘리지 않도록 함께 보냄"),
        ("HotwordBuffer", "Glasses Core 안에서 프리롤과 실시간 소리를 한 줄로 이어 붙여 잠시 보관하는 곳"),
        ("지터 버퍼", "무선으로 들쑥날쑥 도착하는 소리를 잠깐(0.16초) 모았다가 고르게 내보내는 버퍼"),
        ("Opus", "음성 압축 방식. 무선으로 보낼 데이터 양을 줄임"),
        ("PCM / 16 kHz / 채널", "압축 안 된 원본 소리 / 1초에 1만6천 번 측정 (음성 인식 표준) / 마이크 개수만큼의 소리 줄기"),
        ("PFD (오디오 파이프)", "ParcelFileDescriptor. 앱끼리 소리 데이터를 계속 흘려보내는 파이프"),
        ("HEVC", "H.265 영상 압축 방식"),
        ("TTS / ASR / NLU / LLM", "글→음성 변환 / 음성→글 인식 / 말의 의도 이해 / 대형 언어 모델 (답변 생성)"),
        ("DSP", "안경 안의 저전력 신호 처리 칩. 호출어를 상시 감지"),
    ]),
    ("이 분석에 대해", [
        ("관측 / 추정", "관측 = 코드에서 직접 확인 · 추정 = 코드 구조로 미루어 판단"),
        ("분석 대상", "Glasses Core 300403276 · Google 앱 17.84.12 · bixby.wakeup 4.1.50.0 · bixby.agent 4.1.30.2 · ARManager (2026-12-15)"),
        ("한계", "모두 앱 코드를 읽은 정적 분석. 이 폰은 안경과 연결된 적이 없어 실제 동작은 확인 전. 서버 내부는 볼 수 없음"),
    ]),
]

rows = ""
for sec, items in TERMS:
    rows += f"<tr><td colspan='2' style='background:#424242;color:#ffffff'><b>{sec}</b></td></tr>"
    for k, v in items:
        rows += f"<tr><td style='width:220px'><b>{k}</b></td><td>{v}</td></tr>"
html = ("<b style='font-size:20px'>용어 설명</b><br><br>"
        "<table border='1' cellpadding='6' style='border-collapse:collapse;font-size:13px;width:100%'>" + rows + "</table>")
val = escape(html, {'"': "&quot;"})
page = ('<diagram id="glossary" name="용어 설명">'
        '<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
        'fold="1" page="1" pageScale="1" pageWidth="1300" pageHeight="1500" math="0" shadow="0">'
        '<root><mxCell id="0"/><mxCell id="1" parent="0"/>'
        f'<mxCell id="g1" value="{val}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacing=10;" vertex="1" parent="1">'
        '<mxGeometry x="20" y="20" width="1240" height="1440" as="geometry"/></mxCell>'
        '</root></mxGraphModel></diagram>')
src = open(PATH, encoding="utf-8").read()
src = re.sub(r'<diagram id="glossary".*?</diagram>', "", src, flags=re.S)
src = src.replace("</mxfile>", page + "</mxfile>")
open(PATH, "w", encoding="utf-8").write(src)
print("pages:", src.count("<diagram "))
