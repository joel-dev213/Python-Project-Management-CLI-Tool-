

from __future__ import annotations

from models.base import BaseEntity, normalize_date, require_text
from models.task import Task


class Project(BaseEntity):
    _next_id = 1

    def __init__(
        self,
        title: str,
        owner_id: int,
        description: str = "",
        due_date: str | None = None,
        id: int | None = None,
    ) -> None:
        super().__init__(id)
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner_id = owner_id

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = require_text(value, "title")

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        if value is None:
            value = ""
        self._description = str(value).strip()

    @property
    def due_date(self) -> str | None:
        return self._due_date

    @due_date.setter
    def due_date(self, value) -> None:
        self._due_date = normalize_date(value)

    @property
    def owner_id(self) -> int:
        return self._owner_id

    @owner_id.setter
    def owner_id(self, value) -> None:
        try:
            owner_id = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"invalid owner_id value: {value!r}") from None
        if owner_id < 1:
            raise ValueError("owner_id must be a positive integer")
        self._owner_id = owner_id

    @property
    def owner(self):
        if self.store is None:
            return None
        return self.store.get("users", self.owner_id)

    @property
    def tasks(self) -> list[Task]:
        if self.store is None:
            return []
        return [task for task in self.store.all(Task) if task.project_id == self.id]

    def add_task(self, title: str, assigned_to=None, status: str = "todo") -> Task:
        if self.store is None:
            raise RuntimeError(f"Project #{self.id} is not attached to a store")
        return Task.create(
            store=self.store,
            project_id=self.id,
            title=title,
            assigned_to=assigned_to,
            status=status,
        )

    def complete_task(self, task_id) -> Task:
        task_id = int(task_id)
        for task in self.tasks:
            if task.id == task_id:
                task.complete()
                return task
        raise ValueError(f"Task #{task_id} does not belong to project #{self.id}")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_id": self.owner_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            title=data["title"],
            owner_id=data["owner_id"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            id=data.get("id"),
        )

    def __str__(self) -> str:
        if self.due_date:
            return f"{self.title} (due {self.due_date})"
        return f"{self.title} (no due date)"
