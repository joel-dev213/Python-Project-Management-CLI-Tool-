"""JSON-backed persistence for users, projects, and tasks."""

from __future__ import annotations

import json
from pathlib import Path

from models import Project, Task, User
from utils.helpers import error, warn


class Store:
    """In-memory collections that load from and save to a JSON file."""

    MODEL_BY_KEY = {"users": User, "projects": Project, "tasks": Task}

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.users: dict[int, User] = {}
        self.projects: dict[int, Project] = {}
        self.tasks: dict[int, Task] = {}

    @classmethod
    def load(cls, path: str | Path) -> "Store":
        """Load a store; missing or malformed files yield an empty store."""
        store = cls(path)
        try:
            with store.path.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except FileNotFoundError:
            return store
        except (OSError, json.JSONDecodeError) as exc:
            warn(f"Could not read {store.path} ({exc}); starting with an empty store.")
            return store

        if not isinstance(data, dict):
            warn(f"Unexpected data format in {store.path}; starting with an empty store.")
            return store

        for key, model in cls.MODEL_BY_KEY.items():
            records = data.get(key, [])
            if not isinstance(records, list):
                warn(f"Ignoring malformed '{key}' section in {store.path}.")
                continue
            for record in records:
                try:
                    if not isinstance(record, dict):
                        raise ValueError("expected a JSON object")
                    store.add(model.from_dict(record))
                except (KeyError, TypeError, ValueError) as exc:
                    warn(f"Skipping invalid {key[:-1]} record {record!r}: {exc}")
        return store

    def add(self, entity):
        """Register an entity and give it a back-reference to this store."""
        collection = self._collection(entity)
        if entity.id in collection:
            raise ValueError(f"Duplicate id {entity.id} for {type(entity).__name__}")
        collection[entity.id] = entity
        entity.store = self
        return entity

    def all(self, entity) -> list:
        """Return all entities of a class (or collection name)."""
        return list(self._collection(entity).values())

    def get(self, entity, id):
        """Return an entity by id, or ``None`` when not found/invalid."""
        try:
            key = int(id)
        except (TypeError, ValueError):
            return None
        return self._collection(entity).get(key)

    def _collection(self, entity) -> dict:
        if isinstance(entity, str):
            key = entity
        elif isinstance(entity, type):
            key = f"{entity.__name__.lower()}s"
        else:
            key = f"{type(entity).__name__.lower()}s"
        if key not in self.MODEL_BY_KEY:
            raise ValueError(f"unknown entity collection: {key!r}")
        return getattr(self, key)

    def to_dict(self) -> dict:
        return {
            key: [entity.to_dict() for entity in getattr(self, key).values()]
            for key in self.MODEL_BY_KEY
        }

    def save(self) -> bool:
        """Write all collections to JSON; report failures instead of crashing."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("w", encoding="utf-8") as handle:
                json.dump(self.to_dict(), handle, indent=2)
                handle.write("\n")
        except OSError as exc:
            error(f"Could not save {self.path}: {exc}")
            return False
        return True
