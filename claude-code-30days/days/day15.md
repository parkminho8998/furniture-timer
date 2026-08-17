# Day 15 — 슬래시 커맨드 만들기

## 오늘의 목표

- 반복하는 프롬프트를 슬래시 커맨드로 만든다
- 인자(`$ARGUMENTS`)를 받는 커맨드를 작성한다
- 팀과 공유하는 커맨드와 개인 커맨드를 구분한다

## 이론 (20분)

### 슬래시 커맨드란

`.claude/commands/` 에 마크다운 파일을 두면 그 파일 이름이 슬래시 커맨드가 됩니다.
파일 내용이 프롬프트로 들어갑니다.

```
.claude/commands/review.md   →  /review
.claude/commands/fix-lint.md →  /fix-lint
```

### 위치

| 경로 | 범위 | 커밋 |
|---|---|---|
| `<repo>/.claude/commands/` | 이 프로젝트, 팀 공유 | **함** |
| `~/.claude/commands/` | 내 모든 프로젝트 | 안 함 |

### 기본 형태

`.claude/commands/pr-ready.md`:

```markdown
---
description: PR 올리기 전 최종 점검
---

현재 브랜치를 main 과 비교해서 PR 준비 상태를 점검해줘.

1. `npm run lint` 와 `npx tsc --noEmit` 을 돌려서 통과하는지 확인
2. `npm test` 를 돌려서 전부 통과하는지 확인
3. 변경사항 중 디버그 코드(console.log, // DEBUG, .only)가 남아있는지 검사
4. 커밋 메시지가 Conventional Commits 형식인지 확인

각 항목을 통과/실패로 표시하고, 실패한 게 있으면 고쳐줘.
```

이제 `/pr-ready` 한 번이면 매번 4가지를 설명할 필요가 없습니다.

### 인자 받기

`$ARGUMENTS` 는 커맨드 뒤에 붙인 텍스트로 치환됩니다.

`.claude/commands/explain.md`:

```markdown
---
description: 특정 파일이나 함수를 깊이 설명
---

$ARGUMENTS 에 대해 설명해줘.

- 무엇을 하는 코드인지
- 왜 이렇게 짜여 있는지 (히스토리를 git log 로 확인)
- 호출하는 쪽과 호출당하는 쪽
- 수정할 때 주의할 점

추측하지 말고 코드와 커밋 히스토리를 근거로만 말해줘.
```

사용: `/explain src/utils/formatTime.ts`

번호 인자도 됩니다: `$1`, `$2`.

### 유용한 프론트매터

```markdown
---
description: 한 줄 설명 (커맨드 목록에 표시됨)
allowed-tools: Bash(npm test:*), Bash(git diff:*), Read, Grep
model: claude-sonnet-5
---
```

- `allowed-tools` — 이 커맨드 실행 중에만 자동 허용할 도구
- `model` — 간단한 커맨드는 빠른 모델로 지정 가능

### 커맨드로 만들 가치가 있는 것

- **3번 이상 반복해서 타이핑한 프롬프트**
- 팀 규칙이 들어간 절차 (배포 전 체크, PR 템플릿 채우기)
- 여러 단계를 순서대로 밟아야 하는 작업

한 번 쓸 프롬프트는 커맨드로 만들지 마세요. 관리 비용만 늘어납니다.

## 실습 (40분)

### 1. 첫 커맨드 (10분)

```
.claude/commands/pr-ready.md 를 만들어줘.

내용: 현재 브랜치를 main 과 비교해서 PR 준비 상태를 점검
1. lint 와 타입체크 통과 확인
2. 테스트 전부 통과 확인
3. 디버그 코드(console.log, // DEBUG, .only, .skip) 잔존 검사
4. 커밋 메시지가 Conventional Commits 형식인지

각 항목 통과/실패 표시하고, 실패한 건 고치기.
프론트매터에 description 을 넣어줘.
```

만든 뒤 실행:

```
/pr-ready
```

### 2. 인자 받는 커맨드 (15분)

```
.claude/commands/explain.md 를 만들어줘.

$ARGUMENTS 로 받은 파일이나 함수에 대해:
- 무엇을 하는지
- 왜 이렇게 짜여 있는지 (git log 로 히스토리 확인)
- 호출 관계
- 수정 시 주의점

추측 금지, 코드와 커밋 근거만.
```

실행:

```
/explain src/utils/formatTime.ts
```

### 3. 나만의 커맨드 만들기 (15분)

지난 2주간 **반복해서 타이핑한 프롬프트**를 떠올려 커맨드로 만드세요.
후보:

**`/plan-it`** — Day 8의 계획 프롬프트
```
.claude/commands/plan-it.md 를 만들어줘.
$ARGUMENTS 작업에 대해, 코드는 짜지 말고 독립 커밋 가능한 5단계 이하 계획을 세우게.
각 단계는 diff 100줄 이하. 무엇을/어떤 파일을/어떻게 검증하는지 포함.
```

**`/review-strict`** — Day 12의 리뷰 프롬프트
```
.claude/commands/review-strict.md 를 만들어줘.
버그 > 관례 불일치 > 누락 테스트 순으로만 리뷰.
스타일/네이밍 지적 금지. 확신 없으면 표시. 억지로 찾지 말 것.
```

**`/tdd`** — Day 9의 TDD 프롬프트
```
.claude/commands/tdd.md 를 만들어줘.
$ARGUMENTS 기능에 대해 테스트 먼저 쓰고, 실패 확인 후 구현.
테스트 수정/skip/하드코딩 금지 규칙 포함.
```

만든 뒤 `/help` 나 `/` 입력으로 목록에 뜨는지 확인하세요.

## 체크포인트

- [ ] `.claude/commands/` 에 커맨드 3개 이상이 있다
- [ ] `$ARGUMENTS` 를 쓰는 커맨드를 만들었다
- [ ] `/` 를 입력하면 만든 커맨드가 목록에 뜬다
- [ ] 각 커맨드에 `description` 프론트매터가 있다

## 회사 적용

**팀 커맨드를 repo에 커밋하면 팀 전체가 같은 절차를 씁니다.**

회사에서 가치 높은 커맨드 후보:

- `/deploy-check` — 배포 전 팀 체크리스트
- `/ticket <번호>` — 티켓 번호로 관련 코드 찾고 작업 계획 세우기
- `/onboard <모듈명>` — 신규 입사자용 모듈 설명
- `/incident` — 장애 대응 절차 (로그 확인 → 원인 후보 → 완화안)

`/deploy-check` 같은 건 시니어가 만들면 주니어의 실수를 구조적으로 막습니다.

## 더 읽을거리

- 슬래시 커맨드: https://code.claude.com/docs/en/slash-commands
