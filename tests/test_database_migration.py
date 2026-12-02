import sqlite3

from cynthia.utils.db import DB_PATH
from cynthia.utils.db import Database as CoreDatabase
from cynthia.utils.drive import Drive

from cyllm.database import Database


def test_existing_llm_data_survives_core_and_plugin_initialization(tmp_path):
    database_path = tmp_path / DB_PATH
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "CREATE TABLE llm_lessons (id INTEGER PRIMARY KEY, section TEXT, "
            "text TEXT, created_at REAL, updated_at REAL)"
        )
        connection.execute(
            "INSERT INTO llm_lessons VALUES (1, 'style', 'Keep it short', 1, 1)"
        )
    drive = Drive(tmp_path)
    CoreDatabase(drive)
    database = Database(drive)
    assert database.lessons()[0]["text"] == "Keep it short"
    assert database.add_lesson("style", "Stay kind") is not None
    assert len(database.lessons()) == 2


def test_core_does_not_create_llm_tables_without_plugin(tmp_path):
    CoreDatabase(Drive(tmp_path))
    with sqlite3.connect(tmp_path / DB_PATH) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
    assert "llm_lessons" not in tables
    assert "chatter_memory" not in tables
