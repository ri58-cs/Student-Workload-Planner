import pytest
from app.database.db import init_db


@pytest.fixture
def test_db(tmp_path):
    database = str(tmp_path / "test_workload.db")
    init_db(database)
    return database
