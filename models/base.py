"""Shared behavior for the object model: IDs, lookups, and validation."""

from __future__ import annotations

from datetime import datetime


class BaseEntity:
    """Base class for persisted entities.

    Subclasses declare their own ``_next_id`` counter and implement
    ``to_dict`` / ``from_dict`` so :class:`~utils.storage.Store` can
    serialize them.
    """

    _next_id = 1

    def __init__(self, id: int | None = None) -> None:
        self.id = self._allocate_id(id)
        self.store = None  # injected by Store when the object is registered

    @classmethod
    def _allocate_id(cls, id: int | None) -> int:
        """Use a class-level counter, or adopt an explicit id from storage."""
        allocated = cls._next_id if id is None else int(id)
        cls._next_id = max(cls._next_id, allocated + 1)
        return allocated

    @classmethod
    def reset_ids(cls, start: int = 1) -> None:
        """Reset this class's ID counter (mainly useful in tests)."""
        cls._next_id = start

    @classmethod
    def all(cls, store):
        """Retrieve every stored instance of this class."""
        return store.all(cls)

    @classmethod
    def get(cls, store, id: int):
        """Retrieve one stored instance by id, or ``None``."""
        return store.get(cls, id)

    @classmethod
    def create(cls, store, **kwargs):
        """Create an instance, register it with the store, and return it."""
        return store.add(cls(**kwargs))

    def to_dict(self) -> dict:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, data: dict):
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"<{type(self).__name__} #{self.id}: {self}>"


class Person(BaseEntity):
    """A human with validated name and email attributes."""

    def __init__(self, name: str, email: str, id: int | None = None) -> None:
        super().__init__(id)
        self.name = name
        self.email = email

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = require_text(value, "name")

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        text = require_text(value, "email").lower()
        if "@" not in text or "." not in text.split("@")[-1]:
            raise ValueError(f"invalid email address: {value!r}")
        self._email = text


def require_text(value, field: str) -> str:
    """Strip a value and reject empty input."""
    text = str(value).strip()
    if not text:
        raise ValueError(f"{field} cannot be empty")
    return text


def normalize_date(value) -> str | None:
    """Validate/normalize a due date to YYYY-MM-DD; ``None``/empty is allowed.

    Accepts strict ISO dates first, then uses ``python-dateutil`` for flexible
    parsing, and stores a consistent ISO date string.
    """
    if value in (None, ""):
        return None
    text = str(value).strip()
    # Prefer strict canonical format.
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        try:
            from dateutil.parser import parse as parse_date

            parsed = parse_date(text)
        except (ImportError, ValueError, OverflowError, TypeError):
            raise ValueError(
                f"due_date must be a valid date (YYYY-MM-DD preferred, got {text!r})"
            ) from None
    return parsed.strftime("%Y-%m-%d")
