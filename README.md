# MARKZZAM Codex Framework

프로젝트마다 재사용하는 Codex 작업 지침과 문서 양식이다. 실행 코드나 특정 기술 스택을 제공하는 프레임워크는 아니다.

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

선택 스킬 [workflow-orchestrator](.agents/skills/workflow-orchestrator/README.md)는 원본 v1.5.0에 Herdr용 참조 문서를 연결했다. 다른 프로젝트에 복사할 때 스킬 폴더 전체와 [라이선스](docs/licenses/workflow-orchestrator-LICENSE)를 함께 가져간다. Windows에서 `herdr-app ls`, `hc get`, `hc run`, `hc wait`, `hc read`로 Codex 작업자의 배정과 회신을 확인했다. [Herdr 사용법](.agents/skills/workflow-orchestrator/references/herdr-codex.md)

문서 역할은 [harness_framework](https://github.com/jha0313/harness_framework/tree/main/docs), task·handoff 운영은 [qooqoo-1pc 문서 기준](https://github.com/MARKZZAM/qooqoo-1pc/blob/main/docs/README.md)을 참고해 이 프레임워크용으로 정리했다. 참고 저장소의 제품 요구사항·구현 경과·명령·기술 선택은 포함하지 않는다.
