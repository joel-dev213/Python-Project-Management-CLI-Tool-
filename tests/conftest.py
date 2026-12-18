import pytest

from models import Project, Task, User
from utils.storage import Store


@pytest.fixture(autouse=True)
def reset_ids():
    """Keep ID counters deterministic across tests."""
    for cls in (User, Project, Task):
        cls.reset_ids()
    yield
    for cls in (User, Project, Task):
        cls.reset_ids()


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "store.json")
