# app-flow-analysis 스킬

앱(APK)을 정적 분석해서 시나리오 흐름을 코드 근거와 함께 도면으로 정리하고, 실기기 확인표와 인수인계 문서까지 만드는 Claude Code 스킬.

## 설치
```
scripts/setup_tools.sh                    # 도구 점검만 (아무것도 설치 안 함)
scripts/setup_tools.sh --install          # 빠진 도구 설치 (목록 보여 주고 확인 받음)
scripts/setup_tools.sh --skill            # 이 스킬을 ~/.claude/skills/app-flow-analysis 로 복사 (새 세션부터 적용)
```
또는 폴더를 직접 `~/.claude/skills/app-flow-analysis` 로 복사.

## 사용 (Claude Code 에서)
```
/app-flow-analysis  <패키지명>의 "<시나리오>" 흐름을 분석해줘. 산출물 폴더: <경로>
```
새 앱 예: `/app-flow-analysis com.example.app 의 "로그인 후 첫 대화 시작" 흐름을 분석해줘. 산출물: ~/analysis/example`

## 구성
- `SKILL.md` 원칙과 큰 흐름, `references/` 규칙·절차·분석 요령·도면 만드는 법
- `scripts/` 도구 설치/점검, 작업 폴더 준비, 문자열·함수 분석 도우미
- `examples/` Meta AI 분석의 인수인계 문서·체크리스트·SVG 도면 생성기(`meta-ai-generators/`), Google AI 안경 분석의 draw.io 탭 생성기(`drawio-grid-generators/`)
- `scripts/JadxDump.java` 큰 앱의 dex를 하나씩 headless 디컴파일, `scripts/device_snapshot.sh` 실기기 상태 스냅샷(읽기 전용)
