from app.database.connection import get_db


class ImagenRepository:
  def create(self, informe_id: int, nombre_archivo: str, ruta_relativa: str, descripcion: str = "") -> int:
    with get_db() as db:
      cursor = db.execute(
        """
        INSERT INTO imagenes (informe_id, nombre_archivo, ruta_relativa, descripcion)
        VALUES (?, ?, ?, ?)
        """,
        (informe_id, nombre_archivo, ruta_relativa, descripcion),
      )
      return cursor.lastrowid

  def get_by_informe(self, informe_id: int):
    with get_db() as db:
      return db.execute(
        "SELECT * FROM imagenes WHERE informe_id = ? ORDER BY created_at",
        (informe_id,),
      ).fetchall()

  def count(self) -> int:
    with get_db() as db:
      return db.execute("SELECT COUNT(*) AS total FROM imagenes").fetchone()["total"]
