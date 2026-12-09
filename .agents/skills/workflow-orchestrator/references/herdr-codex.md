# Herdr에서 Codex 작업자 운용하기

작업 목표, 허용 범위, 성공 조건과 검수 근거는 [작업 조율자 지침](../SKILL.md)에 따라 정한다. 아래 명령은 Windows PowerShell 기준이다.

## 첫 배정

1. 프로젝트 루트에서 `herdr-app ls`를 실행한다. 프로젝트 탭의 `spaces[].tabs[].terminals[].terminal` 주소를 찾고, `hc get <주소> --json`의 `foreground.cwd`가 현재 프로젝트 경로와 일치하는지 확인한다.
2. 확인한 주소를 부모로 지정하고 아래 명령을 실행한다. `--no-notify`는 부모 터미널에 자동 알림이 입력되는 것을 막는다. 첫 지시는 시작 인자로 전달한다.

```powershell
$projectParent = Read-Host '확인한 프로젝트 터미널 주소'
$worker = hc run --bg --no-notify --parent $projectParent --name readme-check --cwd (Get-Location).Path codex exec --sandbox read-only "Read README.md and report its first heading prefixed by RECEIPT. Do not edit files." | ConvertFrom-Json
$worker | Select-Object address, parent, cwd, name
```

3. 반환된 주소로 종료 상태와 실제 회신을 확인한다.

```powershell
hc wait $worker.address --timeout 30 --json
hc read $worker.address --lines 20
```

`wait`가 시간 제한으로 돌아오면 같은 주소에서 다시 기다린다. 종료 코드 0과 함께 최종 회신에 적힌 제목이 README 첫 제목과 일치해야 이 검사가 통과한다.

이 예시의 읽기 전용 작업자는 한 번 답하고 종료한다. 같은 대화에 후속 지시를 보낼 작업자는 대화형 `codex`로 시작한다. 작업 공간 쓰기와 권한 요청 자동 심사가 필요한 경우의 예시는 다음과 같다.

```powershell
$worker = hc run --bg --no-notify --parent $projectParent --name followup-check --cwd (Get-Location).Path codex --approve-for-me "현재 작업 폴더를 확인하고 첫 답변에 적어줘." | ConvertFrom-Json
```

`--approve-for-me`와 `--sandbox read-only`는 함께 지정하지 않는다.

## 같은 작업자에게 후속 지시 보내기

다음 절차는 첫 답변이 끝난 대화형 작업자에서 확인했다. `hc` 명령은 Herdr 터미널 주소를 쓰고, 아래 Codex 도구는 대화 ID인 `threadId`를 쓴다.

1. `hc read $worker.address --lines 50`에서 Codex 대화 ID를 확인한다. Codex의 `read_thread`로 작업 경로와 첫 지시·답변이 그 작업자와 일치하는지 대조한다.
2. 보내기 직전 `wait_threads`에 `targets: [{threadId}]`, `timeoutMs: 0`을 전달한다. 반환된 해당 작업자의 `polls[].cursor`를 다음 호출까지 변수에 보관한다. 파일에 저장할 필요는 없다.
3. `send_message_to_thread`에 같은 `threadId`와 후속 지시인 `prompt`를 전달한다. 지시는 한 번만 보낸다.
4. `wait_threads`에 `targets: [{threadId, afterCursor: cursor}]`와 대기 시간(예: `timeoutMs: 20000`)을 전달한다. `turnCompleted`이면 새 턴 ID와 그 턴의 최종 답변을 확인한다. 시간 초과이면 같은 대화·커서로 다시 기다린다. 회신을 터미널과 대조할 때는 `hc read $worker.address --lines 50`을 사용한다.

## 작업자가 도움을 요청할 때

`hc wait $projectParent --children any --timeout 30 --json`으로 자식의 상태 변화를 확인할 수 있다. 부모 대기가 시간 초과된 뒤에도 자식의 답변이 확인된 사례가 있으므로 개별 회신은 위 Codex 대화에서 확인한다.

`Needs you`가 보이면 해당 자식의 `hc get <주소> --json`과 `hc read <주소>`로 요청 내용을 확인한다. 작업에 대한 질문에는 같은 대화에서 답하고, 권한 요청은 Codex의 승인 절차를 따른다. 터미널 붙여넣기·Enter 전송으로 지시하거나 승인하지 않는다. 화면 조회(`terminal.peek`)는 사용자가 화면을 요청할 때만 사용한다.

이 프로젝트에서 `--approve-for-me`로 자식을 시작하고 후속 회신을 받는 과정은 확인했다. 실제 `Needs you` 발생·해소와 자동 승인·거절은 미검증이다.
