import sqlite3
from contextlib import contextmanager

from app.config import Config


def get_connection() -> sqlite3.Connection:
  connection = sqlite3.connect(Config.DATABASE_PATH, check_same_thread=False)
  connection.row_factory = sqlite3.Row
  connection.execute("PRAGMA foreign_keys = ON")
  return connection


@contextmanager
def get_db():
  connection = get_connection()
  try:
    yield connection
    connection.commit()
  except Exception:
    connection.rollback()
    raise
  finally:
    connection.close()
