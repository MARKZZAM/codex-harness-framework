import json
import subprocess
from collections.abc import Mapping
import os
from pathlib import Path
from typing import cast


ROOT = Path(__file__).resolve().parents[1]
HOOK_PATH = ROOT / ".codex" / "hooks" / "tdd-guard.sh"
COMMIT_HOOK_PATH = ROOT / ".codex" / "hooks" / "commit-check.sh"
CONFIG_PATH = ROOT / ".codex" / "config.toml"


def _run_hook(payload: Mapping[str, object], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(HOOK_PATH)],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        cwd=cwd,
        check=False,
    )


def _run_hook_file(hook_path: Path, payload: Mapping[str, object], cwd: Path, env: Mapping[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env is not None:
        merged_env.update(env)
    return subprocess.run(
        ["bash", str(hook_path)],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        cwd=cwd,
        env=merged_env,
        check=False,
    )


def _parse_json_object(raw: str) -> dict[str, object]:
    parsed = cast(object, json.loads(raw))
    assert isinstance(parsed, dict)
    return cast(dict[str, object], parsed)


class TestTddGuardHook:
    def test_hook_script_exists(self):
        assert HOOK_PATH.exists()

    def test_config_registers_pretooluse_hook(self):
        raw = CONFIG_PATH.read_text()
        assert "[[hooks.PreToolUse]]" in raw
        assert 'matcher = "Edit|Write|^apply_patch$"' in raw
        assert "tdd-guard.sh" in raw

    def test_denies_implementation_edit_without_test(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src"
        src.mkdir(parents=True)
        _ = (src / "widget.ts").write_text("export const x = 1\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/widget.ts\n@@\n-export const x = 1\n+export const x = 2\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        decision = hook_output["permissionDecision"]
        reason = hook_output["permissionDecisionReason"]
        assert decision == "deny"
        assert isinstance(reason, str)
        assert "테스트 파일이 존재하지 않습니다" in reason

    def test_allows_when_matching_test_exists(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src"
        src.mkdir(parents=True)
        _ = (src / "widget.ts").write_text("export const x = 1\n")
        _ = (src / "widget.test.ts").write_text("test('x', () => {})\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/widget.ts\n@@\n-export const x = 1\n+export const x = 2\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        assert result.stdout.strip() == ""
        assert result.returncode == 0

    def test_allows_test_file_edit(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src"
        src.mkdir(parents=True)
        _ = (src / "widget.test.ts").write_text("test('x', () => {})\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/widget.test.ts\n@@\n-test('x', () => {})\n+test('x', () => { expect(true).toBe(true) })\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        assert result.stdout.strip() == ""
        assert result.returncode == 0

    def test_denies_python_edit_without_test(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src"
        src.mkdir(parents=True)
        _ = (src / "auth.py").write_text("def login(): pass\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/auth.py\n@@\n-def login(): pass\n+def login(user): pass\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"
        reason = hook_output["permissionDecisionReason"]
        assert isinstance(reason, str)
        assert "auth" in reason

    def test_allows_python_when_test_exists(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src"
        src.mkdir(parents=True)
        _ = (src / "auth.py").write_text("def login(): pass\n")
        _ = (src / "test_auth.py").write_text("def test_login(): pass\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/auth.py\n@@\n-def login(): pass\n+def login(user): pass\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        assert result.stdout.strip() == ""
        assert result.returncode == 0

    def test_denies_go_edit_without_test(self, tmp_path: Path):
        project = tmp_path / "project"
        pkg = project / "pkg" / "handler"
        pkg.mkdir(parents=True)
        _ = (pkg / "handler.go").write_text("package handler\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: pkg/handler/handler.go\n@@\n-package handler\n+package handler\n// updated\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"

    def test_allows_go_when_test_exists(self, tmp_path: Path):
        project = tmp_path / "project"
        pkg = project / "pkg" / "handler"
        pkg.mkdir(parents=True)
        _ = (pkg / "handler.go").write_text("package handler\n")
        _ = (pkg / "handler_test.go").write_text("package handler\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: pkg/handler/handler.go\n@@\n-package handler\n+package handler\n// updated\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        assert result.stdout.strip() == ""
        assert result.returncode == 0

    def test_denies_route_ts_without_test(self, tmp_path: Path):
        project = tmp_path / "project"
        src = project / "src" / "api"
        src.mkdir(parents=True)
        _ = (src / "route.ts").write_text("export async function GET() {}\n")

        payload = {
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: src/api/route.ts\n@@\n-export async function GET() {}\n+export async function GET() { return Response.json({ ok: true }) }\n*** End Patch"
            },
        }

        result = _run_hook(payload, project)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"


class TestCommitCheckHook:
    def test_hook_script_exists(self):
        assert COMMIT_HOOK_PATH.exists()

    def test_config_registers_bash_hook(self):
        raw = CONFIG_PATH.read_text()
        assert 'matcher = "^Bash$"' in raw
        assert "commit-check.sh" in raw

    def test_allows_non_commit_bash_command(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        payload = {"tool_name": "Bash", "tool_input": {"command": "git status"}}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project)

        assert result.returncode == 0
        assert result.stdout.strip() == ""

    def test_denies_git_commit_when_build_fails(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "package.json").write_text(json.dumps({"scripts": {"lint": "x", "build": "x", "test": "x"}}))

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        log_file = tmp_path / "npm.log"
        fake_npm = bin_dir / "npm"
        script = "\n".join([
            "#!/usr/bin/env bash",
            f"printf '%s\\n' \"$*\" >> \"{log_file}\"",
            'if [ "$2" = "build" ]; then',
            "  exit 1",
            "fi",
            "exit 0",
            "",
        ])
        _ = fake_npm.write_text(
            script
        )
        _ = subprocess.run(["chmod", "+x", str(fake_npm)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"
        reason = hook_output["permissionDecisionReason"]
        assert isinstance(reason, str)
        assert "build" in reason
        assert log_file.read_text().splitlines() == ["run lint", "run build"]

    def test_allows_git_commit_after_all_checks_pass(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "package.json").write_text(json.dumps({"scripts": {"lint": "x", "build": "x", "test": "x"}}))

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        log_file = tmp_path / "npm.log"
        fake_npm = bin_dir / "npm"
        script = "\n".join([
            "#!/usr/bin/env bash",
            f"printf '%s\\n' \"$*\" >> \"{log_file}\"",
            "exit 0",
            "",
        ])
        _ = fake_npm.write_text(
            script
        )
        _ = subprocess.run(["chmod", "+x", str(fake_npm)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        assert result.returncode == 0
        assert result.stdout.strip() == ""
        assert log_file.read_text().splitlines() == ["run lint", "run build", "run test"]

    def test_denies_python_commit_when_ruff_fails(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "pyproject.toml").write_text("[project]\nname = 'x'\n")

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        ruff_log = tmp_path / "ruff.log"
        fake_ruff = bin_dir / "ruff"
        _ = fake_ruff.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"$*\" >> \"{ruff_log}\"\n"
            "exit 1\n"
        )
        _ = subprocess.run(["chmod", "+x", str(fake_ruff)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"
        reason = hook_output["permissionDecisionReason"]
        assert isinstance(reason, str)
        assert "ruff" in reason

    def test_denies_python_commit_when_pytest_fails(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "pyproject.toml").write_text("[project]\nname = 'x'\n")

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        check_log = tmp_path / "check.log"
        fake_ruff = bin_dir / "ruff"
        _ = fake_ruff.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"ruff $*\" >> \"{check_log}\"\n"
            "exit 0\n"
        )
        fake_pytest = bin_dir / "pytest"
        _ = fake_pytest.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"pytest $*\" >> \"{check_log}\"\n"
            "exit 1\n"
        )
        _ = subprocess.run(["chmod", "+x", str(fake_ruff)], check=True)
        _ = subprocess.run(["chmod", "+x", str(fake_pytest)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"
        reason = hook_output["permissionDecisionReason"]
        assert isinstance(reason, str)
        assert "pytest" in reason
        assert check_log.read_text().splitlines() == ["ruff check .", "pytest "]

    def test_allows_python_commit_when_all_pass(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "pyproject.toml").write_text("[project]\nname = 'x'\n")

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        check_log = tmp_path / "check.log"
        for cmd in ("ruff", "pytest"):
            fake = bin_dir / cmd
            _ = fake.write_text(
                "#!/usr/bin/env bash\n"
                f"printf '%s\\n' \"{cmd} $*\" >> \"{check_log}\"\n"
                "exit 0\n"
            )
            _ = subprocess.run(["chmod", "+x", str(fake)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        assert result.returncode == 0
        assert result.stdout.strip() == ""
        assert check_log.read_text().splitlines() == ["ruff check .", "pytest "]

    def test_denies_go_commit_when_go_vet_fails(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "go.mod").write_text("module example.com/x\ngo 1.21\n")

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        go_log = tmp_path / "go.log"
        fake_go = bin_dir / "go"
        _ = fake_go.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"go $*\" >> \"{go_log}\"\n"
            'if [ "$1" = "vet" ]; then\n'
            "  exit 1\n"
            "fi\n"
            "exit 0\n"
        )
        _ = subprocess.run(["chmod", "+x", str(fake_go)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        body = _parse_json_object(result.stdout)
        hook_output = body["hookSpecificOutput"]
        assert isinstance(hook_output, Mapping)
        assert hook_output["permissionDecision"] == "deny"
        reason = hook_output["permissionDecisionReason"]
        assert isinstance(reason, str)
        assert "vet" in reason

    def test_allows_go_commit_when_all_pass(self, tmp_path: Path):
        project = tmp_path / "project"
        project.mkdir()
        _ = (project / "go.mod").write_text("module example.com/x\ngo 1.21\n")

        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        go_log = tmp_path / "go.log"
        fake_go = bin_dir / "go"
        _ = fake_go.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"go $*\" >> \"{go_log}\"\n"
            "exit 0\n"
        )
        _ = subprocess.run(["chmod", "+x", str(fake_go)], check=True)

        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'x'"}}
        env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}

        result = _run_hook_file(COMMIT_HOOK_PATH, payload, project, env=env)

        assert result.returncode == 0
        assert result.stdout.strip() == ""
        assert go_log.read_text().splitlines() == ["go vet ./...", "go build ./...", "go test ./..."]
