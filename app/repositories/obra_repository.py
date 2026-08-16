from app.database.connection import get_db


class ObraRepository:
  def create(self, nombre: str, ubicacion: str, fecha_inicio: str, estado: str = "activa") -> int:
    with get_db() as db:
      cursor = db.execute(
        "INSERT INTO obras (nombre, ubicacion, fecha_inicio, estado) VALUES (?, ?, ?, ?)",
        (nombre, ubicacion, fecha_inicio, estado),
      )
      return cursor.lastrowid

  def get_all(self):
    with get_db() as db:
      return db.execute("SELECT * FROM obras ORDER BY nombre").fetchall()

  def get_by_id(self, obra_id: int):
    with get_db() as db:
      return db.execute("SELECT * FROM obras WHERE id = ?", (obra_id,)).fetchone()

  def count(self) -> int:
    with get_db() as db:
      return db.execute("SELECT COUNT(*) AS total FROM obras").fetchone()["total"]
