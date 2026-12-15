T = {
    # ---------------- 안경 ----------------
    "g_trig": ("① 호출 (안경에서 감지)",
               "• \"Hey Google\" / \"Hi Bixby\"를 안경 칩이 직접 알아들음\n  → 어느 어시스턴트를 부를지 이름과 함께 폰에 알림\n• 터치패드 길게 누르기 → 설정된 기본 어시스턴트를 호출", ""),
    "g_mic": ("마이크 녹음", "• 마이크 4개로 녹음 → Opus(음성 압축 방식)로 압축해 폰에 전송\n• 호출어 <b>직전 1.6~2초</b>부터 담아 보냄 (말 앞부분이 잘리지 않게)", ""),
    "g_out": ("소리 · 화면 출력", "• 스피커: 블루투스 오디오로 받은 소리 / 데이터 통신으로 받은 소리 / 안경에 내장된 효과음\n• 화면(디스플레이 있는 기종만): 폰이 그린 화면을 영상으로 받아 표시\n  ※ 현재 테스트 안경은 디스플레이 없음", ""),
    "g_cam": ("카메라", "• HEVC(H.265 영상 압축) 스트림\n• <b>속도 · 크기는 요청한 앱이 정함</b>: Gemini 기본 초당 1장 · 1024×768\n  (초당 5장 이하면 매 장면이 독립 키프레임 = 사실상 사진 연속)\n• 처음 쓰는 앱이면 카운트다운 · 촬영 표시등", ""),
    # ---------------- 링크 ----------------
    "l_evt": ("제어 메시지 (gRPC)", "안경 → 폰: \"어시스턴트 호출됨 (이름, 세션 번호)\"", ""),
    "l_aud": ("마이크 데이터 (gRPC)", "블루투스 데이터 채널 또는 Wi-Fi로 전송\n※ HFP(통화용 블루투스)의 헤드셋 마이크 방식이 아님", ""),
    "l_out": ("소리 보내는 통로 2가지", "① 블루투스 오디오 규격: A2DP(음악용) / HFP(통화용)\n②③④ gRPC 데이터 통신 (마이크와 같은 통로)", ""),
    "l_cam": ("카메라 데이터 (gRPC)", "블루투스 데이터 채널 기본, 부족하면 Wi-Fi", ""),
    # ---------------- Glasses Core ----------------
    "c_router": ("어시스턴트 배정 (핵심 분기점)",
                 "• 이름이 google → Gemini 쪽 / 그 외 → Bixby 쪽\n• 대화는 한 번에 하나만: 진행 중이면 다른 호출 무시\n• 대화마다 세션 번호를 만들고 종료를 관리", ""),
    "c_cfg": ("기본 어시스턴트 설정",
              "• ARManager에서 고른 값 저장: 0 = Gemini / 1 = Bixby\n• 이 값을 안경에 전달 → 터치패드 호출 대상이 됨", ""),
    "c_gem": ("Gemini 대화 시작", "• Google 앱에 「대화 시작」 요청 (카메라 사용 여부 포함)\n• Gemini 화면을 안경 화면에 띄움 (디스플레이 있는 기종만)\n• <b>오디오 포커스 「일시적 독점」 요청 → 폰 음악 일시정지</b>, 끝나면 재개\n• 인터넷이 없으면 폰 안의 작은 모델(TinyGemma)만 사용", ""),
    "c_bix": ("Bixby에 대화 넘김",
              "• bixby.wakeup이 미리 \"호출되면 알려줘\"라고 등록해 둠\n• 호출되면 세션 번호 + 녹음된 오디오를 바로 넘겨줌", ""),
    "c_buf": ("마이크 오디오 받기 (공통)",
              "• 끊김 대비 0.16초 모아서 → 압축 해제 → 4채널 원본\n• <b>호출어 직전 소리 + 이후 실시간 소리를 하나로 이어 붙임</b>\n• 3초 안에 가져가는 앱이 없으면 버림", ""),
    "c_pol": ("누가 마이크를 받을 수 있나",
              "• Google 앱과 허가된 Samsung 앱만\n• 일반 앱은 안경 마이크를 직접 쓸 수 없음", ""),
    "c_goo": ("Gemini용 오디오 정리",
              "• 4채널 → 잡음 제거 모델(SeaNet) → 깨끗한 1채널 16 kHz\n• Google 앱에 전달\n• 동시에 TinyGemma가 \"볼륨 올려\" 같은 간단 명령인지 판단", ""),
    "c_ven": ("Bixby용 오디오",
              "• 잡음 제거 없이 <b>4채널 원본 그대로</b> 전달\n• 잡음 처리는 Samsung 쪽(ARManager)이 직접 함", ""),
    "c_out": ("Glasses Core가 소리를 안경으로 보내는 방법",
              "<b>② 안경 화면 앱의 소리 전달</b>\n안경 화면에서 실행 중인 앱의 소리를 가로채\n압축해서 gRPC로 전송 (이 폰에서 켜져 있음)\n\n"
              "<b>③ 앱이 직접 소리 넣기</b>\n허가된 앱이 소리를 직접 넘기는 기능\n→ 실제로 쓰는 앱은 아직 못 찾음\n\n"
              "<b>④ 효과음 번호만 보내기</b>\nTinyGemma가 처리한 간단 명령의 응답\n→ \"n번 소리 재생\" 명령만 보내면 안경이 내장 음성 재생\n\n"
              "<b>① 블루투스 오디오는 감시만 함</b>\nGemini 답변이 안경 블루투스로 나가는지 확인", ""),
    "c_cam": ("카메라 연결 (AI 대화 중)",
              "<b>카메라를 켜는 계기 (Gemini)</b>\n• 대화 시작 시 \"카메라 켜기\" 설정 (이 폰은 켜짐)\n• TinyGemma가 \"이거 뭐야?\" 같은 시각 질문 감지\n• 화면의 카메라 버튼\n→ <b>Google 앱이 받아서 직접 켬</b> (자동/수동 모드에 따라 수락)\n\n"
              "<b>연결 과정</b>\nGoogle 앱이 요청 → 안경 카메라 열기\n→ 받은 영상을 풀어서 Google 앱에 프레임 전달", ""),
    # ---------------- Google 앱 ----------------
    "o_ep": ("Google 앱: 대화 제어 창구", "Glasses Core와 대화 상태를 주고받음\n(오디오는 별도 파이프로 받음)", ""),
    "o_eng": ("Google 앱: Gemini 대화 처리", "• 1채널 16 kHz 오디오를 파이프에서 읽음 (호출어 앞부분 포함 그대로)\n• <b>gRPC 양방향 스트림</b>(RobinService/ProcessSession, robinfrontend-pa.googleapis.com)으로 서버에 실시간 전송\n  오디오: 기본 <b>16 kHz PCM(무압축)</b> — Opus 압축은 플래그 기본 꺼짐 (추정)\n• 「호출어 위치 · 점수」도 함께 → 재확인은 서버 쪽 (추정)\n• 등록된 내 목소리 검사: 안경 경로는 <b>기본 안 함</b> (헤드폰 경로만 함, 코드상)\n• 오디오 포커스: 일시적 독점 → 음악 일시정지", ""),
    "o_tts": ("Google 앱: 답변 음성 재생", "• 「통화 장치」가 안경 SCO(HFP 통화 연결)일 때만 그쪽으로, 아니면 일반 재생 → 보통 <b>A2DP(음악용)</b>\n• 그런데 <b>Glasses Core는 통화 장치를 설정하지 않음</b> · Google 앱도 안경 마이크를 쓰므로 SCO를 안 엶\n  → Gemini 답변은 <b>A2DP일 가능성이 큼</b> (Bixby가 연 SCO가 남아 있으면 예외)\n• LE Audio만 있으면 미디어 방식 · 일부 설정에선 「안경 기기」로 재생 → ②", ""),
    "o_cam": ("Google 앱: 카메라 사용", "• 켜는 계기: 대화 시작 시(설정 시) · TinyGemma 제안 · 카메라 버튼 · 안 쓰면 자동 종료\n• 연결 방식 4개 중 서버 플래그로 선택 — <b>기본 = 전용 기능 v1 (A)</b>\n  가상 카메라(B)는 플래그 기본 꺼짐 · 화면 유무와 무관하게 플래그로만 결정\n• <b>서버엔 사진(JPEG)을 낱장으로 전송</b> — 기본 1024×768, 초당 1장\n• 첫 장면은 고화질 관심영역 사진 추가 (대기 최대 1.8초)", ""),
    # ---------------- Samsung 앱 ----------------
    "s_arm": ("ARManager (Samsung 글라스 앱)", "• 터치패드 길게 누르기: Gemini / Bixby 선택 메뉴\n• Bixby 담당 앱 = bixby.wakeup으로 등록\n• Gemini든 Bixby든 「사진 찍어」 → 촬영 · 사진 보정 담당\n• Gemini 대화 중 실시간 경로에는 없음", ""),
    "s_wk": ("bixby.wakeup: 대화 받기 · 재확인",
             "• Glasses Core에게서 대화 시작을 전달받음\n• <b>폰에서 한 번 더 확인</b>: 정말 \"Hi Bixby\"인지, 등록된 내 목소리인지", ""),
    "s_aud": ("bixby.wakeup: 오디오 준비",
              "• 4채널 16 kHz 원본 오디오 확보\n• ARManager에 보내 착용자 목소리만 걸러냄", ""),
    "s_dss": ("ARManager: 착용자 목소리 분리", "• 4채널 → 착용자 목소리만 남긴 1채널\n  (DSS = 착용자 음성 분리 모델, Bixby만 사용)\n• 소리 재생 중이면 그 소리도 걸러냄 (에코 제거)", ""),
    "s_ag": ("bixby.agent: Bixby 본체", "• 「안경 터치패드로 실행됨」 표시를 달고 Bixby 시작\n• 음성 인식 · 답변은 Samsung 서버에서 · 이어서 말하기 지원\n• 오디오 포커스 「일시적 독점」 요청 → 음악 일시정지 (코드상, 미확인)\n• 안경 화면엔 투명 창만 (제스처용), 본 화면은 폰 (추정)", ""),
    "s_agin": ("agent가 오디오 받는 방법", "• agent가 wakeup에 \"안경 · 목소리 분리 켜고 녹음\" 요청\n• wakeup이 목소리 분리를 거친 <b>1채널 16 kHz</b>를\n  소켓 파이프로 agent에 전달\n• agent 자신은 잡음 처리를 하지 않음", ""),
    "s_tts": ("Bixby 답변 음성 재생", "• 안경의 HFP(통화용 블루투스) 장치를 출력으로 직접 지정 (①)\n• Bixby가 직접 SCO(통화 연결)를 엶 — 블루투스 음성인식 시작 / 통화 장치 지정\n• Glasses Core 재생 기능은 안 씀", ""),
    "s_cam": ("Bixby 카메라 사용", "• 안경 카메라 사용 코드 없음 (wakeup · agent 모두)\n• 안경으로 카메라 기능을 부르면 <b>폰 후면 카메라</b>가 열림", ""),
    "v_goo": ("Google 서버", "Gemini (음성 인식 · 답변 생성)\nrobinfrontend-pa.googleapis.com · gRPC", ""),
    "v_sam": ("Samsung 서버", "Bixby 음성 인식 · 답변 생성", ""),
    # ---------------- 패널 ----------------
    "p_diff": ("Gemini와 Bixby — 같은 점 · 다른 점",
               "<table border='1' cellpadding='4' style='border-collapse:collapse;font-size:11px'>"
               "<tr><th></th><th>Gemini</th><th>Bixby</th></tr>"
               "<tr><td>호출 · 마이크 수신</td><td colspan='2' align='center'>같음 (안경 → Glasses Core)</td></tr>"
               "<tr><td>대화를 여는 쪽</td><td>Glasses Core가 직접</td><td>bixby.wakeup에 넘김</td></tr>"
               "<tr><td>오디오 정리</td><td>Glasses Core 잡음 제거 → 1채널</td><td>4채널 원본 → ARManager가 목소리 분리</td></tr>"
               "<tr><td>호출어 재확인</td><td>서버 쪽 (폰엔 재확인 모델 없음, 추정)</td><td>bixby.wakeup이 폰에서 재확인</td></tr>"
               "<tr><td>agent가 받는 오디오</td><td>—</td><td>wakeup이 목소리 분리한 1채널</td></tr><tr><td>답변 만들기</td><td>Google 앱 + Google 서버</td><td>bixby.agent + Samsung 서버</td></tr>"
               "<tr><td>답변 소리</td><td>블루투스 오디오 (①): 통화 장치가 안경이면 HFP, 아니면 A2DP</td><td>안경 HFP를 직접 지정 (①)</td></tr>"
               "<tr><td>카메라</td><td>Google 앱이 안경 카메라 사용</td><td>안경 카메라 안 씀 (폰 카메라)</td></tr>"
               "</table>", ""),
    "p_pipe": ("입력 · 출력이 지나가는 길 (위에서부터: 보내는 앱 → 폰 안 → 무선 → 안경)",
               "<table border='1' cellpadding='4' style='border-collapse:collapse;font-size:11px'>"
               "<tr><th>구분</th><th>폰 앱 쪽</th><th>폰 안에서 거치는 곳</th><th>안경까지 가는 방식 (메시지 · 압축)</th><th>무선 통로</th><th>쓰는 경우</th></tr>"
               "<tr><td><b>마이크 (입력)</b></td><td>Google 앱 / bixby.wakeup</td><td>Glasses Core가 받아서 오디오 파이프로 나눠줌</td><td>gRPC AudioCapture · Opus 압축</td><td>블루투스 데이터 채널 또는 Wi-Fi</td><td>모든 AI 대화</td></tr>"
               "<tr><td><b>① 블루투스 오디오</b></td><td>일반 앱 · Google 앱 · Bixby</td><td>안드로이드 기본 오디오 (Glasses Core는 감시만)</td><td>블루투스 오디오 규격: A2DP(음악용) / HFP(통화용)</td><td>블루투스 오디오 연결</td><td>음악 · 통화 · Gemini 답변 · Bixby 답변 (기본)</td></tr>"
               "<tr><td><b>② 안경 화면 앱 소리</b></td><td>안경 화면에서 도는 앱</td><td>Glasses Core가 소리를 가로챔 (가상 기기 오디오)</td><td>gRPC AudioPlayback · Opus 압축</td><td>블루투스 데이터 채널 또는 Wi-Fi</td><td>안경 화면용 앱 · Google 앱 일부 설정</td></tr>"
               "<tr><td><b>③ 직접 넣기</b></td><td>허가된 앱</td><td>Glasses Core 전용 기능</td><td>gRPC AudioPlayback</td><td>위와 같음</td><td>사용 앱 미발견</td></tr>"
               "<tr><td><b>④ 효과음 번호</b></td><td>Glasses Core (TinyGemma)</td><td>—</td><td>gRPC 명령 (\"n번 재생\", 소리 데이터 없음)</td><td>위와 같음</td><td>간단 명령 응답</td></tr>"
               "<tr><td><b>카메라 (입력)</b></td><td>Google 앱</td><td>Glasses Core가 받아 풀어서 프레임 전달</td><td>gRPC Camera · HEVC 영상</td><td>블루투스 데이터 채널, 부족하면 Wi-Fi</td><td>AI가 보면서 대답</td></tr>"
               "</table>\n<i>※ gRPC = 안경과 폰이 주고받는 메시지 형식. 블루투스 '데이터 채널'은 파일 전송처럼 데이터를 보내는 통로이고, '오디오 규격(A2DP/HFP)'은 소리 전용 통로.</i>\n"
               "<i>※ 모두 코드 분석 결과이며, 이 폰은 아직 안경과 연결된 적이 없어 실제 동작은 확인 전</i>", ""),
    "p_vd": ("가상 기기(Virtual Device)란?", "안경을 폰에 붙은 <b>'두 번째 기기'</b>(ProjectionDevice)로 등록하는 안드로이드 기능\n화면 · 소리 · 마이크 · 카메라를 한 묶음으로 가짐 → <b>이 기기 소속 앱</b>은 전부 안경 것을 쓰게 됨\n\n<b>앱이 가상 기기 소속이 되는 법</b>\n① 안경 화면(ProjectionDisplay)에 뜬 앱 — 디스플레이 있는 안경 전용\n② 앱이 직접 「ProjectionDevice」를 지정 — 화면 없이도 가능\n\n<b>소속 앱이 얻는 것</b>\n• 소리 → Glasses Core가 가로채 gRPC로 안경에 (출력 ②)\n• 마이크 → 안경 마이크 소리를 넣어줌 (16 kHz 1채널)\n• 카메라 → 표준 카메라 API로 열면 안경 카메라 (경로 B, 최대 약 1024×768)\n\n<b>카메라 경로 3가지</b>\nA. AI 대화 중: Google 앱 → 전용 기능 → 영상 프레임 (위 ⑥) ← 기본\nB. 가상 기기 카메라: 일반 앱 호환용 통로\nC. 「사진 찍어」: 안경이 촬영 → 파일로 폰에 전송 → ARManager 보정 → 갤러리\n\n<b>B를 실제로 쓰는 곳</b>\n• Google 앱: 서버 플래그(기본 꺼짐)를 켤 때만 가상 카메라 사용\n• Bixby · ARManager · 구글 번역: 안 씀 (번역 앱은 카메라 코드 없음, 안경 연동은 음성 통역 + 자막뿐)\n• <b>디스플레이 없는 안경</b>: ①이 불가능 → B · ②는 거의 안 쓰일 것 (가상 기기 생성 여부 확인 필요)", ""),
    "p_open": ("확인 필요", "<b>질문 사항 (안경 연결 후 확인)</b>  — 인수인계: HANDOFF.md · 확인표: logcat-checklist.md\n1. <b>Bixby는 안경 카메라를 안 쓰는지</b>  코드: 안경 카메라 코드 없음 → 폰 후면 카메라\n   확인: Bixby 「이거 뭐야?」 → dumpsys media.camera (폰 카메라인지) · 안경 표시등\n2. <b>Gemini가 가상 기기를 쓰는지</b>  코드 기본: 카메라 A(전용 v1) · B는 플래그 꺼짐\n   확인: logcat 「takeProjectedSnapshot」=A(v1) · 「Starting virtual camera」=B · dumpsys virtualdevice\n3. <b>답변 소리 통로</b>  코드: Gemini는 A2DP 가능성 큼 (통화 장치를 설정하는 쪽이 없음) · Bixby는 직접 SCO\n   확인: 답변 중 dumpsys audio (장치 타입 · 통화 장치를 누가 설정했는지)\n4. <b>Gemini 카메라가 시작 때 바로 켜지는지</b>  시작 시 켜기(이 폰 설정 켜짐) vs 시각 질문 감지 시\n   확인: Live 시작 후 침묵 → 표시등 · 「이거 뭐야?」 → 표시등\n5. <b>전송 방식 · 기종</b>  블루투스 데이터 채널 vs Wi-Fi · 기종 프로필\n   확인: glasses.core preferences content query · 카메라 켤 때 Wi-Fi 로그\n6. <b>디스플레이 없는 안경에서 가상 기기 · Bixby 투명 창 생성 여부</b>  (생기면 ② · B 가능)\n   확인: 연결 직후 dumpsys virtualdevice · Bixby 대화 중 dumpsys activity activities\n7. <b>음악 · 통화 중 호출</b>  Gemini: 음악 멈춤 ✔ · Bixby/통화 중 미확인 · 재생 버튼 시 안경으로 음악 전환\n   확인: 음악 중 Bixby 호출 · 통화 중 호출 · dumpsys audio 포커스 기록\n8. <b>번역</b>  「보고 있는 거 번역해줘」 → Gemini 카메라 · 「대화 통역해줘」 → 번역 앱 음성 모드\n9. <b>서버 업로드 형식 · 내 목소리 검사</b>  코드 기본: PCM 16 kHz · 안경 호출어는 목소리 검사 안 함\n   확인: logcat 「ASR audio encoding」 · 「enforceSpeakerId」 줄", ""),
}
