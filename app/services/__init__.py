import shutil
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.config import Config
from app.repositories.imagen_repository import ImagenRepository
from app.repositories.informe_repository import InformeRepository
from app.repositories.inspector_repository import InspectorRepository
from app.repositories.obra_repository import ObraRepository


class ObraService:
  def __init__(self):
    self.repository = ObraRepository()

  def crear(self, nombre: str, ubicacion: str, fecha_inicio: str | None = None) -> int:
    if not nombre.strip():
      raise ValueError("El nombre de la obra es obligatorio.")
    fecha = fecha_inicio or datetime.now().strftime("%Y-%m-%d")
    return self.repository.create(nombre.strip(), ubicacion.strip(), fecha)

  def listar(self):
    return self.repository.get_all()

  def obtener(self, obra_id: int):
    return self.repository.get_by_id(obra_id)


class InspectorService:
  def __init__(self):
    self.repository = InspectorRepository()

  def crear(self, nombre: str, legajo: str, especialidad: str = "") -> int:
    if not nombre.strip() or not legajo.strip():
      raise ValueError("Nombre y legajo son obligatorios.")
    return self.repository.create(nombre.strip(), legajo.strip(), especialidad.strip())

  def listar(self):
    return self.repository.get_all()

  def obtener(self, inspector_id: int):
    return self.repository.get_by_id(inspector_id)


class InformeService:
  def __init__(self):
    self.informe_repo = InformeRepository()
    self.imagen_repo = ImagenRepository()
    self.obra_repo = ObraRepository()
    self.inspector_repo = InspectorRepository()

  def crear(
    self,
    obra_id: int,
    inspector_id: int,
    observacion: str,
    archivos: list[FileStorage] | None = None,
    descripciones: list[str] | None = None,
  ) -> int:
    if not observacion.strip():
      raise ValueError("La observación no puede estar vacía.")
    if not self.obra_repo.get_by_id(obra_id):
      raise ValueError("La obra seleccionada no existe.")
    if not self.inspector_repo.get_by_id(inspector_id):
      raise ValueError("El inspector seleccionado no existe.")

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    informe_id = self.informe_repo.create(obra_id, inspector_id, fecha, observacion.strip())

    if archivos:
      self._guardar_imagenes(informe_id, archivos, descripciones or [])

    return informe_id

  def _guardar_imagenes(self, informe_id: int, archivos: list[FileStorage], descripciones: list[str]) -> None:
    Config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    informe_dir = Config.UPLOAD_DIR / str(informe_id)
    informe_dir.mkdir(parents=True, exist_ok=True)

    for index, archivo in enumerate(archivos):
      if not archivo or not archivo.filename:
        continue

      extension = Path(archivo.filename).suffix.lower()
      if extension.lstrip(".") not in Config.ALLOWED_EXTENSIONS:
        raise ValueError(f"Formato no permitido: {archivo.filename}")

      nombre_seguro = secure_filename(archivo.filename)
      nombre_final = f"{uuid4().hex}_{nombre_seguro}"
      destino = informe_dir / nombre_final
      archivo.save(destino)

      ruta_relativa = f"{informe_id}/{nombre_final}"
      descripcion = descripciones[index] if index < len(descripciones) else ""
      self.imagen_repo.create(informe_id, nombre_seguro, ruta_relativa, descripcion.strip())

  def listar(self):
    return self.informe_repo.get_all()

  def obtener(self, informe_id: int):
    informe = self.informe_repo.get_by_id(informe_id)
    if not informe:
      return None
    imagenes = self.imagen_repo.get_by_informe(informe_id)
    return {"informe": informe, "imagenes": imagenes}

  def listar_por_obra(self, obra_id: int):
    return self.informe_repo.get_by_obra(obra_id)

  def buscar(self, keyword: str):
    if not keyword.strip():
      return self.informe_repo.get_all()
    return self.informe_repo.search(keyword.strip())


class ExportService:
  def __init__(self):
    self.informe_repo = InformeRepository()
    self.obra_repo = ObraRepository()
    self.inspector_repo = InspectorRepository()
    self.imagen_repo = ImagenRepository()

  def estadisticas(self) -> dict:
    return {
      "obras": self.obra_repo.count(),
      "inspectores": self.inspector_repo.count(),
      "informes": self.informe_repo.count(),
      "imagenes": self.imagen_repo.count(),
      "ultimo_informe": self.informe_repo.last_date() or "Ninguno",
    }

  def exportar_db(self) -> Path:
    Config.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = Config.EXPORT_DIR / f"bitacora_export_{timestamp}.db"
    shutil.copy2(Config.DATABASE_PATH, destino)
    return destino

  def importar_db(self, archivo_db: FileStorage) -> None:
    if not archivo_db.filename.lower().endswith(".db"):
      raise ValueError("El archivo debe tener extensión .db")

    Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    temporal = Config.DATA_DIR / f"_import_{uuid4().hex}.db"
    archivo_db.save(temporal)

    try:
      self._validar_sqlite(temporal)
    except ValueError:
      temporal.unlink(missing_ok=True)
      raise

    backup = Config.DATABASE_PATH.with_suffix(".db.bak")
    if Config.DATABASE_PATH.exists():
      shutil.copy2(Config.DATABASE_PATH, backup)

    shutil.move(temporal, Config.DATABASE_PATH)

  @staticmethod
  def _validar_sqlite(ruta: Path) -> None:
    import sqlite3

    try:
      connection = sqlite3.connect(ruta)
      tablas = {
        row[0]
        for row in connection.execute(
          "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
      }
      connection.close()
    except sqlite3.DatabaseError as error:
      raise ValueError("El archivo no es una base SQLite válida.") from error

    requeridas = {"obras", "inspectores", "informes", "imagenes"}
    if not requeridas.issubset(tablas):
      raise ValueError("La base importada no contiene el esquema de la bitácora.")
