# app-flow-analysis

안드로이드 앱(APK)을 정적 분석해서 특정 시나리오의 처리 흐름을 **코드 근거가 붙은 시간 순서도**로 정리하고, 실기기에서 확인할 logcat 체크리스트와 인수인계 문서까지 만드는 작업 모음입니다.

```
skill/app-flow-analysis/   Claude Code 스킬 (분석 원칙·절차·도구 설치 스크립트·예시)
analyses/                  앱별 분석 결과 (앱마다 폴더 하나, 같은 구조)
  meta-ai-glasses/         Meta AI 앱의 AI 글래스 호출 흐름 (정적 분석, 실기기 검증 전)
  google-ai-glasses/       Google AI 안경: Glasses Core + Gemini(Google 앱) + Bixby 호출·오디오·카메라 흐름 (정적 분석, 실기기 검증 전)
```

## 스킬 설치
```
skill/app-flow-analysis/scripts/setup_tools.sh            # 도구 점검만 (아무것도 설치 안 함)
skill/app-flow-analysis/scripts/setup_tools.sh --install  # 빠진 도구 설치 (확인 받음)
skill/app-flow-analysis/scripts/setup_tools.sh --skill    # ~/.claude/skills 로 스킬 복사
```
사용: `/app-flow-analysis <패키지명>의 "<시나리오>" 흐름을 분석해줘. 산출물: analyses/<앱 이름>`

## 분석 목록
| 폴더 | 대상 | 상태 | 시작점 |
|---|---|---|---|
| `analyses/meta-ai-glasses/` | Meta AI 앱 303.0.0.32.161, "Hey Meta"→질문→응답, Start Live AI | 정적 분석 완료(R10), 안경 연결 후 logcat 확인 필요 | `HANDOFF.md`, `meta-ai-all-in-one.png` |
| `analyses/google-ai-glasses/` | Glasses Core 300403276 · Google 앱 17.84.12 · bixby.wakeup 4.1.50.0 · bixby.agent 4.1.30.2 · ARManager · Google 번역 — "Hey Google"/"Hi Bixby"/터치패드 → 마이크 → 서버 → 답변 소리 · 카메라 | 정적 분석 완료(R1), 안경 연결 후 Q1~Q9 확인 필요 | `HANDOFF.md`, `pages/google-ai-glasses-1-core.png` |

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
- 상태 저장 스크립트: `SERIAL=<시리얼> zsh analyses/google-ai-glasses/tools/glasses_snapshot.sh <라벨>` (다른 앱은 `skill/app-flow-analysis/scripts/device_snapshot.sh`)

## Ubuntu에서 안경 연결해 실행하기 (Meta AI 분석 기준)

안경은 **폰과 블루투스**, PC는 **폰과 USB(ADB)**로 연결합니다. PC는 폰의 logcat만 읽습니다.

### 🧑 내가 직접 (AI가 못 하거나 하면 안 되는 것)
1. Ubuntu에 Claude Code 설치·로그인 → `git clone` → 저장소 폴더에서 `claude` 실행
2. 폰: 개발자 옵션 → **USB 디버깅 켜기**, USB 연결 후 "이 컴퓨터 허용"
3. 폰: Meta AI 앱 설치·로그인, **안경 페어링**, 앱 설정에서 카메라·클라우드 AI 켜기 (분석한 버전 303.0.0.32.161 권장)
4. `sudo` 비밀번호 입력, Android 라이선스 동의, **Android 명령줄 도구 직접 설치**(`dexdump`용, [다운로드](https://developer.android.com/studio#command-line-tools-only) → `~/Android/Sdk/cmdline-tools/latest/`)
5. 안경을 쓰고 **말하기·동작하기**, "끝"이라고 입력하기
6. 로그에 계정·토큰이 섞였는지 확인, 커밋·푸시 승인
7. (REA를 Claude Code에 등록할 때) Claude Code가 먼저 설치돼 있어야 함. 도구 설치 스크립트가 REA·Ghidra·JADX·apktool·Node.js까지 설치하고 등록함

### 🤖 AI에게 프롬프트로 (이 순서대로)
| 목적 | 프롬프트 |
|---|---|
| 도구 점검·설치 | `skill/app-flow-analysis/SKILL.md 읽고 scripts/setup_tools.sh 로 도구 점검해줘. 빠진 건 목록만 보여줘.` → 확인 후 `setup_tools.sh --install` (REA 묶음 포함 전부 설치) |
| 폰 연결 확인 | `analyses/meta-ai-glasses/HANDOFF.md 읽고, 폰 연결과 앱 버전이 분석한 버전과 같은지 확인해줘.` |
| 로그 나오는지 (S0) | `logcat-checklist.md 의 S0 하자. 로그 수집 시작해줘. "끝"이라고 하면 멈추고 결과 알려줘.` |
| 시나리오 진행 (S1~S10) | `S1 하자` … `S10 하자` (하나씩, 매번 동작 후 `끝`) |
| 결과 반영 | `결과를 체크리스트에 채우고, 실측으로 바뀐 도면을 고쳐서 형광펜 개정을 올려줘.` |
| 커밋·푸시 | `변경 내용 보여줘` → 확인 후 `커밋하고 푸시해줘` |
| 새 세션에서 이어가기 | `analyses/meta-ai-glasses/HANDOFF.md 먼저 읽고 이어서 해줘. 지금까지: S○까지 했음.` |

S0에서 로그가 하나도 안 나오면: `S0 결과가 안 나와. 대안(bugreport, 네트워크 측정)으로 진행해줘`

### 참고
- AI는 앱 설치·삭제, 루팅, 실행 중 계측, 외부 업로드를 **내가 시키기 전에는 하지 않습니다.**
- `setup_tools.sh`의 Ubuntu(`apt`) 지원은 **macOS에서만 테스트**했습니다. 점검 모드(`setup_tools.sh`)부터 돌리세요. 도면 PNG에는 `fonts-noto-cjk`가 필요합니다.
- 시나리오 S0~S10 상세: `analyses/meta-ai-glasses/logcat-checklist.md`

## 주의
- 모든 분석은 **정적 분석**이며, 도면에서 "추정"·"서버에서 내려오는 값이라 앱에서 확인 불가"로 표시된 부분은 실제로 관찰한 것이 아닙니다.
- 분석 대상 앱의 내부 문자열·함수 주소가 들어 있어 비공개 저장소로 관리합니다.
