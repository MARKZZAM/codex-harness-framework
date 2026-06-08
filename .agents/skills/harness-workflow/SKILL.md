---
name: harness-workflow
description: Use when working in a repository that follows the Harness phase/step workflow, especially when asked to explore docs, design phased implementation steps, create phases/* files, or run the executor.
---

# Harness Workflow

이 저장소는 Harness 프레임워크를 사용한다. 아래 워크플로우에 따라 작업하라.

## 워크플로우

### A. 탐색

`/docs/` 하위 문서(PRD, ARCHITECTURE, ADR 등)를 읽고 프로젝트의 기획·아키텍처·설계 의도를 파악한다. 필요하면 Codex의 병렬 에이전트나 관련 스킬을 사용한다.

### B. 논의

구현을 위해 구체화하거나 기술적으로 결정해야 할 사항이 있으면 사용자에게 제시하고 논의한다.

### C. Step 설계

사용자가 구현 계획 작성을 지시하면 여러 step으로 나뉜 초안을 작성해 피드백을 요청한다.

설계 원칙:

1. **Scope 최소화** — 하나의 step에서 하나의 레이어 또는 모듈만 다룬다. 여러 모듈을 동시에 수정해야 하면 step을 쪼갠다.
2. **자기완결성** — 각 step 파일은 독립된 Codex 세션에서 실행된다. 외부 대화 참조 없이 필요한 정보를 모두 파일 안에 적는다.
3. **사전 준비 강제** — 관련 문서 경로와 이전 step에서 생성/수정된 파일 경로를 명시한다.
4. **시그니처 수준 지시** — 인터페이스와 핵심 제약만 지정하고 내부 구현은 에이전트 재량에 맡긴다.
5. **AC는 실행 가능한 커맨드** — 추상 서술 대신 실제 실행 커맨드를 포함한다.
6. **주의사항은 구체적으로** — "조심해라" 대신 "X를 하지 마라. 이유: Y" 형식으로 적는다.
7. **네이밍** — step name은 kebab-case slug를 사용한다.

### D. 파일 생성

사용자가 승인하면 아래 파일들을 생성한다.

#### D-1. `phases/index.json`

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

- `dir`: task 디렉토리명
- `status`: `pending` | `completed` | `error` | `blocked`

#### D-2. `phases/{task-name}/index.json`

```json
{
  "project": "<프로젝트명>",
  "phase": "<task-name>",
  "steps": [
    { "step": 0, "name": "project-setup", "status": "pending" },
    { "step": 1, "name": "core-types", "status": "pending" },
    { "step": 2, "name": "api-layer", "status": "pending" }
  ]
}
```

필드 규칙:

- `project`: 프로젝트명 (`AGENTS.md` 참조)
- `phase`: task 이름. 디렉토리명과 일치
- `steps[].step`: 0부터 시작
- `steps[].name`: kebab-case slug
- `steps[].status`: 초기값 `pending`

상태 전이와 자동 기록 필드:

| 전이 | 기록되는 필드 | 기록 주체 |
|------|-------------|----------|
| → `completed` | `completed_at`, `summary` | Codex 세션 (summary), execute.py (timestamp) |
| → `error` | `failed_at`, `error_message` | Codex 세션 (message), execute.py (timestamp) |
| → `blocked` | `blocked_at`, `blocked_reason` | Codex 세션 (reason), execute.py (timestamp) |

#### D-3. `phases/{task-name}/step{N}.md`

각 step 문서에는 최소한 아래 항목이 있어야 한다:

- 읽어야 할 파일
- 작업
- Acceptance Criteria
- 검증 절차
- 금지사항

검증 절차에는 반드시 아래를 포함한다:

1. AC 커맨드 실행
2. ARCHITECTURE.md / ADR / AGENTS.md 규칙 점검
3. 결과에 따라 `phases/{task-name}/index.json` 갱신

### E. 실행

#### E-1. Interactive Codex 세션

현재 Codex 세션이 유일한 agent라면 `scripts/harness.py`만 사용한다. 이 모드는 `codex exec`를 실행하지 않는다.

허용 명령:

```bash
python3 scripts/harness.py status <phase>
python3 scripts/harness.py next <phase>
python3 scripts/harness.py check <phase>
python3 scripts/harness.py complete-step <phase> --step <N> --summary "<summary>"
python3 scripts/harness.py fail <phase> --step <N> --message "<message>"
python3 scripts/harness.py rollback <phase> --step <N>
```

원칙:

- 현재 Codex 세션에서 직접 작업한다.
- tracked `phases/index.json`과 `phases/<phase>/index.json`은 성공적인 완료 상태 전환 때만 수정한다.
- 실패 stdout/stderr 또는 error metadata를 tracked phase JSON에 바로 기록하지 않는다.
- 실패 로그는 `.harness/runs/` 아래 ignored path에만 기록한다.
- 하네스/검증 명령이 오래 걸리거나 출력이 없어도 임의로 kill하지 말고 상태를 보고한 뒤 확인받는다.

#### E-2. Executor 기반 실행

```bash
python3 scripts/execute.py {task-name}
python3 scripts/execute.py {task-name} --push
```

`execute.py`가 처리하는 것:

- `feat-{task-name}` 브랜치 생성/checkout
- 가드레일 주입 — `AGENTS.md` + `docs/*.md`
- 컨텍스트 누적 — 완료된 step의 summary 전달
- 자가 교정 — 실패 시 최대 3회 재시도
- 2단계 커밋 — 코드 변경(`feat`)과 메타데이터(`chore`) 분리
- 타임스탬프 자동 기록

에러 복구:

- `error` 발생 시: 해당 step을 `pending`으로 되돌리고 `error_message` 삭제 후 재실행
- `blocked` 발생 시: 사유 해결 후 `pending`으로 되돌리고 `blocked_reason` 삭제 후 재실행
