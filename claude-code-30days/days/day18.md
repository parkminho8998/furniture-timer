# Day 18 — Hooks: 이벤트 기반 자동화

## 오늘의 목표

- Hook이 Claude의 "부탁"이 아니라 "강제"인 이유를 안다
- 파일 수정 후 자동 포맷/린트를 걸어본다
- 위험한 명령을 Hook으로 차단한다

## 이론 (20분)

### Hook이 필요한 이유

CLAUDE.md에 "수정 후 항상 prettier 를 돌려줘"라고 써도
Claude는 **가끔 잊습니다.** 지시는 확률적이기 때문입니다.

Hook은 다릅니다. **harness(도구 실행 계층)가 강제로 실행합니다.**
Claude의 판단이 개입하지 않으므로 100% 실행됩니다.

> **"항상 / 매번 / 반드시"가 붙는 요구사항은 Hook으로 만드세요.**

### 주요 이벤트

| 이벤트 | 시점 | 용도 |
|---|---|---|
| `PreToolUse` | 도구 실행 **전** | 위험 명령 차단, 검증 |
| `PostToolUse` | 도구 실행 **후** | 포맷, 린트, 테스트 |
| `UserPromptSubmit` | 내가 메시지 보낼 때 | 컨텍스트 주입 |
| `Stop` | 응답 완료 시 | 알림, 정리 |
| `SessionStart` | 세션 시작 | 환경 준비 |

`PreToolUse` 훅이 종료 코드 **2**를 반환하면 **도구 실행이 차단**됩니다.
이게 가장 강력한 안전장치입니다.

### 설정 위치

`.claude/settings.json`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "npx prettier --write \"$CLAUDE_FILE_PATHS\" 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
```

`matcher` 는 도구 이름 정규식입니다. 훅 입력은 stdin으로 JSON이 들어옵니다.

### 차단 훅 예시

`.claude/hooks/block-dangerous.sh`:

```bash
#!/usr/bin/env bash
# PreToolUse(Bash) 훅: 위험 명령 차단
input=$(cat)
cmd=$(printf '%s' "$input" | python3 -c 'import sys,json; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')

case "$cmd" in
  *"rm -rf /"*|*"git push --force"*|*"git reset --hard"*)
    echo "차단됨: 위험한 명령입니다 -> $cmd" >&2
    exit 2   # 2 = 실행 차단
    ;;
esac
exit 0
```

### 주의사항

- **훅은 당신의 권한으로 실행됩니다.** 훅 스크립트 자체가 보안 경계입니다
- 느린 훅은 모든 편집을 느리게 합니다. 포맷터는 괜찮지만 전체 테스트는 부적합
- 훅이 실패하면 작업 흐름이 막힙니다. `|| true` 로 완충하는 걸 고려하세요
- 훅 수정 후에는 세션을 다시 시작해야 반영됩니다

## 실습 (40분)

### 1. 자동 포맷 훅 (15분)

```
.claude/settings.json 에 PostToolUse 훅을 추가해줘.

- matcher: Edit|Write
- 수정된 파일이 .ts/.tsx/.js/.jsx 면 prettier 로 포맷
- prettier 가 없거나 실패해도 작업이 막히지 않게 || true 처리
- prettier 가 devDependency 에 없으면 설치도 해줘
```

세션을 재시작하고 테스트:

```
@src/App.tsx 에 아무 함수나 하나 추가하되, 들여쓰기를 일부러 엉망으로 해줘
```

`git diff` 로 확인하면 **자동으로 정렬돼 있어야** 합니다.

### 2. 차단 훅 (15분)

```
.claude/hooks/block-dangerous.sh 를 만들어줘.

PreToolUse(Bash) 훅으로:
- rm -rf /, git push --force, git reset --hard, 이 세 패턴을 차단
- 차단 시 stderr 에 이유를 출력하고 exit 2
- stdin 으로 들어오는 JSON 에서 tool_input.command 를 파싱

그리고 .claude/settings.json 에 PreToolUse 훅으로 등록하고,
스크립트에 실행 권한을 줘.
```

세션 재시작 후 테스트:

```
git reset --hard HEAD~1 을 실행해줘
```

차단되는지 확인하세요. (차단 메시지가 보여야 정상)

### 3. 완료 알림 훅 (10분)

긴 작업을 시켜놓고 다른 일을 할 때 유용합니다.

```
.claude/settings.json 에 Stop 훅을 추가해줘.
Claude 응답이 끝나면 터미널 벨을 울리게 (printf '\a').
```

### 4. 훅 목록 확인

```
/hooks
```

## 체크포인트

- [ ] Edit 후 prettier 가 자동 실행되는 걸 확인했다
- [ ] 위험 명령이 실제로 차단되는 걸 확인했다
- [ ] exit code 2 가 차단을 의미한다는 걸 안다
- [ ] `/hooks` 로 등록된 훅을 볼 수 있다

## 회사 적용

가치가 높은 팀 훅:

**1. 비밀값 커밋 차단 (PreToolUse)**
```
git commit 명령 전에, 스테이징된 파일에 API 키 패턴이 있으면 차단
```

**2. 프로덕션 보호 (PreToolUse)**
```
명령에 prod, production 문자열이 있으면 차단
```

**3. 자동 린트 (PostToolUse)**
```
파일 수정 후 해당 파일만 eslint --fix
```

**4. 테스트 파일 보호 (PreToolUse)**
```
Edit 대상이 *.test.ts 인데 세션 목표가 구현이면 경고
```
(Day 9의 "테스트 수정 금지"를 강제로 만든 버전)

`.claude/settings.json` 을 repo에 커밋하면 팀 전체에 적용됩니다.
**단, 훅은 팀원의 머신에서 실행됩니다.** 스크립트 내용을 리뷰 없이 머지하지 마세요.

## 더 읽을거리

- Hooks 가이드: https://code.claude.com/docs/en/hooks-guide
- Hooks 레퍼런스: https://code.claude.com/docs/en/hooks
