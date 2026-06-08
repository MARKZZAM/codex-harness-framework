import importlib.util
from pathlib import Path


def load_harness_module():
    module_path = Path(__file__).with_name("harness.py")
    spec = importlib.util.spec_from_file_location("interactive_harness", module_path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def write_phase(root: Path) -> None:
    phase_dir = root / "phases" / "0-mvp"
    phase_dir.mkdir(parents=True)
    (root / "phases" / "index.json").write_text(
        """{
  "phases": [
    {
      "dir": "0-mvp",
      "status": "pending"
    }
  ]
}
""",
        encoding="utf-8",
    )
    (phase_dir / "index.json").write_text(
        """{
  "project": "Example",
  "phase": "0-mvp",
  "steps": [
    {
      "step": 0,
      "name": "project-setup",
      "status": "pending"
    }
  ]
}
""",
        encoding="utf-8",
    )
    (phase_dir / "step0.md").write_text("# Step 0\n", encoding="utf-8")


def test_status_reports_current_pending_step(tmp_path, capsys):
    harness_module = load_harness_module()
    write_phase(tmp_path)
    runner = harness_module.InteractiveHarness(tmp_path)

    runner.status("0-mvp")

    output = capsys.readouterr().out
    assert "Phase: 0-mvp" in output
    assert "Current step: 0 - project-setup (pending)" in output


def test_complete_step_updates_phase_and_top_level_index(tmp_path, monkeypatch):
    harness_module = load_harness_module()
    write_phase(tmp_path)
    monkeypatch.setattr(harness_module.InteractiveHarness, "CHECK_COMMANDS", ())
    runner = harness_module.InteractiveHarness(tmp_path)

    runner.complete_step("0-mvp", 0, "Set up project skeleton.")

    phase_index = harness_module.InteractiveHarness._read_json(tmp_path / "phases" / "0-mvp" / "index.json")
    top_index = harness_module.InteractiveHarness._read_json(tmp_path / "phases" / "index.json")
    assert phase_index["steps"][0]["status"] == "completed"
    assert phase_index["steps"][0]["summary"] == "Set up project skeleton."
    assert "completed_at" in phase_index["steps"][0]
    assert top_index["phases"][0]["status"] == "completed"
    assert "completed_at" in top_index["phases"][0]
