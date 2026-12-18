import json

from models import Project, Task, User
from utils.storage import Store


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "store.json"
    store = Store(path)
    user = User.create(store, name="Ada", email="ada@example.com")
    project = Project.create(store, title="Engine", owner_id=user.id, due_date="2026-12-31")
    Task.create(store, title="Write algorithm", project_id=project.id, assigned_to=user.id)
    assert store.save() is True

    loaded = Store.load(path)
    assert len(loaded.all(User)) == 1
    assert len(loaded.all(Project)) == 1
    assert len(loaded.all(Task)) == 1

    loaded_user = loaded.get(User, 1)
    assert loaded_user.name == "Ada"
    assert loaded_user.projects[0].title == "Engine"
    assert loaded_user.projects[0].tasks[0].assignee.email == "ada@example.com"


def test_load_missing_file_returns_empty_store(tmp_path):
    store = Store.load(tmp_path / "missing.json")
    assert store.all(User) == []
    assert store.all(Project) == []
    assert store.all(Task) == []


def test_load_malformed_json_returns_empty_store(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    store = Store.load(path)
    assert store.all(User) == []


def test_load_skips_invalid_records(tmp_path):
    path = tmp_path / "mixed.json"
    path.write_text(
        json.dumps(
            {
                "users": [
                    {"id": 1, "name": "Ada", "email": "ada@example.com"},
                    {"id": 2, "name": "", "email": "bad"},
                    "not-a-dict",
                ],
                "projects": [],
                "tasks": [],
            }
        ),
        encoding="utf-8",
    )
    store = Store.load(path)
    users = store.all(User)
    assert len(users) == 1
    assert users[0].name == "Ada"


def test_save_reports_failure(tmp_path):
    # Use a directory path as the "file" to force an OS error.
    path = tmp_path / "store.json"
    path.mkdir()
    store = Store(path)
    assert store.save() is False
