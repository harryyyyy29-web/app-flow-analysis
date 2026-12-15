# app-flow-analysis

안드로이드 앱(APK)을 정적 분석해서 특정 시나리오의 처리 흐름을 **코드 근거가 붙은 시간 순서도**로 정리하고, 실기기에서 확인할 logcat 체크리스트와 인수인계 문서까지 만드는 작업 모음입니다.

```
skill/app-flow-analysis/   Claude Code 스킬 (분석 원칙·절차·도구 설치 스크립트·예시)
analyses/                  앱별 분석 결과 (앱마다 폴더 하나, 같은 구조)
  meta-ai-glasses/         Meta AI 앱의 AI 글래스 호출 흐름 (정적 분석, 실기기 검증 전)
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

## Ubuntu에서 안경을 연결해 실제로 돌려 보기

**연결 구조**: 안경은 **폰(Meta AI 앱)과 블루투스로 연결**되고, **Ubuntu PC는 폰과 USB(ADB)로 연결**됩니다. PC가 안경에 직접 연결되는 것은 아닙니다. PC는 폰의 logcat을 읽습니다.

### 역할 구분
| 구분 | 하는 일 |
|---|---|
| 🧑 **내가 직접** | 설치·로그인·권한 승인·안경 착용·말하기·동작, 개인정보 확인, 커밋·푸시 승인 |
| 🤖 **AI(Claude Code)가** | 도구 점검·설치 안내, 기기 확인, logcat 수집과 분석, 체크리스트 채우기, 도면·근거 문서 갱신 |

### 단계별
| # | 누가 | 할 일 | 내가 입력할 것 |
|---|---|---|---|
| 0 | 🧑 | Ubuntu에 Claude Code 설치·로그인, 이 저장소 `git clone` | (터미널에서 직접) `git clone <저장소 주소>` 후 저장소 폴더에서 `claude` 실행 |
| 0 | 🧑 | 폰: **개발자 옵션 → USB 디버깅 켜기**, USB로 PC에 연결하고 폰 화면의 "이 컴퓨터 허용" 승인 | (폰 화면에서 직접) |
| 0 | 🧑 | 폰: Meta AI 앱 설치·로그인, **안경 페어링**, 앱 설정에서 카메라와 클라우드 AI 이해(옵트인) 켜기. 가능하면 분석한 버전(303.0.0.32.161)과 같은 버전을 쓰기 | (폰에서 직접) |
| 0 | 🧑 | (선택) REA(리버스 엔지니어링 도구)를 쓰려면 직접 설치·등록. 없어도 분석은 가능하지만 느리고 수동임 | REA 키트 안내에 따라 `claude mcp add rea -- <경로> mcp` |
| 1 | 🤖 | 도구 점검(아무것도 설치 안 함). 빠진 것은 목록으로 보여 주고, 내가 동의하면 `apt`로 설치 | `skill/app-flow-analysis/SKILL.md 를 읽고, scripts/setup_tools.sh 로 도구를 점검해줘. 빠진 건 목록만 먼저 보여줘.` |
| 1 | 🧑 | 설치에 동의하고 `sudo` 비밀번호 입력. **Android build-tools(dexdump)는 apt로 못 깔아서** 직접 해야 함: [명령줄 도구](https://developer.android.com/studio#command-line-tools-only)를 받아 `~/Android/Sdk/cmdline-tools/latest/`에 풀고, 라이선스를 읽고 동의 | `설치해줘` / 라이선스 동의 시 `--accept-android-licenses` 허용 |
| 2 | 🤖 | `adb devices`로 폰 인식 확인(안 보이면 USB 권한·udev 규칙 안내), 앱 버전이 분석한 버전과 같은지 확인. 다르면 알려 줌(주소·문자열이 달라질 수 있음) | `analyses/meta-ai-glasses/HANDOFF.md 읽고, 폰이 연결됐는지와 Meta AI 앱 버전이 분석한 버전과 같은지 확인해줘.` |
| 3 | 🤖+🧑 | **S0: 로그가 나오는지부터.** AI가 logcat 수집을 시작하면 내가 안경을 쓰고 "Hey Meta" 한 번 | `logcat-checklist.md 의 S0 를 하자. 로그 수집 시작해줘. 내가 "끝"이라고 하면 멈추고 결과를 알려줘.` → 안경에 말한 뒤 `끝` |
| 4 | 🤖+🧑 | **S1~S10을 하나씩.** AI가 "지금 시작" 알림 → 내가 해당 동작 → `끝` → AI가 로그를 분석해 결과 칸을 채움 | `S1 하자` … `S10 하자` (한 번에 하나씩) |
| 5 | 🤖 | 결과를 체크리스트 "결과" 칸에 기록하고, 도면의 해당 박스를 실측 값으로 고치고 형광펜 개정을 올림, `evidence.md`·`CHANGELOG.md` 갱신 | `지금까지 결과를 체크리스트에 채우고, 실측으로 바뀐 도면 박스를 고쳐서 형광펜 개정을 올려줘.` |
| 6 | 🧑 | 로그에 계정·토큰이 섞였는지 확인하고, 커밋·푸시를 승인 | `변경 내용 보여줘` → 확인 후 `커밋하고 푸시해줘` |

- **S0에서 로그가 하나도 안 나오면**: 릴리스 빌드에서 로그가 꺼진 것일 수 있어 계획이 달라집니다. 그때는 `bugreport` 수집이나 앱의 네트워크 송수신량 측정으로 바꿉니다. AI에게 `S0 결과가 안 나와. 대안(bugreport, 네트워크 측정)으로 진행해줘`라고 하세요.
- **시나리오 순서**: S0 → S1(정상 질문) → S2(호출 후 침묵) → S3/S4(끼어들기·소리만) → S5(응답 후 침묵) → S6(폰 처리 vs 서버 처리) → S7(오탐 반복) → S8(말 끊기·네트워크 불안정) → S9(호출어 없이 소리만) → S10(Live AI). 자세한 동작은 `analyses/meta-ai-glasses/logcat-checklist.md`.
- **AI가 하지 않는 것**: 앱 설치·삭제·데이터 지우기, 루팅, Frida 같은 실행 중 계측, 로그나 분석 결과의 외부 업로드. 필요하면 내가 직접 요청해야 합니다.
- **새 세션에서 이어가기**: `analyses/meta-ai-glasses/HANDOFF.md 먼저 읽고 그 규칙대로 이어서 해줘. 지금까지: S○까지 했음.`

### Ubuntu 참고
- **설치 스크립트**: `setup_tools.sh`는 Ubuntu/Debian 계열 `apt`를 지원하지만 **macOS에서만 실제로 돌려 봤습니다**. Ubuntu에서는 처음 돌릴 때 오류가 날 수 있으니 점검 모드(`setup_tools.sh`)부터 실행하세요.
- **한글 글꼴**: 도면을 PNG로 내보내려면 `fonts-noto-cjk`가 필요합니다. 없으면 한글이 네모로 나옵니다.
- **adb 권한 오류**: `adb devices`에 `no permissions`가 뜨면 `sudo apt install android-tools-adb` 후 재로그인(또는 USB 재연결)하세요.

## 주의
- 모든 분석은 **정적 분석**이며, 도면에서 "추정"·"서버에서 내려오는 값이라 앱에서 확인 불가"로 표시된 부분은 실제로 관찰한 것이 아닙니다.
- 분석 대상 앱의 내부 문자열·함수 주소가 들어 있어 비공개 저장소로 관리합니다.
