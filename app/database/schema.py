SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS obras (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  ubicacion TEXT,
  fecha_inicio TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'activa',
  created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS inspectores (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  legajo TEXT NOT NULL UNIQUE,
  especialidad TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS informes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  obra_id INTEGER NOT NULL,
  inspector_id INTEGER NOT NULL,
  fecha TEXT NOT NULL,
  observacion TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
  FOREIGN KEY (obra_id) REFERENCES obras(id) ON DELETE CASCADE,
  FOREIGN KEY (inspector_id) REFERENCES inspectores(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS imagenes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  informe_id INTEGER NOT NULL,
  nombre_archivo TEXT NOT NULL,
  ruta_relativa TEXT NOT NULL,
  descripcion TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
  FOREIGN KEY (informe_id) REFERENCES informes(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_informes_obra ON informes(obra_id);
CREATE INDEX IF NOT EXISTS idx_informes_inspector ON informes(inspector_id);
CREATE INDEX IF NOT EXISTS idx_imagenes_informe ON imagenes(informe_id);
"""


def init_database(connection) -> None:
  connection.executescript(SCHEMA_SQL)
  connection.commit()
