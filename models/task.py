

from __future__ import annotations

from models.base import BaseEntity, require_text


class Task(BaseEntity):
    _next_id = 1
    STATUSES = ("todo", "in-progress", "done")

    def __init__(
        self,
        title: str,
        project_id: int,
        status: str = "todo",
        assigned_to: int | None = None,
        id: int | None = None,
    ) -> None:
        super().__init__(id)
        self.title = title
        self.project_id = int(project_id)
        self.status = status
        self.assigned_to = assigned_to

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = require_text(value, "title")

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        text = str(value).strip().lower().replace("_", "-")
        if text not in self.STATUSES:
            choices = ", ".join(self.STATUSES)
            raise ValueError(f"invalid status {value!r}; choose from: {choices}")
        self._status = text

    @property
    def assigned_to(self) -> int | None:
        """Id of the assigned user, or ``None``."""
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value) -> None:
        if value is None or value == "":
            self._assigned_to = None
            return
        if hasattr(value, "id"):  # allow passing a User object directly
            value = value.id
        try:
            self._assigned_to = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"invalid assigned_to value: {value!r}") from None

    @property
    def project(self):
        return self.store.get("projects", self.project_id) if self.store else None

    @property
    def assignee(self):
        return self.store.get("users", self.assigned_to) if self.store and self.assigned_to else None

    def complete(self) -> None:
        """Mark this task as done."""
        self.status = "done"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "project_id": self.project_id,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            title=data["title"],
            project_id=data["project_id"],
            status=data.get("status", "todo"),
            assigned_to=data.get("assigned_to"),
            id=data.get("id"),
        )

    def __str__(self) -> str:
        return f"{self.title} [{self.status}]"
