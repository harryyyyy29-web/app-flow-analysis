# app-flow-analysis

안드로이드 앱(APK)을 정적 분석해서 특정 시나리오의 처리 흐름을 **코드 근거가 붙은 시간 순서도**로 정리하고, 실기기에서 확인할 logcat 체크리스트와 인수인계 문서까지 만드는 작업 모음입니다.

```
skill/app-flow-analysis/   Codex / Claude Code 스킬 (분석 원칙·절차·도구 설치 스크립트·예시)
analyses/                  앱별 분석 결과 (앱마다 폴더 하나, 같은 구조)
  meta-ai-glasses/         Meta AI 앱의 AI 글래스 호출 흐름 (정적 분석, 실기기 검증 전)
  google-ai-glasses/       Google AI 안경: Glasses Core + Gemini(Google 앱) + Bixby 호출·오디오·카메라 흐름 (정적 분석, 실기기 검증 전)
```

## 새 컴퓨터에서 처음부터 (저장소만 받으면 됩니다)
1. Codex(또는 Claude Code)를 설치하고 로그인합니다. macOS면 Homebrew도 설치합니다.
2. 저장소를 받습니다: `git clone https://github.com/harryyyyy29-web/app-flow-analysis.git && cd app-flow-analysis`
3. 도구와 스킬을 설치합니다: `skill/app-flow-analysis/scripts/setup_tools.sh --install --skill`
   - 설치 목록을 보여 주고 묻습니다. Android SDK 라이선스 동의와 REA 등록도 이때 묻습니다.
4. 분석할 때는 `source ~/app-flow-kit/env.sh && codex`로 시작합니다.
   - Codex는 저장소의 `AGENTS.md`를 자동으로 읽습니다(Claude Code는 `CLAUDE.md`를 통해 같은 내용을 읽음). 그래서 규칙과 시작점을 따로 설명하지 않아도 됩니다.
5. 이어서 하던 분석은 `analyses/<폴더>/HANDOFF.md 먼저 읽고 이어서 해줘`라고 말하면 됩니다.

APK와 디컴파일 결과는 저장소에 없습니다. 폰에서 다시 받는 방법이 각 `HANDOFF.md`에 있습니다.

## 스킬 설치
```
skill/app-flow-analysis/scripts/setup_tools.sh            # 도구 점검만 (아무것도 설치 안 함)
skill/app-flow-analysis/scripts/setup_tools.sh --install  # 빠진 도구 모두 설치 (목록 보여 주고 확인 받음)
skill/app-flow-analysis/scripts/setup_tools.sh --skill    # 스킬 복사 (Codex → ~/.agents/skills, Claude Code → ~/.claude/skills)
source ~/app-flow-kit/env.sh && codex                     # 분석할 때: 키트 도구가 잡힌 창에서 실행 (Claude Code 면 claude)
```
`--install` 이 까는 것 (새 컴퓨터에서도 이번 분석과 같은 도구·버전):

| 묶음 | 도구 | 어디에 |
|---|---|---|
| 분석 키트 (`setup_kit.sh`, 관리자 권한 불필요, 버전·체크섬 고정) | JDK 21.0.13 · adb(platform-tools) · dexdump(build-tools 36.1.0) · jadx 엔진(jadx-headless-mcp 0.7.1) · `jadx-dex`(JadxDump 래퍼) · apktool 3.0.3 · Node 26.13 · REA 6.8.0 + Claude Code MCP 등록 · [선택 `--with-ghidra`] Ghidra 12.1.4 | `~/app-flow-kit` 한 폴더 (`KIT_DIR` 로 변경). `~/.zshrc`·기존 Node/JDK 는 건드리지 않음 |
| 시스템 도구 (brew / apt) | llvm-objdump · python3 · strings · unzip · draw.io · Chrome · [Linux] ImageMagick, 한글 글꼴 | OS 기본 위치 |

- Android SDK 라이선스 동의가 필요합니다. 실행 중에 묻거나, 읽어 본 뒤 `--accept-android-licenses` 를 붙이세요.
- REA 등록(`rea setup --client codex` / `claude_code`)은 바뀌는 내용을 보여 주고 한 번 더 묻습니다. 대상은 설치된 것을 자동으로 고르며 `--client=codex`로 지정할 수 있습니다. 건너뛰려면 `--no-rea-register`.
- 직접 해야 하는 것: Codex(또는 Claude Code) 설치·로그인 — **Codex 를 먼저 설치해야** REA 가 Codex 에 등록됩니다, (macOS) Homebrew, (Linux) sudo 비밀번호.
사용: `/app-flow-analysis <패키지명>의 "<시나리오>" 흐름을 분석해줘. 산출물: analyses/<앱 이름>`
(Codex 에서는 앞의 `/app-flow-analysis` 를 `$app-flow-analysis` 로 바꾸거나 "app-flow-analysis 스킬로" 라고 쓰면 됩니다. 아래 프롬프트도 같습니다.)

## 분석 목록
| 폴더 | 대상 | 상태 | 시작점 |
|---|---|---|---|
| `analyses/meta-ai-glasses/` | Meta AI 앱 303.0.0.32.161, "Hey Meta"→질문→응답, Start Live AI | 정적 분석 완료(R10), 안경 연결 후 logcat 확인 필요 | `HANDOFF.md`, `meta-ai-all-in-one.png` |
| `analyses/google-ai-glasses/` | Glasses Core 300403276 · Google 앱 17.84.12 · bixby.wakeup 4.1.50.0 · bixby.agent 4.1.30.2 · ARManager · Google 번역 — "Hey Google"/"Hi Bixby"/터치패드 → 마이크 → 서버 → 답변 소리 · 카메라 | 정적 분석 완료(R1), 안경 연결 후 Q1~Q9 확인 필요 | `HANDOFF.md`, `google-ai-glasses.png`(탭 3개 한 장) |

## 프롬프트 가이드

### 새 앱 분석 시작
| 상황 | 프롬프트 |
|---|---|
| 앱 하나 | `/app-flow-analysis com.example.app 의 "<시나리오 한 문장>" 흐름을 분석해줘. 산출물: analyses/<앱 이름>` |
| 여러 앱이 엮인 시나리오 | `/app-flow-analysis "<시나리오>"를 분석해줘. 관련 앱: <패키지1>, <패키지2>, … 앱 사이 연결 지도부터 만들고, 앱별 줄로 핵심 구조도·시간 순서도를 그려줘. 산출물: analyses/<이름>` |
| 개념이 낯설 때 | `방금 나온 <용어>가 뭔지 쉽게 설명해줘. 도면 용어 탭에도 넣어줘.` |
| 도면이 복잡할 때 | `도면에서 핵심이 아닌 건 덜어내고, 줄인 말은 풀어 써줘. 색은 개념별로만.` |
| 결론이 의심될 때 | `<결론>이 맞는지 코드로 다시 확인해줘. 관찰/추정 구분해서.` |
| 실기기 준비 | `안경(장치) 연결해서 확인할 것들을 logcat-checklist.md 로 정리해줘. 질문마다 할 행동·캡처 시점·판정표 넣어서.` |

### Google AI 안경 분석(`analyses/google-ai-glasses/`) 이어서 하기
| 목적 | 프롬프트 |
|---|---|
| 내용 질문 | `analyses/google-ai-glasses/HANDOFF.md 먼저 읽고 그 규칙대로 답해줘. 질문: …` |
| 안경 연결 확인 시작 | `analyses/google-ai-glasses/HANDOFF.md 와 logcat-checklist.md 읽어줘. 안경을 폰에 연결했어. 읽기 전용 명령만 쓰고, 확인 순서대로 내가 할 행동을 한 단계씩 알려줘. "했어"라고 하면 tools/glasses_snapshot.sh 로 상태를 저장해서 판정표대로 해석해줘.` |
| 질문 하나만 | `logcat-checklist.md 의 Q3(답변 소리 통로)만 하자.` |
| 결과 반영 | `결과를 logcat-checklist.md 결과 기록에 채우고, 코드 결론과 다른 부분은 tools/diagram_gen 문구를 고쳐 build_diagrams.sh 로 도면을 다시 만들고 CHANGELOG.md 에 적어줘.` |
| 코드 추가 분석 | `HANDOFF.md 2장대로 APK·jadx 원본을 복원하고 <질문>을 코드에서 찾아줘. 근거는 evidence.md 에 E번호로 추가해줘.` |
| 커밋·푸시 | `변경 내용 보여줘` → 확인 후 `커밋하고 푸시해줘` (runtime_logs/ 는 계정 정보 확인 전 올리지 않기) |

- 직접 해야 하는 것: 폰 USB 디버깅 허용, 안경 페어링, 안경을 쓰고 말하기·제스처, 로그의 개인정보 확인, 커밋 승인.
- 상태 저장 스크립트: `SERIAL=<시리얼> bash analyses/google-ai-glasses/tools/glasses_snapshot.sh <라벨>` (다른 앱은 `skill/app-flow-analysis/scripts/device_snapshot.sh`)

## Ubuntu에서 안경 연결해 실행하기 (Meta AI 분석 기준)

안경은 **폰과 블루투스**, PC는 **폰과 USB(ADB)**로 연결합니다. PC는 폰의 logcat만 읽습니다.

### 🧑 내가 직접 (AI가 못 하거나 하면 안 되는 것)
1. Ubuntu에 Codex(또는 Claude Code) 설치·로그인 → `git clone` → 저장소 폴더에서 `codex` 실행
2. 폰: 개발자 옵션 → **USB 디버깅 켜기**, USB 연결 후 "이 컴퓨터 허용"
3. 폰: Meta AI 앱 설치·로그인, **안경 페어링**, 앱 설정에서 카메라·클라우드 AI 켜기 (분석한 버전 303.0.0.32.161 권장)
4. `sudo` 비밀번호 입력, Android SDK 라이선스 동의 (adb·dexdump 는 `setup_tools.sh --install` 이 `~/app-flow-kit` 에 받아 줍니다)
5. 안경을 쓰고 **말하기·동작하기**, "끝"이라고 입력하기
6. 로그에 계정·토큰이 섞였는지 확인, 커밋·푸시 승인
7. REA 등록 확인 (`--install` 중에 묻습니다) → Codex 다시 열기 (Codex 가 먼저 설치돼 있어야 등록됩니다)

### 🤖 AI에게 프롬프트로 (이 순서대로)
| 목적 | 프롬프트 |
|---|---|
| 도구 점검·설치 | `skill/app-flow-analysis/SKILL.md 읽고 scripts/setup_tools.sh 로 도구 점검해줘. 빠진 건 목록만 보여줘.` → 확인 후 `setup_tools.sh --install` (분석 키트·REA 포함 전부 설치) |
| 폰 연결 확인 | `analyses/meta-ai-glasses/HANDOFF.md 읽고, 폰 연결과 앱 버전이 분석한 버전과 같은지 확인해줘.` |
| 로그 나오는지 (S0) | `logcat-checklist.md 의 S0 하자. 로그 수집 시작해줘. "끝"이라고 하면 멈추고 결과 알려줘.` |
| 시나리오 진행 (S1~S10) | `S1 하자` … `S10 하자` (하나씩, 매번 동작 후 `끝`) |
| 결과 반영 | `결과를 체크리스트에 채우고, 실측으로 바뀐 도면을 고쳐서 형광펜 개정을 올려줘.` |
| 커밋·푸시 | `변경 내용 보여줘` → 확인 후 `커밋하고 푸시해줘` |
| 새 세션에서 이어가기 | `analyses/meta-ai-glasses/HANDOFF.md 먼저 읽고 이어서 해줘. 지금까지: S○까지 했음.` |

S0에서 로그가 하나도 안 나오면: `S0 결과가 안 나와. 대안(bugreport, 네트워크 측정)으로 진행해줘`

### 참고
- AI는 앱 설치·삭제, 루팅, 실행 중 계측, 외부 업로드를 **내가 시키기 전에는 하지 않습니다.**
- `setup_tools.sh`/`setup_kit.sh` 는 **macOS(Apple Silicon)에서 설치까지 테스트**했고, Linux 는 고정 체크섬만 공식 배포처에서 확인했습니다. 점검 모드(`setup_tools.sh`)부터 돌리세요. 도면 PNG에는 `fonts-noto-cjk`가 필요합니다.
- 시나리오 S0~S10 상세: `analyses/meta-ai-glasses/logcat-checklist.md`

## 주의
- 모든 분석은 **정적 분석**이며, 도면에서 "추정"·"서버에서 내려오는 값이라 앱에서 확인 불가"로 표시된 부분은 실제로 관찰한 것이 아닙니다.
- 분석 대상 앱의 내부 문자열·함수 주소가 들어 있어 비공개 저장소로 관리합니다.
