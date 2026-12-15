# app-flow-analysis 스킬

앱(APK)을 정적 분석해서 시나리오 흐름을 코드 근거와 함께 도면으로 정리하고, 실기기 확인표와 인수인계 문서까지 만드는 스킬. Codex 와 Claude Code 둘 다에서 씁니다(같은 SKILL.md 형식).

## 설치
```
scripts/setup_tools.sh                    # 도구 점검만 (아무것도 설치 안 함)
scripts/setup_tools.sh --install          # 빠진 도구 설치 (목록 보여 주고 확인 받음)
scripts/setup_tools.sh --skill            # 스킬 복사: Codex → ~/.agents/skills, Claude Code → ~/.claude/skills (새 세션부터 적용)
source ~/app-flow-kit/env.sh              # 분석하는 창에서 먼저 (키트의 java·adb·dexdump·jadx-dex·apktool·rea)
```
- `--install` 은 분석 키트(`scripts/setup_kit.sh`: JDK 21, platform-tools, build-tools 36.1.0, jadx 엔진 0.7.1, `jadx-dex`, apktool 3.0.3, Node 26, REA 6.8.0 + MCP 등록, 선택 Ghidra)를 `~/app-flow-kit` 에 버전·체크섬 고정으로 받고, llvm-objdump·python3·draw.io·Chrome 등은 brew/apt 로 설치합니다.
- 키트만 따로: `scripts/setup_kit.sh --plan` (보기만), `scripts/setup_kit.sh` (설치)
또는 폴더를 직접 `~/.agents/skills/app-flow-analysis`(Codex) / `~/.claude/skills/app-flow-analysis`(Claude Code) 로 복사.

## 사용
```
/app-flow-analysis  <패키지명>의 "<시나리오>" 흐름을 분석해줘. 산출물 폴더: <경로>
```
- Codex: `/skills` 에서 고르거나 `$app-flow-analysis` 로 부르고, 또는 그냥 "app-flow-analysis 스킬로 …" 라고 말하면 됩니다.
- Claude Code: 위처럼 `/app-flow-analysis`.

새 앱 예: `/app-flow-analysis com.example.app 의 "로그인 후 첫 대화 시작" 흐름을 분석해줘. 산출물: ~/analysis/example`

## 구성
- `SKILL.md` 원칙과 큰 흐름, `references/` 규칙·절차·분석 요령·도면 만드는 법
- `scripts/` 도구 설치/점검, 작업 폴더 준비, 문자열·함수 분석 도우미
- `examples/` Meta AI 분석의 인수인계 문서·체크리스트·SVG 도면 생성기(`meta-ai-generators/`), Google AI 안경 분석의 draw.io 탭 생성기(`drawio-grid-generators/`)
- `scripts/JadxDump.java` 큰 앱의 dex를 하나씩 headless 디컴파일(키트의 `jadx-dex` 명령이 이것을 실행), `scripts/device_snapshot.sh` 실기기 상태 스냅샷(읽기 전용)
