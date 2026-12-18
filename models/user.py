

from __future__ import annotations

from models.base import Person
from models.project import Project


class User(Person):
    _next_id = 1

    def __init__(self, name: str, email: str, id: int | None = None) -> None:
        super().__init__(name, email, id=id)

    @property
    def projects(self) -> list[Project]:
        """All projects owned by this user (one-to-many relationship)."""
        if self.store is None:
            return []
        return [p for p in self.store.all(Project) if p.owner_id == self.id]

    def add_project(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
    ) -> Project:
        """Convenience method that creates a project owned by this user."""
        if self.store is None:
            raise RuntimeError(f"User #{self.id} is not attached to a store")
        return Project.create(
            store=self.store,
            owner_id=self.id,
            title=title,
            description=description,
            due_date=due_date,
        )

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email}

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(name=data["name"], email=data["email"], id=data.get("id"))

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"
