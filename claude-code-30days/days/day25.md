# Day 25 — Headless 모드 & Agent SDK

## 오늘의 목표

- 스크립트에서 Claude Code를 호출한다
- 출력을 JSON으로 받아 다른 도구와 연결한다
- Agent SDK로 나만의 에이전트를 만드는 방법을 안다

## 이론 (20분)

### Headless 모드

대화형 UI 없이 한 번 실행하고 결과를 받습니다.

```bash
claude -p "이 프로젝트의 테스트 커버리지가 낮은 파일 3개를 찾아줘"
```

`-p` (또는 `--print`)가 headless 플래그입니다.

**파이프로 입력 주기:**
```bash
git diff | claude -p "이 diff 를 한 문단으로 요약해줘"
```

**JSON 출력:**
```bash
claude -p "..." --output-format json
```

결과에 응답 텍스트, 비용, 사용 토큰, 세션 ID가 들어있어 스크립트에서 처리하기 좋습니다.

**스트리밍:**
```bash
claude -p "..." --output-format stream-json
```

### 권한 제어

headless는 사람이 승인할 수 없으므로 권한을 미리 정해야 합니다.

```bash
claude -p "테스트 돌리고 실패 요약해줘" \
  --allowedTools "Bash(npm test:*)" "Read" "Grep"
```

**`--dangerously-skip-permissions` 는 격리된 컨테이너에서만.**
CI나 도커 안이 아니면 절대 쓰지 마세요.

### 실용 레시피

**커밋 메시지 자동 생성**
```bash
git diff --staged | claude -p "이 변경에 대한 Conventional Commits 형식 커밋 메시지를 한 줄로. 설명 없이 메시지만 출력해." 
```

**PR 설명 생성**
```bash
git diff main...HEAD | claude -p "이 변경의 PR 설명을 마크다운으로 써줘"
```

**로그 분석**
```bash
tail -500 app.log | claude -p "반복되는 에러 패턴을 찾아서 심각도순으로 정리해줘"
```

**대량 파일 처리**
```bash
for f in src/**/*.ts; do
  claude -p "이 파일에 JSDoc 주석을 추가해줘: $f" --allowedTools "Read" "Edit"
done
```

### Agent SDK

Claude Code를 **라이브러리로** 쓰는 방법입니다.

```bash
npm install @anthropic-ai/claude-agent-sdk    # TypeScript
pip install claude-agent-sdk                  # Python
```

```typescript
import { query } from "@anthropic-ai/claude-agent-sdk";

for await (const message of query({
  prompt: "이 repo의 테스트 커버리지를 분석해줘",
  options: {
    allowedTools: ["Read", "Grep", "Bash(npm test:*)"],
    cwd: "/path/to/repo",
  },
})) {
  console.log(message);
}
```

Claude Code의 에이전트 루프, 도구, 권한 시스템을 그대로 쓰면서
**당신의 애플리케이션 안에** 넣을 수 있습니다.

용도: 사내 봇, 자동화 서비스, 커스텀 개발 도구.

## 실습 (40분)

### 1. Headless 기본 (10분)

```bash
cd /path/to/furniture-timer

claude -p "이 프로젝트를 한 문단으로 설명해줘"
```

```bash
claude -p "이 프로젝트를 한 문단으로 설명해줘" --output-format json | python3 -m json.tool
```

JSON 필드를 살펴보세요 — 비용과 토큰 수가 보입니다.

### 2. 파이프 활용 (10분)

변경을 만들고:

```bash
echo "// test change" >> src/App.tsx
git add -A
git diff --staged | claude -p "이 변경의 Conventional Commits 커밋 메시지를 한 줄로. 설명 없이 메시지만 출력해."
```

원복:
```bash
git reset && git checkout -- src/App.tsx
```

### 3. 자동 커밋 스크립트 (15분)

```
claude-code-30days/notify/../scripts/ai-commit.sh 를 만들어줘.
(경로는 claude-code-30days/scripts/ai-commit.sh)

동작:
1. 스테이징된 변경이 없으면 안내하고 종료
2. git diff --staged 를 claude -p 로 넘겨 Conventional Commits 메시지 생성
3. 생성된 메시지를 보여주고 사용자에게 y/n 확인
4. y 면 커밋, 아니면 취소

- claude 명령이 없으면 안내하고 종료
- --allowedTools 로 도구를 최소한만 허용
- 실행 권한 부여
```

써보기:

```bash
echo "// another change" >> src/App.tsx
git add -A
./claude-code-30days/scripts/ai-commit.sh
```

### 4. SDK 맛보기 (5분)

```
claude-code-30days/scripts/sdk-example.ts 를 만들어줘.

@anthropic-ai/claude-agent-sdk 를 써서:
- 이 repo 의 파일 개수와 총 줄 수를 세는 에이전트
- allowedTools 는 Bash(find:*), Bash(wc:*) 만
- 결과를 콘솔에 출력

실행 방법도 파일 상단 주석으로 적어줘. 실제 설치와 실행은 하지 마.
```

코드를 읽고 구조만 파악하세요 (설치는 선택).

## 체크포인트

- [ ] `claude -p` 로 headless 실행을 해봤다
- [ ] `--output-format json` 결과를 봤다
- [ ] 파이프로 입력을 넘겨봤다
- [ ] `ai-commit.sh` 가 동작한다
- [ ] `--dangerously-skip-permissions` 를 언제만 쓰는지 안다

## 회사 적용

**자동화 후보**

1. **커밋 메시지 훅** — `prepare-commit-msg` git hook에 연결
2. **CI 실패 요약** — 빌드 실패 시 로그를 요약해 Slack 알림
3. **릴리즈 노트** — 태그 간 커밋으로 CHANGELOG 자동 생성
   ```bash
   git log v1.0..v1.1 --oneline | claude -p "사용자 관점의 릴리즈 노트를 써줘"
   ```
4. **일일 코드 품질 리포트** — cron으로 돌려 팀 채널에 게시

**비용 주의**: 반복 실행되는 자동화는 API 호출이 누적됩니다.
`--output-format json` 의 비용 필드로 모니터링하고,
간단한 작업엔 더 작은 모델을 지정하세요.

## 더 읽을거리

- Headless: https://code.claude.com/docs/en/sdk/sdk-headless
- Agent SDK: https://code.claude.com/docs/en/sdk/sdk-overview
- CLI 레퍼런스: https://code.claude.com/docs/en/cli-reference
