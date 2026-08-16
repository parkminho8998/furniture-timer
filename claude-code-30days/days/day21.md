# Day 21 — Week 3 복습 + 미니 프로젝트

## 오늘의 목표

- 커스터마이징 도구 5가지를 하나의 세트로 묶는다
- "우리 팀 전용 Claude Code 환경"을 실제로 구성한다

## 이론 (20분) — 자가 점검

1. 슬래시 커맨드와 Skill의 발동 방식 차이는? → Day 15, 16
2. `$ARGUMENTS` 는 무엇인가? → Day 15
3. Skill이 발동하지 않을 때 가장 먼저 고칠 것은? → Day 16
4. description 작성 4요소는? → Day 16
5. 서브에이전트가 컨텍스트를 절약하는 원리는? → Day 17
6. 위임하면 **손해**인 경우 3가지는? → Day 17
7. `tools` 필드로 무엇을 할 수 있나? → Day 17
8. Hook이 CLAUDE.md 지시보다 확실한 이유는? → Day 18
9. PreToolUse 훅에서 exit code 2의 의미는? → Day 18
10. 설정 파일 4계층 중 가장 우선순위가 높은 것은? → Day 19
11. permissions 세 목록의 우선순위는? → Day 19
12. 프롬프트 인젝션이란? 방어 방법 2가지는? → Day 20

### 3주차 핵심 정리

> **커스터마이징의 목적은 "매번 설명하지 않기"다.**

각 도구가 답하는 질문:

| 도구 | 답하는 질문 |
|---|---|
| 슬래시 커맨드 | "이 절차를 또 타이핑하기 싫다" |
| Skill | "이 규약을 매번 설명하기 싫다" |
| 서브에이전트 | "이 조사로 컨텍스트를 낭비하기 싫다" |
| Hook | "이걸 잊는 일이 없었으면 좋겠다" |
| settings.json | "위험한 걸 아예 못 하게 하고 싶다" |

**선택 기준**: 잊으면 안 되는 건 Hook, 알아서 적용돼야 하면 Skill,
내가 부를 거면 커맨드, 못 하게 막을 거면 settings.

## 실습 (40분) — 미니 프로젝트

### 과제: 이 repo의 `.claude/` 완성하기

3주차 도구를 전부 써서 하나의 일관된 개발 환경을 만듭니다.

#### 목표 구조

```
.claude/
  settings.json          팀 공유 설정 (권한 + 훅)
  settings.local.json    개인 설정 (gitignore)
  commands/
    pr-ready.md
    explain.md
    tdd.md
    review-strict.md
  skills/
    react-component/
      SKILL.md
      templates/Component.tsx.tmpl
  agents/
    security-reviewer.md
  hooks/
    block-dangerous.sh
CLAUDE.md
```

#### 단계 1 — 현재 상태 점검 (10분)

```
.claude/ 폴더의 현재 상태를 정리해서 보여줘.
위 목표 구조와 비교해서 빠진 게 뭔지 표로 알려줘.
```

빠진 것을 Day 15~19를 참고해 채우세요.

#### 단계 2 — 일관성 검토 (10분)

각 조각이 서로 충돌하지 않는지 확인합니다.

```
.claude/ 안의 모든 설정을 읽고 아래를 점검해줘:

1. settings.json 의 deny 목록과 커맨드/Skill 이 요구하는 도구가 충돌하는가
2. 훅이 걸린 도구와 서브에이전트의 tools 제한이 모순되는가
3. CLAUDE.md 의 지시와 Skill 의 지침이 상충하는가
4. 같은 내용이 여러 곳에 중복 정의돼 있는가

문제가 있으면 어떻게 고칠지 제안해줘.
```

#### 단계 3 — 새 커맨드 하나 (10분)

3주차 내용을 종합한 커맨드를 하나 더 만듭니다.

```
.claude/commands/ship.md 를 만들어줘.

$ARGUMENTS 로 받은 작업 설명에 대해, 다음 절차를 순서대로 수행:
1. 계획 세우기 (독립 커밋 가능한 단계로, 각 diff 100줄 이하)
2. 각 단계마다: 테스트 먼저 → 실패 확인 → 구현 → 통과 확인 → 커밋
3. 전체 완료 후 security-reviewer 서브에이전트로 검토
4. /pr-ready 와 같은 최종 점검
5. PR 본문 초안 작성 (push 는 하지 말 것)

각 단계 사이에 사용자 확인을 받아. 한 번에 다 하지 마.
frontmatter 에 description 넣어줘.
```

#### 단계 4 — 실제로 써보기 (10분)

```
/ship 타이머에 소리 켜기/끄기 토글 추가
```

전체 절차가 도는지 확인하세요. 중간에 이상하면 `Esc` 로 끊고 커맨드를 고칩니다.

#### 단계 5 — 기록

```
claude-code-30days/progress.md 에 오늘 날짜로 Week 3 완료를 기록해줘.
- 만든 커스터마이징 목록
- 가장 유용했던 것과 그 이유
- 회사에 적용할 우선순위 3개: (직접 채움)
```

## 체크포인트

- [ ] `.claude/` 목표 구조가 완성됐다
- [ ] 설정 간 충돌이 없다는 걸 검토했다
- [ ] `/ship` 커맨드가 실제로 동작한다
- [ ] `.claude/settings.local.json` 은 gitignore 되어 있다

## 회사 적용

이번 주 결과물을 팀 repo에 옮길 때 순서:

1. **CLAUDE.md 부터** — 가장 효과 크고 위험 없음
2. **settings.json 의 deny** — 안전장치, 반대할 사람 없음
3. **슬래시 커맨드 1~2개** — 팀이 자주 하는 절차
4. **Hook** — 마지막. 남의 머신에서 실행되므로 리뷰 필요

한 번에 다 올리지 말고 **PR을 나눠서** 올리세요.
각각의 가치를 팀이 체감해야 정착합니다.

## 더 읽을거리

- 설정 총정리: https://code.claude.com/docs/en/settings
