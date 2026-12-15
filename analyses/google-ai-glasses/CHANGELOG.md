# 변경 이력

## 2026-12-15 — R1 (정적 분석 완료, 실기기 확인 전)
- 처음 올림. 대상 앱 6개(Glasses Core, Google 앱, bixby.wakeup, bixby.agent, ARManager, Google 번역)
- 도면 `google-ai-glasses.drawio` (탭 3개)
  - 핵심 구조도: 5개 줄 × 6단계, 입출력 경로표, Gemini/Bixby 비교, 가상 기기, 확인 필요 질문
  - 시간 순서도: Gemini 33단계, Bixby 27단계
  - 용어 설명
- `logcat-checklist.md` Q1~Q9, `tools/glasses_snapshot.sh`(읽기 전용 상태 스냅샷)
- 분석 중 바로잡은 결론 (HANDOFF 5장)
  - 카메라를 켜는 계기는 3가지입니다("항상 켬"이 아님).
  - Gemini 답변은 A2DP 가능성이 큽니다. 통화 장치를 설정하는 쪽이 없습니다.
  - 안경 카메라 fps는 요청하는 앱이 정합니다(Gemini 기본 1). 이전에 쓴 10은 키프레임 간격이었습니다.
  - 서버로는 JPEG 낱장을 보냅니다.
