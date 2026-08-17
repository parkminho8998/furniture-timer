# Day 16 — Skills: 재사용 가능한 작업 패키지

## 오늘의 목표

- Skill과 슬래시 커맨드의 차이를 안다
- 자동으로 발동하는 Skill을 만든다
- `description` 이 Skill의 성패를 가르는 이유를 이해한다

## 이론 (20분)

### Skill이란

슬래시 커맨드는 **내가 호출**합니다. Skill은 **Claude가 판단해서 스스로 불러옵니다.**

```
사용자: "이 엑셀 파일 정리해줘"
  → Claude가 xlsx Skill 의 description 을 보고 "이거다" 판단
  → Skill 지침을 읽고 그대로 수행
```

Skill은 폴더 단위라 **참고 파일, 스크립트, 템플릿을 같이 묶을 수 있습니다.**

### 구조

```
.claude/skills/
  api-endpoint/
    SKILL.md              ← 필수. 지침 본문
    templates/
      controller.ts.tmpl  ← 참고 템플릿
    scripts/
      scaffold.sh         ← 실행 가능한 도구
```

`SKILL.md`:

```markdown
---
name: api-endpoint
description: 새 REST API 엔드포인트를 우리 팀 규약대로 추가할 때 사용. 컨트롤러, 서비스, 라우트 등록, 테스트, OpenAPI 스펙까지 한 세트로 만든다. "API 추가", "엔드포인트 만들어", "라우트 추가" 요청에 사용.
---

# API 엔드포인트 추가

## 절차

1. `src/routes/` 에서 기존 라우트 패턴을 먼저 읽는다
2. `templates/controller.ts.tmpl` 을 참고해 컨트롤러 생성
3. 서비스 계층 분리 (컨트롤러에 비즈니스 로직 금지)
4. `src/routes/index.ts` 에 등록
5. 통합 테스트 작성
6. `openapi.yaml` 갱신

## 우리 팀 규약

- 에러는 `AppError` 로만 던진다. 직접 `throw new Error` 금지
- 응답은 항상 `{ data, meta }` 형태로 감싼다
- 인증이 필요한 라우트는 `requireAuth` 미들웨어 필수
```

### description 이 전부다

**Skill이 발동하지 않는 이유의 99%는 description 이 부실해서입니다.**

나쁨:
```yaml
description: API 관련 작업을 도와줍니다
```
→ Claude가 언제 써야 할지 모릅니다.

좋음:
```yaml
description: 새 REST API 엔드포인트를 팀 규약대로 추가할 때 사용. 컨트롤러/서비스/라우트등록/테스트/OpenAPI 를 한 세트로 만든다. "API 추가", "엔드포인트 만들어", "라우트 추가" 같은 요청에 사용. 기존 엔드포인트 수정에는 쓰지 않는다.
```
→ **무엇을 / 언제 / 어떤 표현일 때 / 언제는 안 쓰는지** 가 다 있습니다.

description 작성 공식:

```
[무엇을 하는지]. [구체적 산출물]. [발동 트리거가 되는 사용자 표현들]. [쓰지 않는 경우].
```

### 커맨드 vs Skill 선택

| | 슬래시 커맨드 | Skill |
|---|---|---|
| 발동 | 내가 `/명령` | Claude가 자동 판단 |
| 구성 | 파일 1개 | 폴더 (파일·스크립트 포함) |
| 적합 | 내가 언제 쓸지 아는 절차 | 상황이 오면 항상 적용돼야 하는 지식 |

**"매번 설명하기 귀찮은 팀 규약"은 Skill이 맞습니다.**

## 실습 (40분)

### 1. 첫 Skill 만들기 (20분)

이 repo에 "React 컴포넌트 추가" Skill을 만듭니다.

```
.claude/skills/react-component/SKILL.md 를 만들어줘.

목적: 이 프로젝트에 새 React 컴포넌트를 추가할 때 쓰는 Skill

description 은 아래 공식으로 써줘:
[무엇을] [산출물] [발동 트리거 표현들] [쓰지 않는 경우]

본문에는 이 프로젝트의 기존 컴포넌트를 먼저 조사해서,
실제 코드에서 발견한 패턴을 규약으로 적어줘:
- 파일 위치와 이름 규칙
- props 타입 정의 방식
- 스타일링 방식
- export 방식

추측하지 말고 실제 코드를 읽고 써줘.
```

생성된 `SKILL.md` 를 열어 **description 을 직접 읽어보세요.**
"이걸 보고 Claude가 언제 써야 할지 알 수 있나?" 를 기준으로 판단합니다.

### 2. 발동 테스트 (10분)

```
/clear
```

Skill 이름을 언급하지 **않고** 자연스럽게 요청합니다.

```
타이머 남은 시간을 원형 프로그레스 바로 보여주는 컴포넌트를 추가해줘
```

Skill이 발동했는지 확인하세요. 안 됐다면 description 을 고칩니다:

```
방금 요청에 react-component Skill 이 발동하지 않았어.
description 에 어떤 표현을 추가하면 발동할지 분석해서 고쳐줘.
```

### 3. 참고 파일 붙이기 (10분)

```
.claude/skills/react-component/ 에 templates/Component.tsx.tmpl 을 추가해줘.
이 프로젝트의 기존 컴포넌트 스타일을 따르는 빈 템플릿으로.

그리고 SKILL.md 본문에서 이 템플릿을 참고하라고 명시해줘.
```

## 체크포인트

- [ ] `.claude/skills/react-component/SKILL.md` 가 있다
- [ ] description 에 무엇을/언제/트리거표현/예외 4요소가 있다
- [ ] Skill 이름을 말하지 않아도 자동 발동하는 걸 확인했다
- [ ] Skill 폴더에 템플릿 파일이 들어있다

## 회사 적용

**팀에서 가장 자주 설명하는 것**을 Skill로 만드세요. 후보:

- 새 API 엔드포인트 추가 절차
- DB 마이그레이션 작성 규칙
- 로깅/모니터링 계측 붙이는 법
- 새 화면 추가 시 라우팅·권한 체크·i18n 등록 절차

만드는 요령: 먼저 Claude에게 조사시키세요.

```
최근 3개월 커밋에서 새 엔드포인트를 추가한 PR 을 찾아서,
공통으로 거치는 단계를 추출해줘. 그걸 Skill 로 만들자.
```

**실제 코드에서 추출한 규약**이라 문서보다 정확합니다.

## 더 읽을거리

- Agent Skills: https://code.claude.com/docs/en/skills
