# Day 5 — Bash 도구와 권한 모델

## 오늘의 목표

- Claude가 터미널 명령을 실행하는 흐름과 승인 절차를 이해한다
- 권한 모드 4가지를 구분하고 상황에 맞게 고른다
- 자주 쓰는 안전한 명령을 allowlist에 등록해 승인 피로를 줄인다

## 이론 (20분)

### 왜 Bash가 강력한가

파일을 읽고 쓰는 것만으로는 "코드가 동작하는지" 알 수 없습니다.
Bash 도구가 있기 때문에 Claude는:

- 테스트를 돌리고 실패 출력을 읽습니다
- 타입체커·린터를 돌려 자기가 만든 오류를 스스로 고칩니다
- `git log`, `git diff` 로 코드의 역사를 조사합니다
- 빌드해서 실제로 깨지는지 확인합니다

**"Claude가 짠 코드는 못 믿겠다"의 해법은 Claude에게 검증 수단을 주는 것입니다.**

### 권한 모드

| 모드 | 동작 | 언제 |
|---|---|---|
| **기본 (default)** | 파일 수정·명령 실행마다 승인 요청 | 처음 배울 때, 낯선 코드베이스 |
| **acceptEdits** | 파일 편집은 자동 승인, 명령은 물어봄 | 신뢰가 쌓인 뒤 일상 개발 |
| **plan** | 아무것도 수정 못 하고 계획만 세움 | 조사·설계 단계 (Day 8) |
| **bypassPermissions** | 전부 자동 승인 | 격리된 컨테이너 안에서만 |

`Shift+Tab` 으로 모드를 순환 전환합니다. 현재 모드는 입력창 근처에 표시됩니다.

> **bypassPermissions 를 회사 노트북에서 쓰지 마세요.**
> `rm -rf`, 프로덕션 배포, 자격증명 접근이 무승인으로 통과됩니다.
> 이 모드는 컨테이너·CI 등 망가져도 되는 환경 전용입니다.

### 승인 프롬프트 읽는 법

승인 요청이 뜨면 **명령 전체를 읽으세요.** 특히:

- `rm`, `mv`, `>` (덮어쓰기) — 데이터 손실
- `curl`, `wget` — 외부로 데이터가 나갈 수 있음
- `git push`, `git reset --hard` — 되돌리기 어려움
- 환경변수·`.env` 접근 — 비밀값 노출

"Yes, and don't ask again" 을 누르면 **그 패턴이 영구 allowlist에 들어갑니다.**
`git status` 에는 눌러도 되지만 `rm` 에는 절대 누르지 마세요.

### allowlist 관리

`/permissions` 로 현재 허용 목록을 보고 편집할 수 있습니다.
설정 파일로도 관리됩니다 (Day 19에서 자세히):

```json
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git diff:*)",
      "Bash(npm test:*)",
      "Bash(npm run lint:*)"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Read(./.env)"
    ]
  }
}
```

## 실습 (40분)

### 1. 명령 실행 관찰 (10분)

```
이 프로젝트의 의존성 중 메이저 버전이 뒤처진 게 있는지 확인해줘
```

Claude가 `npm outdated` 같은 걸 제안할 겁니다. 승인 프롬프트를 **읽고** 승인하세요.
결과를 보고 Claude가 어떻게 해석하는지 관찰합니다.

### 2. 자가 검증 시키기 (15분)

일부러 타입 오류를 만듭니다.

```
@src/App.tsx 에서 아무 변수 하나의 타입을 일부러 틀리게 바꿔줘. 컴파일이 깨지도록.
```

그 다음:

```
타입체크를 돌려서 오류가 있으면 고쳐줘. 고친 뒤 다시 돌려서 통과하는 것까지 확인해줘.
```

Claude가 `tsc` → 오류 확인 → 수정 → `tsc` 재실행 하는 **루프**를 관찰하세요.
이게 에이전트가 챗봇과 다른 지점입니다.

### 3. 권한 모드 전환 (5분)

`Shift+Tab` 을 여러 번 눌러 모드를 순환시켜 보세요.
`plan` 모드에서 수정을 시켜보면 거부되는 것을 확인합니다.

```
package.json 의 버전을 2.0.0 으로 바꿔줘
```
(plan 모드에서는 실행되지 않고 계획만 나옵니다)

### 4. allowlist 설정 (10분)

프로젝트 설정 파일을 만듭니다.

```
.claude/settings.json 을 만들어서, 읽기 전용이거나 안전한 명령들을
permissions.allow 에 등록해줘. 최소한 git status, git diff, git log,
npm test, npm run lint, npm run build 는 포함시켜줘.
그리고 rm -rf 와 .env 읽기는 deny 에 넣어줘.
```

`/permissions` 로 반영됐는지 확인하고, `npm run lint` 를 시켜서
이제 승인 요청이 안 뜨는지 봅니다.

## 체크포인트

- [ ] 권한 모드 4가지를 설명할 수 있고 `Shift+Tab` 으로 전환한다
- [ ] bypassPermissions 를 회사 장비에서 쓰면 안 되는 이유를 안다
- [ ] Claude가 테스트/타입체크로 스스로 고치는 루프를 직접 봤다
- [ ] `.claude/settings.json` 에 allowlist를 만들었다

## 회사 적용

팀 repo에 `.claude/settings.json` 을 커밋하면 **팀 전체가 같은 allowlist**를 씁니다.
개인 설정은 `.claude/settings.local.json` (gitignore 대상)에 두세요.

회사 정책으로 특정 모드가 막혀 있을 수 있습니다.
`/permissions` 에서 "managed by policy" 표시가 보이면 관리자 설정이니 우회하지 마세요.

## 더 읽을거리

- 권한 문서: https://code.claude.com/docs/en/iam
- 설정 파일: https://code.claude.com/docs/en/settings
