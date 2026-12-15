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

## 주의
- 모든 분석은 **정적 분석**이며, 도면에서 "추정"·"서버에서 내려오는 값이라 앱에서 확인 불가"로 표시된 부분은 실제로 관찰한 것이 아닙니다.
- 분석 대상 앱의 내부 문자열·함수 주소가 들어 있어 비공개 저장소로 관리합니다.
