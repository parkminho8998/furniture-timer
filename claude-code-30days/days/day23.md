# Day 23 — 병렬 작업: worktree와 백그라운드

## 오늘의 목표

- git worktree로 여러 작업을 동시에 돌린다
- 백그라운드 프로세스를 띄우고 관리한다
- 병렬화가 오히려 손해인 경우를 판단한다

## 이론 (20분)

### 문제: 하나의 작업 디렉터리

Claude가 기능 A를 만드는 동안 당신은 버그 B를 못 봅니다.
같은 폴더를 공유하니 브랜치를 바꾸면 서로의 작업이 섞입니다.

### 해법: git worktree

하나의 repo에서 **여러 브랜치를 서로 다른 폴더에** 동시에 체크아웃합니다.

```bash
# 새 worktree 만들기
git worktree add ../timer-feature-a -b feat/feature-a
git worktree add ../timer-bugfix -b fix/bug-b

# 목록
git worktree list

# 정리
git worktree remove ../timer-feature-a
```

각 폴더에서 별도의 `claude` 세션을 띄웁니다.

```bash
cd ../timer-feature-a && claude    # 터미널 1
cd ../timer-bugfix && claude       # 터미널 2
```

`.git` 은 공유하므로 디스크를 아끼고, 커밋도 서로 보입니다.

**주의**: `node_modules` 는 worktree마다 따로 설치해야 합니다.

### 백그라운드 프로세스

개발 서버나 watch 모드는 백그라운드로 띄웁니다.

```
npm run dev 를 백그라운드로 실행해줘
```

Claude가 백그라운드로 띄우면:
- 세션을 막지 않습니다
- 출력을 나중에 확인할 수 있습니다
- 로그를 보고 에러를 진단할 수 있습니다

```
백그라운드에서 돌고 있는 dev 서버 로그를 확인해서 에러가 있는지 봐줘
```

### 병렬화가 손해인 경우

| 상황 | 이유 |
|---|---|
| 두 작업이 같은 파일을 건드림 | 충돌 확정. 순차가 빠름 |
| 한 작업의 결과가 다른 작업의 입력 | 의존 관계 |
| 내가 두 개를 동시에 검토할 수 없음 | 검토 없는 병렬은 무의미 |
| 작업이 각각 5분짜리 | 관리 비용 > 이득 |

**규칙: 병렬화는 "각각 30분 이상 걸리고, 서로 다른 파일을 건드리는" 작업에만.**

병렬로 돌려도 **리뷰는 순차적으로 당신이 합니다.**
검토 속도가 병목이면 병렬화해도 전체 속도는 안 빨라집니다.

## 실습 (40분)

### 1. worktree 만들기 (10분)

```bash
cd /path/to/furniture-timer

git worktree add ../timer-feat-sound -b feat/sound-toggle
git worktree add ../timer-feat-theme -b feat/theme-color

git worktree list
```

각각에서 의존성 설치:

```bash
(cd ../timer-feat-sound && npm ci)
(cd ../timer-feat-theme && npm ci)
```

### 2. 두 세션 동시 실행 (20분)

**터미널 1:**
```bash
cd ../timer-feat-sound && claude
```
```
타이머 완료 소리를 켜고 끄는 토글 스위치를 추가해줘.
설정은 localStorage 에 저장. 테스트도 같이.
```

**터미널 2:**
```bash
cd ../timer-feat-theme && claude
```
```
타이머 색상 테마를 3가지 중 고를 수 있게 해줘.
CSS 변수로 구현하고, 선택은 localStorage 에 저장. 테스트도 같이.
```

두 작업이 도는 동안 각각의 진행을 관찰하세요.

**여기서 느껴야 할 것**: 두 개를 동시에 제대로 보는 게 생각보다 어렵습니다.
이게 병렬화의 실제 한계입니다.

### 3. 백그라운드 서버 (5분)

터미널 1 세션에서:

```
npm run dev 를 백그라운드로 실행해줘. 포트도 알려줘.
```

```
백그라운드 dev 서버의 로그를 확인해서 에러나 경고가 있는지 봐줘
```

### 4. 통합과 정리 (5분)

메인 repo에서:

```bash
cd /path/to/furniture-timer
git log --oneline --all --graph -15
```

두 브랜치의 커밋이 보입니다. 정리:

```bash
git worktree remove ../timer-feat-sound --force
git worktree remove ../timer-feat-theme --force
git worktree list
```

브랜치는 남아있습니다. 필요 없으면:
```bash
git branch -D feat/sound-toggle feat/theme-color
```

## 체크포인트

- [ ] worktree를 만들고 두 세션을 동시에 돌려봤다
- [ ] 백그라운드 프로세스를 띄우고 로그를 확인했다
- [ ] worktree를 정리할 수 있다
- [ ] 병렬화가 손해인 4가지 경우를 안다

## 회사 적용

**가장 잘 맞는 시나리오**: 리뷰 대기 중 다른 작업

```
PR 리뷰를 기다리는 동안 다음 티켓을 시작하고 싶다
→ worktree 하나 더 파서 거기서 시작
→ 리뷰 코멘트 오면 원래 worktree 로 돌아가서 처리
```

브랜치 전환 시 `node_modules` 재설치나 빌드 캐시 날아가는 문제가 없습니다.

**안 맞는 시나리오**: 같은 모듈을 여러 명이 동시에 고칠 때.
worktree든 아니든 충돌합니다. 이건 작업 분배 문제지 도구 문제가 아닙니다.

## 더 읽을거리

- 공통 워크플로우: https://code.claude.com/docs/en/common-workflows
- git worktree: https://git-scm.com/docs/git-worktree
