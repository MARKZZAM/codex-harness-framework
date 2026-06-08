#!/usr/bin/env python3
"""
Interactive Harness for Codex sessions.

This script does not spawn `codex exec`. The current Codex session is the only
agent; the harness only reports state, runs deterministic checks, and records
successful step transitions.
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent


class InteractiveHarness:
    CHECK_COMMANDS = (
        ("npm", "run", "test"),
        ("npm", "run", "lint"),
        ("npm", "run", "build"),
    )
    TZ = timezone(timedelta(hours=9))

    def __init__(self, root: Path = ROOT):
        self.root = Path(root)
        self.phases_dir = self.root / "phases"
        self.top_index_file = self.phases_dir / "index.json"

    def _stamp(self) -> str:
        return datetime.now(self.TZ).strftime("%Y-%m-%dT%H:%M:%S%z")

    @staticmethod
    def _read_json(path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _write_json(path: Path, data: dict) -> None:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def _phase_dir(self, phase: str) -> Path:
        phase_dir = self.phases_dir / phase
        if not phase_dir.is_dir():
            raise SystemExit(f"Phase not found: {phase}")
        return phase_dir

    def _phase_index_file(self, phase: str) -> Path:
        path = self._phase_dir(phase) / "index.json"
        if not path.exists():
            raise SystemExit(f"Phase index not found: {path}")
        return path

    def _load_phase_index(self, phase: str) -> dict:
        return self._read_json(self._phase_index_file(phase))

    @staticmethod
    def _find_step(index: dict, step_num: Optional[int] = None) -> dict:
        steps = index.get("steps", [])
        if step_num is not None:
            for step in steps:
                if step.get("step") == step_num:
                    return step
            raise SystemExit(f"Step not found: {step_num}")

        for step in steps:
            if step.get("status") in ("pending", "active"):
                return step
        raise SystemExit("No pending or active step found.")

    @staticmethod
    def _completed_context(index: dict) -> str:
        lines = [
            f"- Step {step['step']} ({step['name']}): {step['summary']}"
            for step in index.get("steps", [])
            if step.get("status") == "completed" and step.get("summary")
        ]
        return "\n".join(lines)

    def _load_guardrails(self) -> str:
        sections = []
        agents = self.root / "AGENTS.md"
        if agents.exists():
            sections.append(f"## AGENTS.md\n\n{agents.read_text(encoding='utf-8')}")

        docs_dir = self.root / "docs"
        for name in ("ARCHITECTURE.md", "TECHNICAL_PLAN.md", "ADR.md", "UI_GUIDE.md"):
            doc = docs_dir / name
            if doc.exists():
                sections.append(f"## docs/{name}\n\n{doc.read_text(encoding='utf-8')}")

        return "\n\n---\n\n".join(sections)

    def status(self, phase: str, step_num: Optional[int] = None) -> None:
        index = self._load_phase_index(phase)
        step = self._find_step(index, step_num)
        print(f"Phase: {phase}")
        print(f"Current step: {step['step']} - {step['name']} ({step['status']})")
        if step.get("summary"):
            print(f"Summary: {step['summary']}")

    def next(self, phase: str, step_num: Optional[int] = None) -> None:
        index = self._load_phase_index(phase)
        step = self._find_step(index, step_num)
        step_file = self._phase_dir(phase) / f"step{step['step']}.md"
        if not step_file.exists():
            raise SystemExit(f"Step file not found: {step_file}")

        print("# Interactive Harness Prompt")
        print()
        print("현재 Codex 세션이 유일한 agent다. `codex exec`를 실행하지 말고 이 세션에서 직접 작업한다.")
        print("tracked phase JSON은 성공적인 완료 전환 때만 수정한다.")
        print()
        context = self._completed_context(index)
        if context:
            print("## Previous Step Summary")
            print()
            print(context)
            print()
        guardrails = self._load_guardrails()
        if guardrails:
            print("## Guardrails")
            print()
            print(guardrails)
            print()
        print("## Step")
        print()
        print(step_file.read_text(encoding="utf-8"))

    def check(self, phase: str) -> bool:
        del phase
        ok = True
        for command in self.CHECK_COMMANDS:
            print(f"Running: {' '.join(command)}")
            result = subprocess.run(
                list(command),
                cwd=self.root,
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                ok = False
                print(result.stdout.rstrip())
                print(result.stderr.rstrip(), file=sys.stderr)
                break
        return ok

    def complete_step(self, phase: str, step_num: Optional[int], summary: str) -> None:
        if not summary.strip():
            raise SystemExit("Summary is required.")
        if not self.check(phase):
            raise SystemExit(1)

        index_file = self._phase_index_file(phase)
        index = self._read_json(index_file)
        step = self._find_step(index, step_num)
        if step.get("status") == "completed":
            raise SystemExit(f"Step already completed: {step['step']}")

        step["status"] = "completed"
        step["summary"] = summary.strip()
        step["completed_at"] = self._stamp()
        self._write_json(index_file, index)

        if all(item.get("status") == "completed" for item in index.get("steps", [])):
            self._complete_top_phase(phase)

    def _complete_top_phase(self, phase: str) -> None:
        if not self.top_index_file.exists():
            return
        top = self._read_json(self.top_index_file)
        for item in top.get("phases", []):
            if item.get("dir") == phase:
                item["status"] = "completed"
                item["completed_at"] = self._stamp()
                break
        self._write_json(self.top_index_file, top)

    def fail(self, phase: str, step_num: Optional[int], message: str) -> Path:
        index = self._load_phase_index(phase)
        step = self._find_step(index, step_num)
        run_dir = self.root / ".harness" / "runs" / self._stamp()
        run_dir.mkdir(parents=True, exist_ok=True)

        failure = {
            "phase": phase,
            "step": step["step"],
            "name": step["name"],
            "message": message,
        }
        self._write_json(run_dir / "failure.json", failure)

        status = subprocess.run(
            ["git", "status", "--short", "--branch"],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        (run_dir / "git-status.txt").write_text(status.stdout, encoding="utf-8")
        return run_dir

    def rollback(self, phase: str, step_num: Optional[int] = None) -> None:
        index_file = self._phase_index_file(phase)
        index = self._read_json(index_file)
        step = self._find_step(index, step_num)
        if step.get("status") == "active":
            step["status"] = "pending"
            self._write_json(index_file, index)
            return
        print(f"No active step to roll back: {step['step']} - {step['name']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive Codex Harness")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("status", "next", "check", "rollback"):
        p = sub.add_parser(name)
        p.add_argument("phase")
        p.add_argument("--step", type=int)

    complete = sub.add_parser("complete-step")
    complete.add_argument("phase")
    complete.add_argument("--step", type=int)
    complete.add_argument("--summary", required=True)

    fail = sub.add_parser("fail")
    fail.add_argument("phase")
    fail.add_argument("--step", type=int)
    fail.add_argument("--message", required=True)

    args = parser.parse_args()
    runner = InteractiveHarness()

    if args.command == "status":
        runner.status(args.phase, args.step)
    elif args.command == "next":
        runner.next(args.phase, args.step)
    elif args.command == "check":
        raise SystemExit(0 if runner.check(args.phase) else 1)
    elif args.command == "complete-step":
        runner.complete_step(args.phase, args.step, args.summary)
    elif args.command == "fail":
        run_dir = runner.fail(args.phase, args.step, args.message)
        print(run_dir)
    elif args.command == "rollback":
        runner.rollback(args.phase, args.step)


if __name__ == "__main__":
    main()
