import json

from main import main
from utils.storage import Store


def run_cli(*args, data_file):
    return main(["--data", str(data_file), *args])


def test_cli_full_flow(tmp_path, capsys):
    data = tmp_path / "store.json"

    assert run_cli("add-user", "--name", "Ada", "--email", "ada@example.com", data_file=data) == 0
    assert run_cli(
        "add-project",
        "--user-id",
        "1",
        "--title",
        "Engine",
        "--due-date",
        "2026-12-31",
        data_file=data,
    ) == 0
    assert run_cli(
        "add-task",
        "--project-id",
        "1",
        "--title",
        "Write algorithm",
        "--assigned-to",
        "1",
        data_file=data,
    ) == 0
    assert run_cli("list-users", data_file=data) == 0
    assert run_cli("list-projects", "--user-id", "1", data_file=data) == 0
    assert run_cli("list-tasks", "--status", "todo", data_file=data) == 0
    assert run_cli("complete-task", "--task-id", "1", data_file=data) == 0
    assert run_cli("history", data_file=data) == 0

    out = capsys.readouterr().out
    assert "Created user #1" in out
    assert "Created project #1" in out
    assert "Created task #1" in out
    assert "marked as done" in out

    saved = json.loads(data.read_text(encoding="utf-8"))
    assert saved["tasks"][0]["status"] == "done"
    assert saved["tasks"][0]["assigned_to"] == 1


def test_cli_reports_missing_entity(tmp_path, capsys):
    data = tmp_path / "store.json"
    code = run_cli("add-project", "--user-id", "99", "--title", "X", data_file=data)
    captured = capsys.readouterr()
    assert code == 1
    assert "No user with id 99" in captured.out


def test_cli_rejects_invalid_status(tmp_path):
    # argparse should reject an unknown status before our handler runs.
    data = tmp_path / "store.json"
    try:
        run_cli("add-task", "--project-id", "1", "--title", "X", "--status", "nope", data_file=data)
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("expected argparse to exit on invalid choice")
