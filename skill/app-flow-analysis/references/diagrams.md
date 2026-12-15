# 도면 만들기 (시간 순서도 중심)

## 무엇을 만드나
1. **E: 시간 순서도(필수)** — 한 번의 시나리오를 위에서 아래로. 가로는 "누가"(장치, 폰의 부품별 줄, 서버), 세로는 시간 단계. 한 장만 봐도 이해되게 쓴다.
2. **확대 도면(선택)** — E의 박스 중 복잡한 것만(예: 판별기 구조, 오디오 버퍼·끼어들기, 세션 수명). E의 박스에 "▶ 자세히: B 도면" 식으로 연결.
3. **F: 실기기 확인표 도면(선택)** — `logcat-checklist.md`의 시나리오·항목을 표로.
4. **통합 도면** — E → 확대 도면 → F 순서로 한 장에 합친 SVG/PNG/drawio.

## E의 구성 요소
- 맨 위: 제목, 부제(앱 버전·정적 분석 안내·범례 읽는 법), **형광펜 범례**.
- **경로 요약 띠**: 시나리오가 갈라지는 경로를 한 줄씩(가/나/다/라) — 처음 보는 사람이 전체 갈래를 먼저 본다.
- **용어 카드(약 16개)**: 도면에 나오는 약어·개념을 한 번만 풀이(두 줄 이내).
- **줄(lane) 머리글**, **단계 띠(phase)**(① 호출 ② 입력 …), **박스**(제목 + 쉬운 말 본문 + "근거: [E#]" + 필요하면 "▶ 자세히"), **화살표**(라벨은 짧게, 서로 이웃한 줄 사이 가로 화살표에는 라벨을 달지 않음), **세로 막대**(전 구간 동작하는 것: 마이크 상시 감시, 타이머 등).
- 맨 아래: 범례와 "읽을 때 주의" 주석(추정·서버 값 설명).

## 만드는 방법 (생성기 방식 — 수작업 그리기 금지)
도면은 **파이썬 생성기**로 만든다(수정하고 다시 만들기 쉽고, SVG와 draw.io를 같은 데이터에서 동시에 만들기 때문). 템플릿은 `examples/meta-ai-generators/`:
- `make_timeline.py` — 시간 순서도. 새 앱에서는 **`LANES`(줄), `step(...)` 호출들(박스), `ROWS`(어떤 박스가 같은 높이인지), `PHASES`(단계 띠), `BARS`(세로 막대), `EDGES`(화살표), `PATHS`(경로 요약), `TERMS`(용어 카드), `TITLE/SUB`** 를 새 앱 내용으로 바꾸고 나머지(레이아웃·SVG·draw.io 출력)는 그대로 쓴다.
- `rev.py` — 형광펜 개정 번호·색·변경 이력. 새 앱은 REV=1로 시작.
- `make_all.py` — 도면들을 한 장으로 합치고 draw.io 페이지를 만든다(섹션 목록·크기를 새 앱에 맞게 수정). 개별 도면은 `parts/`에, 통합 도면은 그 상위 폴더에 둔다(`make_all.py <산출물 폴더>`가 `<산출물 폴더>/parts`를 읽음).
- `make_logcheck.py` + `logcheck_data.py` — 확인표 도면. 데이터(시나리오 S, 항목 Q)만 바꾼다.
- 사용: `python3 -I <생성기>.py <출력폴더>` (출력: `.svg`, `.drawio`). PNG는 아래 렌더링 명령으로.

Meta AI 전용 문구가 코드 안에 박혀 있으니 **복사한 뒤 전부 새 앱 내용으로 교체**하고, 안 쓰는 부분은 지운다(남은 Meta AI 문구가 없는지 grep으로 확인).

## 방법 2: draw.io 탭 방식 (여러 앱 비교에 적합, Google AI 안경에서 사용)
템플릿은 `examples/drawio-grid-generators/`. drawio XML을 직접 만들고, 탭(페이지)마다 생성기 하나를 둔다.

| 생성기 | 탭 | 바꿀 곳 |
|---|---|---|
| `gen_core.py` | **핵심 구조도**: 가로 단계(phase) × 세로 줄(lane = 장치 · 무선 구간 · 앱별) 격자. 아래에 패널(입출력 경로표 · 비교표 · 개념 설명 · **확인 필요 질문** · 범례) | 박스 문구는 `core_texts.py`의 키별 (제목, 본문)만 고친다 |
| `gen_seq.py` | **시간 순서도**: 생명선(lifeline) + 번호 붙은 함수 호출 화살표 + 메모 + 구간/분기 틀. 시나리오별로 한 덩어리씩(예: Gemini 33단계, Bixby 27단계) | (종류 m/v/note, 보내는 쪽, 받는 쪽, 함수명, 설명) 튜플 목록 |
| `gen_glossary.py` | **용어 설명** 표 | 용어·풀이 목록 |
| `palette.py` | 개념별 색 (장치 보라 · 중계 노랑 · 앱 A 파랑 · 앱 B 초록 · 서버/무선 회색 점선 · 정책 빨강), 선 종류(제어/오디오/영상/파일) | 새 앱의 개념에 맞게 |

- 실행 순서: 빈 `<mxfile>` → `gen_core.py` → `gen_seq.py` → `gen_glossary.py`. 각 생성기는 자기 탭만 바꿔 끼운다.
- 내보내기(draw.io 데스크톱 CLI): `draw.io -x -f png -p <탭번호(1부터)> -s 1 -b 10 -o out.png file.drawio` (`-f svg`도 같음).
  - macOS 경로: `/Applications/draw.io.app/Contents/MacOS/draw.io`
- 예시 빌드 스크립트: `analyses/google-ai-glasses/tools/build_diagrams.sh`
- 문구 안 줄바꿈은 `\n`을 쓴다. 정규식 치환(`re.sub`)의 바꿀 문자열에 `\n`이 있으면 실제 줄바꿈으로 바뀌어 파이썬 문법이 깨진다 → `str.replace`나 lambda 치환을 쓰고 `compile()`로 확인한다.

## 렌더링과 확인 (반드시)
Ubuntu에서는 Chrome 실행 파일이 `google-chrome`(또는 `chromium`), 이미지 자르기는 ImageMagick(`convert in.png -crop <너비>x<높이>+<x>+<y> out.png`), 한글 글꼴은 `fonts-noto-cjk`가 필요하다(없으면 한글이 네모로 나옴). 아래는 macOS 기준 명령.
```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --hide-scrollbars --force-device-scale-factor=1 --window-size=<W>,<H> \
  --screenshot=<out.png> file:///.../x.svg
sips -c <높이> <너비> --cropOffset <y> <x> in.png --out out.png    # 구역별로 잘라서 확인(offset 순서: y, x)
```
- 구역별로 잘라 눈으로 확인: 글자 넘침(박스 밖으로), 박스·화살표 겹침, 라벨이 박스에 가려짐.
- XML 검증: SVG/drawio 모두 파싱, drawio의 edge마다 source/target id가 존재하는지.
- 긴 화살표가 다른 박스를 가로지르면 우회 경로나 출발·도착 위치를 조정한다. 인접한 줄 사이 짧은 화살표의 라벨은 노드에 가려지므로 빼고 박스 제목으로 설명.
- drawio 파일은 사용자가 편집할 수 있게 박스마다 셀로 남긴다.

## 흔한 실수 (Meta AI 때 겪음)
- 박스 높이를 글자 수로 추정하지 않아 넘침 → 줄바꿈 폭 계산 함수로 높이를 자동 산정.
- 한 장에 너무 많은 내용 → 이해에 필요한 핵심만 풀어 쓰고, 세부는 확대 도면이나 `evidence.md`로.
- 같은 내용이 여러 도면에 → 한 곳에만 두고 나머지는 "▶ 자세히" 포인터.
- 도면 파일이 여러 개로 늘어남 → 사용자는 "한 파일만 보면 다 보이게"를 원한다. 탭 여러 개인 drawio 하나 + 탭별 PNG/SVG로 합치고, 옛 파일은 `archive/`로 옮긴다(지우기 전 확인).
- 색이 알록달록해짐 → 개념별 색만(`conventions.md`).
