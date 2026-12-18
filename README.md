# tracker

A small argparse-based CLI for tracking users, their projects, and tasks. Data is
persisted to `data/store.json` using the standard `json` module.

## Features

- Object-oriented model with inheritance and validation (`Person` → `User`, shared `BaseEntity`)
- One-to-many relationships: a user owns projects, a project owns tasks
- argparse CLI with subcommands, help text, and friendly error handling
- JSON persistence with graceful handling for missing/malformed data files
- Rich terminal tables/messages (`rich`) and flexible due-date parsing (`python-dateutil`)
- Pytest unit tests for models, storage, and CLI commands

## Setup

Using pip:

```bash
python3 -m pip install -r requirements.txt
```

Using Pipenv:

```bash
pipenv install --dev
pipenv shell
```

## Usage

Run commands from this directory with `python3 main.py ...`.

```bash
python3 main.py add-user --name "Ada Lovelace" --email ada@example.com
python3 main.py add-project --user-id 1 --title "Engine" --due-date 2026-12-31
python3 main.py add-task --project-id 1 --title "Write algorithm" --assigned-to 1
python3 main.py list-users
python3 main.py list-projects --user-id 1
python3 main.py list-tasks --status todo
python3 main.py assign-task --task-id 1 --user-id 1
python3 main.py complete-task --task-id 1
python3 main.py history
```

Use `--data path/to/file.json` before the subcommand to choose another storage
file. `history` lists actions emitted through the hook registry during the
current CLI invocation.

## Project structure

- `main.py` — argparse CLI entry point and command handlers
- `models/` — `BaseEntity`/`Person` shared logic, `User`, `Project`, `Task`
- `utils/storage.py` — JSON load/save with missing/malformed file handling
- `utils/helpers.py` — rich console output and a small hook registry
- `tests/` — pytest tests for models, persistence, and CLI behavior
- `data/` — local JSON storage (created on first write)

## Testing

```bash
python3 -m pytest -q
```
