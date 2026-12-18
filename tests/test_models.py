import pytest

from models import Project, Task, User


def test_user_create_and_projects_relationship(store):
    user = User.create(store, name="Ada Lovelace", email="ADA@EXAMPLE.COM")
    assert user.id == 1
    assert user.email == "ada@example.com"
    assert user.projects == []

    project = user.add_project(title="Engine", description=" Analytical engine ", due_date="2026-12-31")
    assert project.owner_id == user.id
    assert project.owner is user
    assert user.projects == [project]


def test_user_validation():
    with pytest.raises(ValueError):
        User(name="", email="a@example.com")
    with pytest.raises(ValueError):
        User(name="Ada", email="not-an-email")


def test_project_validation_and_dates(store):
    user = User.create(store, name="Ada", email="ada@example.com")
    project = Project.create(store, title="Engine", owner_id=user.id, due_date="Dec 31 2026")
    assert project.due_date == "2026-12-31"

    with pytest.raises(ValueError):
        Project.create(store, title=" ", owner_id=user.id)
    with pytest.raises(ValueError):
        Project.create(store, title="Bad date", owner_id=user.id, due_date="not-a-date")
    with pytest.raises(ValueError):
        Project.create(store, title="Bad owner", owner_id=0)


def test_task_status_assignment_and_completion(store):
    user = User.create(store, name="Ada", email="ada@example.com")
    project = Project.create(store, title="Engine", owner_id=user.id)
    task = project.add_task(title="Write algorithm", assigned_to=user, status="in-progress")

    assert task.project is project
    assert task.assignee is user
    assert task.status == "in-progress"

    task.complete()
    assert task.status == "done"

    with pytest.raises(ValueError):
        task.status = "blocked"


def test_project_complete_task_scoped(store):
    user = User.create(store, name="Ada", email="ada@example.com")
    p1 = Project.create(store, title="One", owner_id=user.id)
    p2 = Project.create(store, title="Two", owner_id=user.id)
    t1 = p1.add_task(title="Inside")
    p2.add_task(title="Outside")

    completed = p1.complete_task(t1.id)
    assert completed.status == "done"

    with pytest.raises(ValueError):
        p1.complete_task(999)


def test_complete_task_rejects_other_project(store):
    user = User.create(store, name="Ada", email="ada@example.com")
    p1 = Project.create(store, title="One", owner_id=user.id)
    p2 = Project.create(store, title="Two", owner_id=user.id)
    other = p2.add_task(title="Other project task")
    with pytest.raises(ValueError):
        p1.complete_task(other.id)
