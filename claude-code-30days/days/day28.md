# Day 28 — Week 4 복습 + 미니 프로젝트

## 오늘의 목표

- 4주차의 고급 기법을 하나의 자동화 파이프라인으로 묶는다
- 30일 과정의 마지막 기술 실습을 완성한다

## 이론 (20분) — 자가 점검

1. 큰 명령 출력을 컨텍스트에 안 넣는 방법은? → Day 22
2. PROGRESS.md 기법이 해결하는 문제는? → Day 22
3. worktree가 브랜치 전환보다 나은 점은? → Day 23
4. 병렬화가 손해인 경우 4가지는? → Day 23
5. Claude Code on the web에서 커밋을 안 하면 어떻게 되나? → Day 24
6. CI 자동화에서 fork PR을 걸러야 하는 이유는? → Day 24
7. `claude -p` 는 무엇인가? → Day 25
8. `--dangerously-skip-permissions` 를 쓸 수 있는 유일한 상황은? → Day 25
9. "Claude가 읽은 것은 ___된다" → Day 26
10. 보안 deny 목록의 4개 카테고리는? → Day 26
11. 팀 도입 실패 5패턴 중 3개는? → Day 27
12. CLAUDE.md가 낡으면 생기는 문제는? → Day 27

### 4주차 핵심 정리

> **혼자 빠른 것에서, 팀이 안전하게 빠른 것으로.**

- 컨텍스트를 자원으로 설계 (Day 22)
- 여러 작업을 동시에 (Day 23)
- 사람 없이도 도는 자동화 (Day 24, 25)
- 그 자동화의 권한 경계 (Day 26)
- 팀 전체로 확산 (Day 27)

**4주차의 모든 내용에 "권한을 좁혀라"가 깔려 있습니다.**
자동화의 속도는 권한 설계가 받쳐줄 때만 안전합니다.

## 실습 (40분) — 미니 프로젝트

### 과제: 자동 코드 품질 리포트 파이프라인

4주차 기법을 전부 써서 하나의 자동화를 완성합니다.

#### 단계 1 — 준비 (5분)

```
/clear
```

```bash
git switch -c feat/quality-report
```

#### 단계 2 — PROGRESS 파일 (Day 22)

```
claude-code-30days/PROGRESS-quality.md 를 만들어줘.

목표: 이 repo 의 코드 품질 리포트를 자동 생성하는 파이프라인

계획을 4단계 이하로 세우고, 각 단계 상태/결정사항/다음할일 섹션 포함.
아직 구현은 하지 마.
```

#### 단계 3 — 리포트 스크립트 (Day 25)

```
claude-code-30days/scripts/quality-report.sh 를 만들어줘.

동작:
1. 아래 정보를 수집해서 /tmp 의 파일에 저장 (컨텍스트에 붓지 말 것)
   - 파일별 줄 수 상위 10개
   - TODO/FIXME 개수와 위치
   - 테스트 파일이 없는 소스 파일 목록
   - 최근 30일 커밋 수
2. 수집한 파일들을 claude -p 로 넘겨서 마크다운 리포트 생성
3. 결과를 claude-code-30days/quality-report.md 로 저장

- claude 명령 없으면 안내하고 종료
- --allowedTools 로 Read, Grep 만 허용
- 실행 권한 부여
```

돌려보기:
```bash
./claude-code-30days/scripts/quality-report.sh
```

생성된 리포트를 읽어보세요.

#### 단계 4 — 보안 검토 (Day 26)

```
security-reviewer 서브에이전트로 방금 만든 스크립트를 검토해줘.

특히:
- 비밀값이 리포트에 섞여 들어갈 경로가 있는지
- 외부로 데이터를 보내는 경로가 있는지
- 권한이 필요 이상으로 넓은지
```

지적된 것을 고치세요.

#### 단계 5 — CI 연결 (Day 24)

```
.github/workflows/quality-report.yml 을 만들어줘.

- 매주 월요일 09:00 KST 실행 + 수동 실행 가능
- quality-report.sh 를 돌리고 결과를 아티팩트로 업로드
- permissions 는 contents: read 만
- ANTHROPIC_API_KEY 는 secrets 에서
- fork 에서는 실행 안 되게

각 설정의 이유를 주석으로 달아줘.
```

**자동 커밋이나 자동 PR은 넣지 마세요.** 아티팩트까지가 안전선입니다.

#### 단계 6 — PROGRESS 갱신 & 커밋

```
PROGRESS-quality.md 를 최종 상태로 갱신하고,
지금까지 변경사항을 의미 단위로 나눠 커밋해줘. push 는 하지 마.
```

#### 단계 7 — 기록

```
claude-code-30days/progress.md 맨 아래에 Week 4 완료를 기록해줘.
- 만든 것
- 4주차에서 가장 실무에 쓸 것 같은 기법
- 아직 이해 안 되는 것: (직접 채움)
```

## 체크포인트

- [ ] `quality-report.sh` 가 실제로 리포트를 생성한다
- [ ] 큰 출력을 파일로 우회했다 (컨텍스트에 안 부었다)
- [ ] 보안 검토를 거쳤다
- [ ] CI 워크플로에 자동 커밋/머지가 없다
- [ ] PROGRESS 파일로 작업을 추적했다

## 회사 적용

이 파이프라인을 회사 repo에 맞게 바꾸면 바로 쓸 수 있습니다.

바꿀 것:
- 수집 항목을 팀이 신경 쓰는 지표로 (커버리지, 순환복잡도, 의존성 취약점)
- 결과를 Slack 채널에 게시 (아티팩트 대신)
- 리포트 프롬프트에 팀 코딩 표준을 넣기

**단, 첫 달은 아티팩트로만 두세요.** Slack에 자동 게시했다가
품질 낮은 리포트가 매주 올라오면 도입 자체가 부정적으로 인식됩니다.

## 더 읽을거리

- SDK: https://code.claude.com/docs/en/sdk/sdk-overview
- GitHub Actions: https://code.claude.com/docs/en/github-actions
