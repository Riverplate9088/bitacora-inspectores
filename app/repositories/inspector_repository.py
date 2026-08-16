from app.database.connection import get_db


class InspectorRepository:
  def create(self, nombre: str, legajo: str, especialidad: str = "") -> int:
    with get_db() as db:
      cursor = db.execute(
        "INSERT INTO inspectores (nombre, legajo, especialidad) VALUES (?, ?, ?)",
        (nombre, legajo, especialidad),
      )
      return cursor.lastrowid

  def get_all(self):
    with get_db() as db:
      return db.execute("SELECT * FROM inspectores ORDER BY nombre").fetchall()

  def get_by_id(self, inspector_id: int):
    with get_db() as db:
      return db.execute("SELECT * FROM inspectores WHERE id = ?", (inspector_id,)).fetchone()

  def count(self) -> int:
    with get_db() as db:
      return db.execute("SELECT COUNT(*) AS total FROM inspectores").fetchone()["total"]
