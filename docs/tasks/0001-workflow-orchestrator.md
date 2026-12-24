# TASK-0001 원본 작업 조율 스킬 도입

- 상태: 완료
- 선행 작업: 없음

## 범위와 완료 조건

기존 Herdr판 한 파일을 원제작자의 배포 폴더 전체로 교체한다. 원본 파일과 라이선스가 지정 커밋과 일치하고 [Herdr 사용법](https://github.com/MARKZZAM/codex-harness-framework/blob/6d2b96d/.agents/skills/workflow-orchestrator/references/herdr-codex.md)의 읽기 전용 배정 예시에서 실제 회신을 확인하면 완료한다.

## 실제 검증

2026-12-09에 [원본 커밋](https://github.com/jha0313/skills_repo/tree/7047d5e693b910b53489a55fb1dd361d21098c01/workflow-orchestrator)의 Git 파일 목록과 원시 바이트 해시를 대조했다. 스킬 파일 26개와 [저장소 라이선스 사본](../licenses/workflow-orchestrator-LICENSE)이 일치했다.

프로젝트 터미널 `t19g`에 읽기 전용 Codex 작업자 `t19s`를 배정했다. 작업자가 이 저장소의 README를 읽고 `RECEIPT MARKZZAM Codex Framework`를 반환했다. 종료 코드는 0이었다.

후속 검증에서 대화형 자식 t19t를 --approve-for-me로 시작했다. 같은 대화에 후속 지시를 보내 SECOND-761을 확인했고, 다음 지시에서는 전송 전 커서를 사용한 wait_threads가 새 턴의 THIRD-764를 반환했다. hc read에서도 같은 답변을 확인했다. 이 절차를 스킬 참조 문서에 옮기고 첫 배정 지침에서 연결했다. 원본 평가 모음, Needs you 발생·해소와 실제 자동 승인·거절은 미검증이다.
