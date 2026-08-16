# Day 19 — settings.json 완전 정복

## 오늘의 목표

- 설정 파일의 계층과 우선순위를 안다
- 권한, 환경변수, 모델, 상태줄을 설정한다
- 팀 공유 설정과 개인 설정을 분리한다

## 이론 (20분)

### 설정 파일 계층

우선순위가 **낮은 것 → 높은 것** 순서:

| 파일 | 범위 | 커밋 |
|---|---|---|
| `~/.claude/settings.json` | 내 모든 프로젝트 | 안 함 |
| `<repo>/.claude/settings.json` | 이 프로젝트, 팀 공유 | **함** |
| `<repo>/.claude/settings.local.json` | 이 프로젝트, 나만 | 안 함 (gitignore) |
| 엔터프라이즈 관리 정책 | 조직 전체 | 관리자 전용 |

**엔터프라이즈 정책이 가장 강합니다.** 회사 설정으로 막힌 건 로컬에서 못 풉니다.

### 주요 항목

```json
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Bash(npm test:*)",
      "Bash(npm run lint:*)",
      "Bash(npx tsc --noEmit)"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(git push --force:*)",
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)"
    ],
    "ask": [
      "Bash(git push:*)"
    ]
  },

  "env": {
    "NODE_ENV": "development"
  },

  "model": "claude-opus-5",

  "hooks": { },

  "statusLine": {
    "type": "command",
    "command": "echo \"$(git branch --show-current 2>/dev/null)\""
  }
}
```

### permissions 문법

- `Bash(npm test)` — 정확히 이 명령만
- `Bash(npm test:*)` — `npm test` 로 시작하는 모든 명령
- `Read(./.env)` — 특정 파일 읽기
- `Read(./secrets/**)` — 경로 패턴
- `Edit(src/**)` — 편집 대상 제한

세 목록의 우선순위: **deny > ask > allow**

### deny 에 꼭 넣을 것

```json
"deny": [
  "Read(./.env)",
  "Read(./.env.*)",
  "Read(**/*.pem)",
  "Read(**/id_rsa*)",
  "Read(**/credentials*)",
  "Bash(rm -rf:*)",
  "Bash(git push --force:*)",
  "Bash(curl:*)"
]
```

비밀값 파일을 deny 하면 **실수로 컨텍스트에 들어가는 사고**를 막습니다.
컨텍스트에 들어간 비밀값은 대화 로그에 남습니다.

### allow 에 넣어도 되는 것의 기준

**되돌릴 수 있고, 데이터를 밖으로 안 보내는 명령**만 넣으세요.

넣어도 됨: `git status`, `git diff`, `git log`, `ls`, `npm test`, `npm run lint`, `tsc --noEmit`
넣지 말 것: `git push`, `rm`, `curl`, `npm publish`, `docker`, 배포 스크립트

### 상태줄

```json
"statusLine": {
  "type": "command",
  "command": "~/.claude/statusline.sh"
}
```

브랜치, 모델, 컨텍스트 사용률 등을 표시할 수 있습니다.
`/statusline` 커맨드로 대화식 설정도 가능합니다.

## 실습 (40분)

### 1. 현재 설정 점검 (10분)

```
/permissions
```

Day 5에서 만든 allowlist를 확인하고, 위험한 게 들어있는지 봅니다.

```
현재 .claude/settings.json 의 permissions 를 검토해줘.
allow 목록에 "되돌릴 수 없거나 데이터를 외부로 보내는" 명령이 있으면 지적해줘.
```

### 2. 팀 설정 완성 (15분)

```
.claude/settings.json 을 정리해줘.

permissions.allow — 안전한 읽기/검증 명령만:
  git status, git diff:*, git log:*, ls:*, npm test:*, npm run lint:*, npm run build:*, npx tsc --noEmit

permissions.ask — 확인이 필요한 것:
  git push:*, git commit:*

permissions.deny — 절대 금지:
  rm -rf:*, git push --force:*, git reset --hard:*,
  .env 및 .env.* 읽기, *.pem, id_rsa*, credentials* 읽기

model 은 지정하지 말고 (사용자 선택 존중),
기존 hooks 설정은 유지해줘.
```

### 3. 개인 설정 분리 (10분)

```
.claude/settings.local.json 을 만들어줘.
내 개인 취향 설정만: env 에 아무 개인 변수, 그리고 내가 추가로 허용한 명령.

그리고 .gitignore 에 .claude/settings.local.json 이 들어있는지 확인하고,
없으면 추가해줘.
```

### 4. 상태줄 (5분)

```
/statusline
```

또는:

```
현재 브랜치, 현재 디렉터리 이름을 보여주는 상태줄을 설정해줘.
```

## 체크포인트

- [ ] 설정 파일 4계층과 우선순위를 안다
- [ ] `.claude/settings.json` 에 allow/ask/deny 가 정리돼 있다
- [ ] `.env` 등 비밀값 파일이 deny 에 들어있다
- [ ] `.claude/settings.local.json` 이 gitignore 되어 있다

## 회사 적용

### 팀 표준 설정 배포

`.claude/settings.json` 을 repo에 커밋하면 팀 전체가 같은 안전장치를 씁니다.
PR 하나로 팀 전체의 보안 수준이 올라갑니다.

### 반드시 넣어야 할 회사 설정

```json
"deny": [
  "Read(./.env*)",
  "Read(**/*secret*)",
  "Read(**/*credential*)",
  "Bash(kubectl:*)",
  "Bash(aws:*)",
  "Bash(terraform apply:*)",
  "Bash(*deploy*)"
]
```

인프라 명령은 전부 deny 하고, 필요할 때만 수동으로 승인하세요.

### 정책 확인

`/permissions` 에서 "managed" 표시가 있으면 조직 정책입니다.
우회하려 하지 말고, 필요하면 보안팀에 정식으로 요청하세요.

## 더 읽을거리

- Settings: https://code.claude.com/docs/en/settings
- IAM & 권한: https://code.claude.com/docs/en/iam
