"""CLI entry point for the users / projects / tasks tracker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from models import Project, Task, User
from utils.helpers import error, hooks, print_table, success
from utils.storage import Store

DEFAULT_DATA_FILE = Path(__file__).resolve().parent / "data" / "store.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="Track users, projects, and tasks from the terminal.",
    )
    parser.add_argument(
        "--data",
        default=str(DEFAULT_DATA_FILE),
        help=f"path to the JSON data file (default: {DEFAULT_DATA_FILE})",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_user = commands.add_parser("add-user", help="create a user")
    add_user.add_argument("--name", required=True)
    add_user.add_argument("--email", required=True)

    add_project = commands.add_parser("add-project", help="create a project for a user")
    add_project.add_argument("--user-id", type=int, required=True)
    add_project.add_argument("--title", required=True)
    add_project.add_argument("--description", default="")
    add_project.add_argument("--due-date", help="YYYY-MM-DD")

    add_task = commands.add_parser("add-task", help="create a task in a project")
    add_task.add_argument("--project-id", type=int, required=True)
    add_task.add_argument("--title", required=True)
    add_task.add_argument("--assigned-to", type=int, help="id of the assigned user")
    add_task.add_argument("--status", default="todo", choices=Task.STATUSES)

    commands.add_parser("list-users", help="list all users")

    list_projects = commands.add_parser("list-projects", help="list projects")
    list_projects.add_argument("--user-id", type=int, help="only this user's projects")

    list_tasks = commands.add_parser("list-tasks", help="list tasks")
    list_tasks.add_argument("--project-id", type=int, help="only this project's tasks")
    list_tasks.add_argument("--status", choices=Task.STATUSES, help="only this status")

    complete = commands.add_parser("complete-task", help="mark a task as done")
    complete.add_argument("--task-id", type=int, required=True)

    assign = commands.add_parser("assign-task", help="assign a task to a user")
    assign.add_argument("--task-id", type=int, required=True)
    assign.add_argument("--user-id", type=int, required=True)

    commands.add_parser("history", help="show actions from this session")

    return parser


def _require(store: Store, model, id: int):
    entity = store.get(model, id)
    if entity is None:
        raise ValueError(f"No {model.__name__.lower()} with id {id}")
    return entity


def cmd_add_user(args, store: Store) -> None:
    user = User.create(store, name=args.name, email=args.email)
    store.save()
    hooks.emit("user.added", f"Created user #{user.id}: {user.name}")
    success(f"Created user #{user.id}: {user}")


def cmd_add_project(args, store: Store) -> None:
    user = _require(store, User, args.user_id)
    project = user.add_project(
        title=args.title,
        description=args.description,
        due_date=args.due_date,
    )
    store.save()
    hooks.emit("project.added", f"Created project #{project.id}: {project.title}")
    success(f"Created project #{project.id}: {project.title} for {user.name}")


def cmd_add_task(args, store: Store) -> None:
    project = _require(store, Project, args.project_id)
    if args.assigned_to is not None:
        _require(store, User, args.assigned_to)
    task = project.add_task(
        title=args.title,
        assigned_to=args.assigned_to,
        status=args.status,
    )
    store.save()
    hooks.emit("task.added", f"Created task #{task.id}: {task.title}")
    success(f"Created task #{task.id}: {task.title} in {project.title}")


def cmd_list_users(args, store: Store) -> None:
    rows = [
        (user.id, user.name, user.email, len(user.projects))
        for user in store.all(User)
    ]
    print_table("Users", ["ID", "Name", "Email", "Projects"], rows)


def cmd_list_projects(args, store: Store) -> None:
    projects = store.all(Project)
    if args.user_id is not None:
        _require(store, User, args.user_id)
        projects = [p for p in projects if p.owner_id == args.user_id]
    rows = []
    for project in projects:
        owner = project.owner
        tasks = project.tasks
        rows.append(
            (
                project.id,
                project.title,
                owner.name if owner else f"#{project.owner_id}",
                project.due_date or "-",
                len(tasks),
                sum(t.status == "done" for t in tasks),
            )
        )
    print_table(
        "Projects",
        ["ID", "Title", "Owner", "Due date", "Tasks", "Done"],
        rows,
    )


def cmd_list_tasks(args, store: Store) -> None:
    tasks = store.all(Task)
    if args.project_id is not None:
        _require(store, Project, args.project_id)
        tasks = [t for t in tasks if t.project_id == args.project_id]
    if args.status is not None:
        tasks = [t for t in tasks if t.status == args.status]
    rows = []
    for task in tasks:
        project = task.project
        assignee = task.assignee
        rows.append(
            (
                task.id,
                task.title,
                task.status,
                project.title if project else f"#{task.project_id}",
                assignee.name if assignee else "-",
            )
        )
    print_table(
        "Tasks",
        ["ID", "Title", "Status", "Project", "Assigned to"],
        rows,
    )


def cmd_complete_task(args, store: Store) -> None:
    task = _require(store, Task, args.task_id)
    task.complete()
    store.save()
    hooks.emit("task.completed", f"Completed task #{task.id}: {task.title}")
    success(f"Task #{task.id} marked as done.")


def cmd_assign_task(args, store: Store) -> None:
    task = _require(store, Task, args.task_id)
    user = _require(store, User, args.user_id)
    task.assigned_to = user.id
    store.save()
    hooks.emit("task.assigned", f"Assigned task #{task.id} to {user.name}")
    success(f"Task #{task.id} assigned to {user.name}.")


def cmd_history(args, store: Store) -> None:
    rows = [(index, message) for index, message in enumerate(hooks.history, start=1)]
    print_table("Session history", ["#", "Action"], rows)


HANDLERS = {
    "add-user": cmd_add_user,
    "add-project": cmd_add_project,
    "add-task": cmd_add_task,
    "list-users": cmd_list_users,
    "list-projects": cmd_list_projects,
    "list-tasks": cmd_list_tasks,
    "complete-task": cmd_complete_task,
    "assign-task": cmd_assign_task,
    "history": cmd_history,
}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = Store.load(args.data)
    try:
        HANDLERS[args.command](args, store)
    except (ValueError, TypeError, RuntimeError) as exc:
        error(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
