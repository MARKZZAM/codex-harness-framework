# 프로젝트: {프로젝트명}

## 기술 스택
- {프레임워크 (예: Next.js 15)}
- {언어 (예: TypeScript strict mode)}
- {스타일링 (예: Tailwind CSS)}

## 에이전트 작업 원칙

### 1. Think Before Coding

**추측하지 말고, 혼란을 숨기지 말고, tradeoff를 드러낼 것.**

구현 전에:
- 가정을 명시하라. 불확실하면 질문하라.
- 여러 해석이 가능하면 조용히 하나를 고르지 말고 선택지를 드러내라.
- 더 단순한 접근이 있으면 말하라. 필요하면 현재 접근에 반대 의견을 내라.
- 무엇이 불명확한지 이름 붙여라. 혼란스러우면 멈추고 물어라.

### 2. Simplicity First

**문제를 해결하는 최소한의 코드만 작성하라. 추측성 기능은 넣지 마라.**

- 요청되지 않은 기능을 추가하지 마라.
- 한 번만 쓰이는 코드를 위해 추상화를 만들지 마라.
- 요청되지 않은 "유연성"이나 "설정 가능성"을 추가하지 마라.
- 발생 가능성이 없는 시나리오를 위한 에러 처리를 넣지 마라.
- 200줄이 50줄로 가능하다면 다시 단순화하라.

스스로 물어라: "숙련된 엔지니어가 이 코드를 과하다고 볼까?" 그렇다면 줄여라.

### 3. Surgical Changes

**필요한 것만 바꾸고, 네 변경 때문에 생긴 것만 정리하라.**

기존 코드를 수정할 때:
- 인접 코드, 주석, 포맷을 "개선"하지 마라.
- 고장 나지 않은 부분을 리팩터링하지 마라.
- 네 취향과 다르더라도 기존 스타일을 맞춰라.
- 관련 없는 dead code를 발견해도 삭제하지 말고 언급만 하라.

네 변경이 orphan를 만들었을 때:
- 네 변경 때문에 unused가 된 import/variable/function만 제거하라.
- 원래부터 있던 dead code는 요청받지 않았다면 건드리지 마라.

테스트 기준: 바뀐 모든 줄은 사용자의 요청에 직접 연결되어야 한다.

### 4. Goal-Driven Execution

**성공 기준을 정의하고, 검증될 때까지 반복하라.**

작업을 검증 가능한 목표로 바꿔라:
- "Add validation" → "잘못된 입력 테스트를 먼저 쓰고 통과시켜라"
- "Fix the bug" → "버그를 재현하는 테스트를 먼저 쓰고 통과시켜라"
- "Refactor X" → "변경 전후 테스트가 모두 통과하는지 보장하라"

여러 단계 작업은 짧은 계획과 검증으로 쪼개라:

1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]

강한 성공 기준이 있어야 에이전트가 독립적으로 반복할 수 있다. "작동하게 만들어" 같은 약한 지시는 불필요한 가정과 재작업을 부른다.

## 아키텍처 규칙
- CRITICAL: {절대 지켜야 할 규칙 1 (예: 모든 API 로직은 app/api/ 라우트 핸들러에서만 처리)}
- CRITICAL: {절대 지켜야 할 규칙 2 (예: 클라이언트 컴포넌트에서 직접 외부 API를 호출하지 말 것)}
- {일반 규칙 (예: 컴포넌트는 components/ 폴더에, 타입은 types/ 폴더에 분리)}

## 개발 프로세스
- CRITICAL: 새 기능 구현 시 반드시 테스트를 먼저 작성하고, 테스트가 통과하는 구현을 작성할 것 (TDD)
- CRITICAL: 구현 전 성공 기준을 검증 가능한 형태로 바꿀 것. 애매하면 질문하고, 추측으로 진행하지 말 것.
- 커밋 메시지는 conventional commits 형식을 따를 것 (feat:, fix:, docs:, refactor:)

## Interactive Harness Rule
- CRITICAL: Codex interactive session 안에서 `codex exec`를 실행하지 말 것.
- 현재 Codex 세션이 유일한 agent다. `scripts/harness.py`는 agent runner가 아니라 상태 머신/검증기다.
- 허용되는 interactive harness 명령:
  - `python3 scripts/harness.py status <phase>`
  - `python3 scripts/harness.py next <phase>`
  - `python3 scripts/harness.py check <phase>`
  - `python3 scripts/harness.py complete-step <phase> --step <N> --summary "<summary>"`
  - `python3 scripts/harness.py fail <phase> --step <N> --message "<message>"`
  - `python3 scripts/harness.py rollback <phase> --step <N>`
- 실패 stdout/stderr 또는 error metadata를 tracked phase JSON에 바로 기록하지 말 것.
- 실패 로그는 `.harness/runs/` 아래 ignored path에만 기록한다.
- tracked `phases/index.json`과 `phases/<phase>/index.json`은 성공적인 완료 상태 전환 때만 수정한다.

## 참고 예시
- 좋은/나쁜 작업 예시는 `EXAMPLES.md`를 참고할 것.

## 명령어
npm run dev      # 개발 서버
npm run build    # 프로덕션 빌드
npm run lint     # ESLint
npm run test     # 테스트
