# Claude Code 30일 마스터 플랜

매일 아침 카카오톡으로 그날의 주제가 도착하고, 회사에서 엔터프라이즈 계정으로 바로 실습하는 30일 커리큘럼입니다.

- **하루 분량**: 60분 (이론 20분 + 실습 40분)
- **실습 구조**: 안전한 연습장(이 repo)에서 먼저 → 같은 기법을 회사 코드에 적용
- **진행 방식**: 평일 기준 30일 (주말 자동 건너뜀, 설정으로 변경 가능)

---

## 커리큘럼 개요

| 주차 | 테마 | Day |
|---|---|---|
| Week 1 | 기초 체력 — 설치·대화·파일·검색·권한·메모리 | [1](days/day01.md) [2](days/day02.md) [3](days/day03.md) [4](days/day04.md) [5](days/day05.md) [6](days/day06.md) [7](days/day07.md) |
| Week 2 | 실전 개발 워크플로우 — 계획·TDD·디버깅·Git·리뷰·리팩터링 | [8](days/day08.md) [9](days/day09.md) [10](days/day10.md) [11](days/day11.md) [12](days/day12.md) [13](days/day13.md) [14](days/day14.md) |
| Week 3 | 커스터마이징 — 커맨드·스킬·서브에이전트·훅·설정·MCP | [15](days/day15.md) [16](days/day16.md) [17](days/day17.md) [18](days/day18.md) [19](days/day19.md) [20](days/day20.md) [21](days/day21.md) |
| Week 4 | 고급 & 팀 적용 — 컨텍스트·병렬화·CI·SDK·보안·표준화 | [22](days/day22.md) [23](days/day23.md) [24](days/day24.md) [25](days/day25.md) [26](days/day26.md) [27](days/day27.md) [28](days/day28.md) |
| 마무리 | 나만의 워크플로우 설계 + 캡스톤 | [29](days/day29.md) [30](days/day30.md) |

각 Day 문서는 동일한 형식입니다:

1. **오늘의 목표** — 끝나고 나면 할 수 있게 되는 것
2. **이론 (20분)** — 개념과 왜 그렇게 동작하는지
3. **실습 (40분)** — 이 repo에서 손으로 따라하는 단계별 과제
4. **체크포인트** — 스스로 확인하는 질문
5. **회사 적용** — 내일 업무에 바로 쓰는 법
6. **더 읽을거리** — 공식 문서 링크

---

## 카카오톡 알림 설정 (최초 1회, 약 10분)

카카오 "나에게 보내기(memo)" API를 씁니다. 사업자등록·채널 개설 불필요, 무료입니다.

### 1. Kakao Developers 앱 만들기

1. https://developers.kakao.com → 로그인 → **내 애플리케이션 → 애플리케이션 추가하기**
2. 앱 이름 아무거나 (예: `claude-code-30days`)
3. **앱 설정 → 앱 키**에서 **REST API 키** 복사 → 나중에 `KAKAO_REST_API_KEY`로 씀
4. **제품 설정 → 카카오 로그인** → 활성화 **ON**
5. 같은 화면의 **Redirect URI**에 `https://localhost:3000/oauth` 등록
6. **제품 설정 → 카카오 로그인 → 동의항목** → `카카오톡 메시지 전송 (talk_message)` 을 **선택 동의**로 설정

### 2. Refresh Token 발급

로컬 터미널에서 (이 repo를 clone 한 뒤):

```bash
python3 claude-code-30days/notify/get_refresh_token.py
```

스크립트가 REST API 키를 물어보고, 브라우저에서 열 URL을 출력합니다.
로그인·동의 후 리다이렉트된 주소창의 `?code=` 값을 붙여넣으면
**refresh token**을 출력해 줍니다. (유효기간 약 60일, 사용할 때마다 자동 갱신됨)

### 3. GitHub Secrets 등록

repo → **Settings → Secrets and variables → Actions → New repository secret**

| 이름 | 값 |
|---|---|
| `KAKAO_REST_API_KEY` | 1번에서 복사한 REST API 키 |
| `KAKAO_REFRESH_TOKEN` | 2번에서 받은 refresh token |

그리고 **Variables** 탭에 (선택):

| 이름 | 기본값 | 설명 |
|---|---|---|
| `PLAN_START_DATE` | 워크플로 첫 실행일 | `YYYY-MM-DD`. 커리큘럼 Day 1 날짜 |
| `PLAN_WEEKDAYS_ONLY` | `true` | `false`로 두면 주말에도 진행 |
| `PLAN_BRANCH` | `main` | 카톡 링크가 가리킬 브랜치 |

### 4. 스케줄 확인

`.github/workflows/kakao-daily.yml` 이 **평일 오전 9시(KST)** 에 발송합니다.
시간을 바꾸려면 cron 값을 수정하세요 (UTC 기준이라 KST − 9시간):

```yaml
- cron: "0 0 * * 1-5"   # 09:00 KST 평일
```

### 5. 테스트 발송

repo → **Actions → Daily Claude Code Lesson → Run workflow** 로 수동 실행해 보세요.
`day` 입력란에 숫자를 넣으면 그 날짜 강의를 강제로 보냅니다 (스케줄 무관).

---

## 로컬에서 직접 보내보기

```bash
export KAKAO_REST_API_KEY=xxxx
export KAKAO_REFRESH_TOKEN=yyyy
python3 claude-code-30days/notify/kakao_send.py --day 1
```

`--dry-run` 을 붙이면 카톡을 실제로 보내지 않고 메시지 본문만 출력합니다.

---

## 진도 기록

`progress.md` 에 매일 배운 것과 막힌 것을 한 줄씩 적으세요.
Day 29에서 이 기록을 근거로 본인 워크플로우를 설계합니다.
