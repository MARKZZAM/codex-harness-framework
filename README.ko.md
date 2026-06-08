# Codex Harness Framework

AI/Codex 기반 개발을 위한 opinionated 하네스 프레임워크다.

이 레포는 아래 요소를 한 세트로 묶는다.

- 프로젝트 규칙 템플릿 (`AGENTS.md`, `docs/*.md`)
- phase/step 실행 워크플로우 (`phases/`)
- TDD/커밋 가드레일 (`.codex/hooks`, `.codex/rules`)
- 재시도, 컨텍스트 누적, 상태 추적을 담당하는 실행기 (`scripts/execute.py`)
- 현재 Codex 세션에서 쓰는 interactive 하네스 (`scripts/harness.py`)

목표는 AI 에이전트 기반 개발을 더 예측 가능하게 만드는 것이다. 즉, 추측 구현을 줄이고, 숨겨진 컨텍스트를 줄이고, 테스트 규율을 강화하고, 단계별 실행 흐름을 명확하게 만든다.

> English version: [`README.md`](./README.md)

## 이 레포가 해결하려는 문제

AI 에이전트가 레포 안에서 바로 작업하기 시작하면 보통 이런 문제가 생긴다.

- 문서화되지 않은 요구사항을 추측해서 구현한다
- step이 바뀔 때 아키텍처 컨텍스트를 잃는다
- 테스트 없이 구현 코드를 먼저 건드린다
- 반복 가능한 실행 흐름 없이 완료를 주장한다

이 하네스는 프로젝트 문서, 실행 계획, 검증 규칙을 워크플로우 자체에 포함시켜 이런 문제를 줄인다.

## 하네스 동작 방식

### 1. 프로젝트 가이드는 템플릿으로 관리한다

- `AGENTS.md`는 대상 프로젝트의 작업 규칙을 정의한다
- `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/ADR.md`, `docs/UI_GUIDE.md`는 downstream 프로젝트가 채워 넣는 템플릿이다

즉 이 프레임워크 레포 안에서 이 파일들이 완성되어 있을 필요는 없다. 실제 프로젝트에서 가져가서 채우는 입력 템플릿이다.

실전에서는 이 내용을 꼭 사람이 처음부터 끝까지 손으로 쓸 필요는 없다. 보통은:

- 사람이 방향과 제약을 잡고
- LLM이 `AGENTS.md`와 `docs/*.md` 초안을 만들고
- 사람이 그 초안을 리뷰하고 수정한다

### 2. 작업은 phase와 step으로 쪼갠다

하네스는 아래 구조의 `phases/` 디렉토리를 기대한다.

- `phases/index.json`
- `phases/<phase-name>/index.json`
- `phases/<phase-name>/stepN.md`

각 step은 명시적인 지시사항, acceptance criteria, 검증 절차, 금지사항을 가진 독립 실행 단위다.

이 phase/step 규격의 원본은 `.agents/skills/harness-workflow/SKILL.md`에 있다. 여기서 다음을 정의한다.

- `phases/` 파일 구조
- `project`, `phase`, `step`, `name`, `status` 같은 필수 필드
- 허용 상태값: `pending`, `completed`, `error`, `blocked`
- step 이름 kebab-case 규칙과 `stepN.md` 필수 섹션

그리고 `scripts/execute.py`와 `scripts/harness.py`가 이 구조를 전제로 실제 실행을 담당한다.

### 3. 실행기가 step을 순서대로 실행한다

`scripts/execute.py`는 다음을 수행한다.

- `AGENTS.md`와 `docs/*.md`에서 가드레일을 읽는다
- 완료된 step의 summary를 다음 step으로 넘긴다
- 현재 step을 Codex로 실행한다
- 실패 시 최대 3회 재시도한다
- `completed`, `error`, `blocked` 상태를 기록한다
- 코드 커밋과 메타데이터 커밋을 분리한다

### 3a. interactive 하네스는 현재 Codex 세션을 지원한다

`scripts/harness.py`는 현재 Codex 세션이 유일한 agent일 때 사용한다. 이 스크립트는 `codex exec`를 실행하지 않는다. phase 상태를 보여주고, 다음 step prompt를 출력하고, 결정적 검증 명령을 실행하고, 성공한 step 완료 전환만 기록한다.

허용 명령:

```bash
python3 scripts/harness.py status <phase>
python3 scripts/harness.py next <phase>
python3 scripts/harness.py check <phase>
python3 scripts/harness.py complete-step <phase> --step <N> --summary "<summary>"
python3 scripts/harness.py fail <phase> --step <N> --message "<message>"
python3 scripts/harness.py rollback <phase> --step <N>
```

별도 executor process를 띄우지 않고 현재 Codex 채팅/세션에서 이어서 작업하고 싶을 때 이 모드를 쓴다. tracked phase JSON은 성공적인 완료 전환 때만 수정하고, 실패 로그는 ignored path인 `.harness/runs/` 아래에만 둔다.

### 4. 가드레일이 규율을 강제한다

- `.codex/hooks/tdd-guard.sh`는 대응 테스트 파일이 없으면 구현 파일 수정을 막는다
- `.codex/hooks/commit-check.sh`는 프로젝트 검증이 통과하지 않으면 `git commit`을 막는다
- `.codex/rules/default.rules`는 `git push --force`, `git reset --hard` 같은 파괴적 명령을 금지한다

## 레포 구조

```text
.
├── .agents/skills/         # 하네스 전용 운영 지침
├── .codex/hooks/           # TDD / commit 가드레일
├── .codex/rules/           # Codex 세션 명령 제한
├── docs/                   # downstream 프로젝트용 문서 템플릿
├── scripts/                # 실행기, interactive 하네스, 테스트
├── AGENTS.md               # 프로젝트 작업 규칙 템플릿
├── EXAMPLES.md             # 에이전트 작업 좋은/나쁜 예시
└── README*.md              # 프레임워크 설명 문서
```

## 사전 준비물

실제 프로젝트에서 이 하네스를 쓰려면 최소한 아래가 필요하다.

- Python 3
- Git
- shell path에서 실행 가능한 Codex CLI
- shell hook과 JSON/Markdown 기반 계획 파일을 받아들일 수 있는 레포 구조

이 레포와 같은 수준의 검증을 원하면 `pytest`도 실행 가능해야 한다.

## 빠른 시작

### 1. 템플릿부터 채운다

대상 프로젝트에 맞게 아래 파일을 수정한다.

- `AGENTS.md`
- `docs/PRD.md`
- `docs/ARCHITECTURE.md`
- `docs/ADR.md`
- `docs/UI_GUIDE.md`

placeholder를 실제 프로젝트 제약과 규칙으로 바꿔야 한다.

이 작업은 두 방식 모두 가능하다.

- 사람이 직접 작성
- LLM이 초안을 만들고 사람이 리뷰/보정

즉 하네스는 이 파일들의 존재와 내용을 요구하지만, 모든 줄을 반드시 사람이 직접 손으로 써야 하는 것은 아니다.

### 2. 실행 phase를 정의한다

기대하는 phase/step 형식은 `.agents/skills/harness-workflow/SKILL.md`에 정의되어 있고, 실행기는 그 구조를 전제로 동작한다.

상위 phase 인덱스를 만든다.

```json
{
  "phases": [
    {
      "dir": "0-mvp",
      "status": "pending"
    }
  ]
}
```

그다음 `phases/0-mvp/` 같은 디렉토리를 만들고 phase 인덱스를 추가한다.

```json
{
  "project": "MyProject",
  "phase": "mvp",
  "steps": [
    { "step": 0, "name": "project-setup", "status": "pending" },
    { "step": 1, "name": "core-types", "status": "pending" },
    { "step": 2, "name": "api-layer", "status": "pending" }
  ]
}
```

### 3. step 파일을 작성한다

각 step마다 `phases/<phase-name>/stepN.md`를 만든다.

최소한 아래 항목은 포함해야 한다.

- 먼저 읽을 파일
- 작업 내용
- acceptance criteria
- 검증 절차
- 금지사항

이 step 파일 역시 LLM이 초안을 만들 수 있다. 중요한 것은 하네스 규격에 맞고, 실행 전에 사람이 검토하는 것이다.

### 4. 실행기를 돌린다

```bash
python3 scripts/execute.py 0-mvp
python3 scripts/execute.py 0-mvp --push
```

실행기는 `feat-<phase>` 브랜치를 만들거나 전환하고, step을 순서대로 실행하고, 실패한 step은 재시도하고, phase 인덱스 상태를 갱신한다.

현재 Codex 세션에서 직접 진행하려면 interactive 하네스를 사용한다.

```bash
python3 scripts/harness.py status 0-mvp
python3 scripts/harness.py next 0-mvp
python3 scripts/harness.py check 0-mvp
```

## 최소 step 예시

하네스가 기대하는 step 문서는 대략 이런 형태다.

```md
# Step 0: project setup

## Read first
- AGENTS.md
- docs/PRD.md
- docs/ARCHITECTURE.md

## Task
Set up the initial project skeleton.

## Acceptance Criteria
- The required directories exist
- The verification command exits successfully

## Verification
1. Run the acceptance-criteria command
2. Re-check AGENTS.md / ARCHITECTURE.md / ADR.md constraints
3. Update phases/0-mvp/index.json with the result

## Forbidden
- Do not add extra features
- Do not commit manually
```

## 가드레일

### TDD guard

Codex 도구로 구현 파일을 수정하려고 할 때, TDD hook은 대응 테스트 파일이 이미 존재하는지 확인한다. 없으면 수정을 거부하고 테스트를 먼저 작성하라고 안내한다.

### Commit check

가드가 걸린 Bash 도구로 `git commit`을 시도하면, commit hook이 프로젝트 수준 검사를 실행한다.

현재 레포 기준 로직은 다음을 포함한다.

- Node.js 프로젝트: `npm run lint`, `npm run build`, `npm run test`
- Python 프로젝트: `ruff check .`, `pytest` (사용 가능할 때)
- Go 프로젝트: `go vet ./...`, `go build ./...`, `go test ./...`

### 명령 제한

기본 Codex rules는 아래 같은 파괴적 명령을 막는다.

- `git push --force`
- `git reset --hard`
- 재귀적 강제 삭제 패턴

## 개발과 테스트

이 프레임워크 레포는 현재 아래 명령으로 실행기와 hook 동작을 검증한다.

```bash
pytest
```

현재 테스트 스위트는 다음을 커버한다.

- executor 동작
- phase/index 처리
- retry와 상태 전이
- TDD guard 동작
- commit-check 동작

## 이 하네스가 잘 맞는 경우

좋은 경우:

- AI 보조 개발을 하되 명시적 가드레일이 필요할 때
- 작업을 작고 리뷰 가능한 step으로 쪼개고 싶을 때
- 프로젝트 규칙과 아키텍처 문서를 에이전트 실행에 주입하고 싶을 때
- TDD와 commit discipline을 더 강하게 적용하고 싶을 때

잘 안 맞는 경우:

- 느슨하고 ad-hoc한 워크플로우를 원할 때
- step 파일이나 phase 인덱스를 관리하고 싶지 않을 때
- edit/commit 차단 hook을 원하지 않을 때
- 프로젝트 템플릿과 실행 메타데이터를 유지할 의지가 없을 때

## 중요한 한계

이 레포는 하네스 구성 요소를 제공하는 것이지, 완전한 프로젝트 부트스트래퍼는 아니다.

즉 downstream 프로젝트는 여전히 아래를 갖추어야 한다.

- 템플릿에 실제 프로젝트 규칙과 컨텍스트를 넣기
- 하네스 규격에 맞는 `phases/` 메타데이터 준비하기
- 대상 코드베이스에 맞는 실제 step 지시사항 준비하기

이 산출물은 LLM이 초안 작성할 수 있지만, 어쨌든 프로젝트 안에는 존재해야 한다.

이 프레임워크는 구조와 강제 장치를 제공하고, 실제 내용은 프로젝트가 만들고 승인한다.
