# MARKZZAM Agent Framework

Claude Code와 Codex가 여러 프로젝트에서 함께 쓰는 작업 지침과 문서 양식이다. 요구사항과 설계를 기록하고, 작업별 완료 조건에 따라 결과를 검증하는 방법을 정리한다. 실행 코드나 특정 기술 스택을 제공하는 프레임워크는 아니다.

## 적용 방법

1. 새 프로젝트에 `AGENTS.md`와 `docs/`를 복사한다. 기존 파일이 있으면 덮어쓰지 말고 차이를 검토해 필요한 규칙만 반영한다.
2. `docs/PRD.md`의 목표·범위·완료 기준부터 작성한다. 미정 내용은 미정으로 남긴다.
3. 실제 작업은 `docs/tasks/TEMPLATE.md`를 복사해 `NNNN-topic.md`로 만들고 작업 목록에 연결한다.
4. 인계 시 `docs/handoff/TEMPLATE.md`를 복사해 `YYYY-MM-DD-NN-topic.md`로 저장한다.
5. 사용하지 않는 선택 문서·디렉터리는 필요할 때 추가한다. 공통 양식 개선은 이 프레임워크에 반영하고 프로젝트별 진행 기록은 해당 프로젝트에 남긴다.

이 폴더를 만드는 것만으로 다른 프로젝트에 지침이 자동 적용되지는 않는다. 각 프로젝트의 `AGENTS.md`에 적용해야 한다. 프로젝트의 기존 지침과 데이터는 보존한다.

## 기본 구성

- `AGENTS.md`: 공통 작업 규칙과 문서 탐색 안내.
- `docs/README.md`: 문서 역할·작성 시점·상태 관리 기준.
- `docs/PRD.md`, `ADR.md`, `ARCHITECTURE.md`: 요구사항·결정·구조 양식.
- `docs/PLANS.md`: task와 복합 실행 계획 작성 규칙.
- `docs/tasks/`: 작업 목록과 개별 작업 양식.
- `docs/handoff/`: 세션 인계 규칙과 양식.

UI 가이드, 조사, 실험, 운영 절차, 복합 실행 계획은 필요한 시점에 만든다. `data/`, 특정 언어의 소스 구조, 의존성, 실행 명령은 미리 정하지 않는다.

## 출처와 적용 범위

선택 스킬 [workflow-orchestrator](.agents/skills/workflow-orchestrator/README.md)는 원본 v1.5.0을 그대로 포함한다. 다른 프로젝트에 복사할 때 스킬 폴더 전체와 [라이선스](docs/licenses/workflow-orchestrator-LICENSE)를 함께 가져간다.

### 실밸개발자(Jae Ha)

- [Chief of Staff 영상](https://www.youtube.com/watch?v=dKahIpCWuhg)에서 리드와 작업자가 역할을 나눠 작업을 배정하고 결과를 보고하는 방식을 참고했다.
- [공개 스킬 모음](https://github.com/jha0313/skills_repo)에서 workflow-orchestrator를 가져왔다. 세션 배정에 쓰는 chief-of-staff-lite는 별도로 설치한다.
- [문서 양식](https://github.com/jha0313/harness_framework)을 참고해 요구사항(PRD), 구조(ARCHITECTURE), 설계 결정(ADR)을 기록하는 문서의 역할을 정리했다. 참고 저장소의 제품 요구사항·구현 경과·명령·기술 선택은 포함하지 않는다.
- [워크플로우 플레이북](https://github.com/jha0313/agentic-workflow-playbook)을 바탕으로 두 규칙을 정했다. 작업 전에 완료 조건을 체크리스트로 작성해 검증 기준으로 쓴다. 외부 검증에서 반려되면 스펙을 재검토하고, 요구사항이나 설계 오류가 확인되면 코드보다 스펙을 먼저 고친다.

### Boris Cherny와 해설 영상

- Claude Code를 만든 Boris Cherny의 [X 글과 답글](https://x.com/bcherny/status/2135821781680509089)에서 에이전트에게 전체 과정을 끝까지 직접 시험할 방법을 제공하고 예외 상황까지 실제로 확인하게 하는 검증 방식을 참고했다.
- 투쏠ㅣAI 에이전트의 [Boris Cherny 글 해설 영상](https://www.youtube.com/watch?v=fOGqI9ghe1U)은 X 원문을 이해하고 해설과 원문을 대조하는 데 활용했다.
