from app.database.connection import get_db


class InformeRepository:
  def create(self, obra_id: int, inspector_id: int, fecha: str, observacion: str) -> int:
    with get_db() as db:
      cursor = db.execute(
        """
        INSERT INTO informes (obra_id, inspector_id, fecha, observacion)
        VALUES (?, ?, ?, ?)
        """,
        (obra_id, inspector_id, fecha, observacion),
      )
      return cursor.lastrowid

  def get_all(self):
    with get_db() as db:
      return db.execute(
        """
        SELECT
          i.*,
          o.nombre AS obra_nombre,
          ins.nombre AS inspector_nombre
        FROM informes i
        JOIN obras o ON i.obra_id = o.id
        JOIN inspectores ins ON i.inspector_id = ins.id
        ORDER BY i.fecha DESC
        """
      ).fetchall()

  def get_by_id(self, informe_id: int):
    with get_db() as db:
      return db.execute(
        """
        SELECT
          i.*,
          o.nombre AS obra_nombre,
          ins.nombre AS inspector_nombre
        FROM informes i
        JOIN obras o ON i.obra_id = o.id
        JOIN inspectores ins ON i.inspector_id = ins.id
        WHERE i.id = ?
        """,
        (informe_id,),
      ).fetchone()

  def get_by_obra(self, obra_id: int):
    with get_db() as db:
      return db.execute(
        """
        SELECT
          i.*,
          ins.nombre AS inspector_nombre
        FROM informes i
        JOIN inspectores ins ON i.inspector_id = ins.id
        WHERE i.obra_id = ?
        ORDER BY i.fecha DESC
        """,
        (obra_id,),
      ).fetchall()

  def search(self, keyword: str):
    with get_db() as db:
      return db.execute(
        """
        SELECT
          i.*,
          o.nombre AS obra_nombre,
          ins.nombre AS inspector_nombre
        FROM informes i
        JOIN obras o ON i.obra_id = o.id
        JOIN inspectores ins ON i.inspector_id = ins.id
        WHERE i.observacion LIKE ?
        ORDER BY i.fecha DESC
        """,
        (f"%{keyword}%",),
      ).fetchall()

  def count(self) -> int:
    with get_db() as db:
      return db.execute("SELECT COUNT(*) AS total FROM informes").fetchone()["total"]

  def last_date(self) -> str | None:
    with get_db() as db:
      row = db.execute("SELECT fecha FROM informes ORDER BY fecha DESC LIMIT 1").fetchone()
      return row["fecha"] if row else None
