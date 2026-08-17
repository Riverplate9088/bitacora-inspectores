# Bitácora de Campo para Inspectores de Obra

MVP **offline-first** para registrar informes de inspección en obras de construcción. Permite cargar observaciones y fotos, almacenar todo en una base SQLite local y exportar/importar la base completa en un archivo `.db`.

**Asignatura:** Prácticas Profesionalizantes II · ISFT N° 177 · Cursada 2026

---

## Tabla de contenidos

1. [¿Qué hace este proyecto?](#qué-hace-este-proyecto)
2. [Cómo funciona por dentro](#cómo-funciona-por-dentro)
3. [Requisitos previos](#requisitos-previos)
4. [Instalación y puesta en marcha](#instalación-y-puesta-en-marcha)
5. [Guía de uso paso a paso](#guía-de-uso-paso-a-paso)
6. [Exportar e importar datos](#exportar-e-importar-datos)
7. [Variables de entorno](#variables-de-entorno)
8. [Estructura del proyecto](#estructura-del-proyecto)
9. [Solución de problemas](#solución-de-problemas)
10. [Git y buenas prácticas](#git-y-buenas-prácticas)

---

## ¿Qué hace este proyecto?

La aplicación resuelve un problema concreto: **los inspectores de obra en zonas sin internet** necesitan registrar visitas, observaciones y fotos sin depender de servicios en la nube.

Con esta bitácora podés:

- Registrar **obras** (nombre, ubicación, fecha de inicio).
- Registrar **inspectores** (nombre, legajo único, especialidad).
- Crear **informes** vinculados a una obra y un inspector, con texto y múltiples imágenes.
- **Buscar** informes por palabra clave.
- **Exportar** toda la base de datos a un archivo `.db` para respaldo o entrega.
- **Importar** un `.db` previamente exportado para restaurar o sincronizar datos en otra máquina.

Todo funciona en el navegador, en `http://localhost:5000`, sin conexión a internet una vez levantado el servidor.

---

## Cómo funciona por dentro

### Arquitectura en capas

El proyecto sigue una separación clara de responsabilidades:

```
Navegador (HTML/CSS/JS)
        ↓
Rutas Flask (app/routes/)
        ↓
Servicios de negocio (app/services/)
        ↓
Repositorios (app/repositories/)
        ↓
SQLite (bitacora.db) + imágenes en disco (data/uploads/)
```

| Capa | Responsabilidad |
|------|-----------------|
| **Rutas** | Recibe peticiones HTTP, valida formularios y devuelve páginas o archivos. |
| **Servicios** | Aplica reglas de negocio (validaciones, guardado de imágenes, exportación). |
| **Repositorios** | Ejecuta consultas SQL contra SQLite. |
| **Base de datos** | Persiste obras, inspectores, informes e imágenes. |

### Modelo de datos

La base SQLite tiene 4 tablas principales:

| Tabla | Campos clave | Relación |
|-------|--------------|----------|
| `obras` | nombre, ubicación, fecha_inicio, estado | Una obra tiene muchos informes |
| `inspectores` | nombre, legajo (único), especialidad | Un inspector tiene muchos informes |
| `informes` | obra_id, inspector_id, fecha, observación | Pertenece a una obra y un inspector |
| `imagenes` | informe_id, ruta_relativa, descripción | Pertenece a un informe |

Las imágenes se guardan en disco dentro de `data/uploads/<informe_id>/` y en la tabla `imagenes` solo se guarda la ruta relativa.

### Flujo típico de un informe

1. El inspector crea (o ya tiene cargada) una **obra** y su perfil de **inspector**.
2. Entra a **Nuevo informe**, elige obra e inspector, escribe la observación y adjunta fotos.
3. El servicio valida los datos, crea el registro en `informes` y guarda cada imagen en disco.
4. Desde el inicio puede **exportar** el `.db` completo para llevarlo a otra PC o hacer respaldo.

### Contenedores Docker

Con Docker Compose se levantan dos servicios:

- **`db`**: contenedor Alpine con SQLite que prepara el volumen `/data` (base + carpetas de uploads y exports).
- **`app`**: aplicación Flask en Python 3.11 que comparte el mismo volumen con `db`.

Ambos comparten el volumen `bitacora_data`, por lo que los datos persisten aunque se reinicien los contenedores.

---

## Requisitos previos

Elegí **una** de las dos formas de ejecutar el proyecto.

### Opción A — Con Docker (recomendado)

| Requisito | Versión mínima |
|-----------|----------------|
| Docker Engine | 20.10+ |
| Docker Compose | v2 (`docker compose`, sin guión) |

Verificá que Docker esté instalado:

```bash
docker --version
docker compose version
```

En Ubuntu, si no tenés Compose v2:

```bash
sudo apt update
sudo apt install docker.io docker-compose-v2
sudo usermod -aG docker $USER   # cerrá sesión y volvé a entrar
```

### Opción B — Sin Docker (desarrollo local)

| Requisito | Versión mínima |
|-----------|----------------|
| Python | 3.11 |
| pip | actualizado |
| Git | cualquier versión reciente |

Verificá Python:

```bash
python3 --version
```

---

## Instalación y puesta en marcha

### 1. Clonar el repositorio

```bash
git clone https://github.com/Riverplate9088/bitacora-inspectores.git
cd bitacora-inspectores
```

Si te pasaron el proyecto en un ZIP, descomprimilo y entrá a la carpeta:

```bash
cd bitacora-inspectores
```

### 2A. Levantar con Docker (recomendado)

**Forma rápida** (script que limpia contenedores viejos y elige Compose v1 o v2):

```bash
chmod +x scripts/docker-up.sh
./scripts/docker-up.sh
```

**Forma manual:**

```bash
docker compose up --build
```

La primera vez puede tardar unos minutos mientras descarga imágenes y construye los contenedores.

Cuando veas en la terminal algo como:

```
bitacora-app  |  * Running on http://0.0.0.0:5000
```

abrí el navegador en: **http://localhost:5000**

**Detener la aplicación:**

- Con el script corriendo en primer plano: `Ctrl + C`
- Para bajar todo en segundo plano:

```bash
docker compose down
```

**Volver a levantar** (sin reconstruir, si no hubo cambios de código):

```bash
docker compose up
```

### 2B. Levantar sin Docker (local)

```bash
# 1. Crear entorno virtual
python3 -m venv .venv

# 2. Activar entorno (Linux/macOS)
source .venv/bin/activate

# En Windows (PowerShell):
# .venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Crear carpetas de datos
mkdir -p data/uploads data/exports

# 5. Iniciar servidor
python run.py
```

Abrí: **http://localhost:5000**

Al iniciar, la app crea automáticamente `data/bitacora.db` con el esquema de tablas si no existe.

**Detener:** `Ctrl + C` en la terminal.

---

## Guía de uso paso a paso

### Pantalla de inicio (`/`)

Muestra estadísticas (cantidad de obras, inspectores, informes e imágenes), los últimos informes y el formulario para importar una base `.db`.

### 1. Crear una obra

1. Menú → **Obras** (`/obras`).
2. Completar:
   - **Nombre** (obligatorio), ej: `Ruta Provincial 12`.
   - **Ubicación**, ej: `Km 45, Zona rural`.
   - **Fecha de inicio** (opcional; si no se indica, usa la fecha actual).
3. Clic en **Registrar obra**.

### 2. Crear un inspector

1. Menú → **Inspectores** (`/inspectores`).
2. Completar:
   - **Nombre** (obligatorio).
   - **Legajo** (obligatorio y único), ej: `INS-001`.
   - **Especialidad** (opcional), ej: `Vial`.
3. Clic en **Registrar inspector**.

### 3. Registrar un informe con fotos

1. Desde el inicio o el menú → **+ Nuevo informe** (`/informes/nuevo`).
2. Seleccionar **obra** e **inspector**.
3. Escribir la **observación** (obligatoria).
4. Adjuntar una o más **imágenes** (PNG, JPG, JPEG, GIF, WEBP; máx. 16 MB por archivo).
5. Opcionalmente agregar descripción por imagen.
6. Clic en **Guardar informe**.

### 4. Consultar informes

- **Listado general** (`/informes`): todos los informes, con buscador por texto.
- **Detalle de informe** (`/informes/<id>`): observación completa y galería de fotos.
- **Detalle de obra** (`/obras/<id>`): informes asociados a esa obra.

### Rutas disponibles

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Inicio y estadísticas |
| `/obras` | GET, POST | Listar y crear obras |
| `/obras/<id>` | GET | Detalle de obra e informes |
| `/inspectores` | GET, POST | Listar y crear inspectores |
| `/informes` | GET | Listar y buscar informes |
| `/informes/nuevo` | GET, POST | Formulario de nuevo informe |
| `/informes/<id>` | GET | Detalle de informe |
| `/exportar` | GET | Descarga copia de la base `.db` |
| `/importar` | POST | Restaura base desde `.db` |
| `/uploads/<ruta>` | GET | Sirve imágenes almacenadas |

---

## Exportar e importar datos

### Exportar

1. En la pantalla de inicio, clic en **Exportar base .db**.
2. Se descarga un archivo como `bitacora_export_20260816_153000.db`.
3. Ese archivo contiene **toda** la información: obras, inspectores, informes y metadatos de imágenes.

> **Nota:** Las imágenes en sí están en `data/uploads/`. Si vas a mover datos a otra máquina sin Docker, copiá también esa carpeta o usá un `.db` exportado desde un entorno donde las rutas coincidan.

### Importar

1. En el inicio, sección **Importar base de datos**.
2. Seleccionar un archivo `.db` exportado previamente.
3. Clic en **Importar archivo .db**.

La app valida que el archivo sea SQLite válido y que contenga las tablas `obras`, `inspectores`, `informes` e `imagenes`. Si ya existía una base, guarda un respaldo en `data/bitacora.db.bak` antes de reemplazarla.

---

## Variables de entorno

Opcionales. Si no se definen, se usan los valores por defecto de abajo.

| Variable | Por defecto (local) | Por defecto (Docker) | Descripción |
|----------|---------------------|----------------------|-------------|
| `DATA_DIR` | `./data` | `/data` | Carpeta raíz de datos |
| `DATABASE_PATH` | `./data/bitacora.db` | `/data/bitacora.db` | Ruta del archivo SQLite |
| `UPLOAD_DIR` | `./data/uploads` | `/data/uploads` | Carpeta de imágenes |
| `EXPORT_DIR` | `./data/exports` | `/data/exports` | Carpeta de exportaciones |
| `FLASK_DEBUG` | `1` | `0` | `1` = modo debug (solo desarrollo) |
| `SECRET_KEY` | clave de desarrollo | clave de desarrollo | Clave de sesión Flask |

Ejemplo para producción local:

```bash
export FLASK_DEBUG=0
export SECRET_KEY="una-clave-segura-y-larga"
python run.py
```

---

## Estructura del proyecto

```
bitacora-inspectores/
├── app/
│   ├── __init__.py          # Factory de la app Flask
│   ├── config.py            # Configuración y rutas de datos
│   ├── database/
│   │   ├── connection.py    # Conexión SQLite
│   │   └── schema.py        # DDL de tablas
│   ├── repositories/        # Acceso a datos (SQL)
│   ├── routes/
│   │   └── main.py          # Rutas HTTP
│   ├── services/
│   │   └── __init__.py      # Lógica de negocio
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   └── templates/           # Vistas HTML (Jinja2)
├── db/
│   ├── Dockerfile           # Imagen del contenedor de datos
│   └── init.sh              # Inicializa volumen /data
├── scripts/
│   ├── docker-up.sh         # Levanta Docker con limpieza previa
│   └── docker-run.sh
├── data/                    # Generado al ejecutar (no se sube a Git)
│   ├── bitacora.db
│   ├── uploads/
│   └── exports/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── run.py                   # Punto de entrada
└── README.md
```

### Dependencias Python

- **Flask 3.0** — framework web.
- **Werkzeug 3.0** — utilidades HTTP y manejo de archivos subidos.

---

## Solución de problemas

### Error `KeyError: 'ContainerConfig'` al usar Docker

Ocurre con `docker-compose` v1 (1.29) y Docker Engine nuevo.

```bash
# Limpiar contenedores viejos
docker rm -f bitacora-app bitacora-db

# Instalar Compose v2 (Ubuntu)
sudo apt install docker-compose-v2

# Usar siempre sin guión
docker compose up --build
```

### Puerto 5000 ocupado

```bash
# Ver qué proceso usa el puerto
sudo lsof -i :5000

# O cambiar el puerto en docker-compose.yml:
# ports: "8080:5000"
# y entrar a http://localhost:8080
```

### `Permission denied` al ejecutar scripts

```bash
chmod +x scripts/docker-up.sh
```

### La app no encuentra Python 3.11

```bash
# Verificar versión
python3 --version

# Si tenés 3.10+, en general funciona igual.
# Si no tenés Python:
sudo apt install python3 python3-venv python3-pip
```

### No se ven las imágenes después de importar un `.db`

El `.db` guarda las rutas de las imágenes, pero los archivos físicos están en `data/uploads/`. Asegurate de copiar también esa carpeta desde la máquina de origen.

### `ModuleNotFoundError: No module named 'flask'`

Activá el entorno virtual antes de ejecutar:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Docker: "Cannot connect to the Docker daemon"

```bash
sudo systemctl start docker
# o agregá tu usuario al grupo docker:
sudo usermod -aG docker $USER
```

---

## Git y buenas prácticas

- Commits pequeños y frecuentes por módulo.
- Ramas por funcionalidad: `feature/database`, `feature/docker`, etc.
- **No subir** a Git: `.venv/`, `data/`, archivos `.db`, `.env`.

---

## Autor

**Jonathan Muntuny** · Prácticas Profesionalizantes II · ISFT N° 177

Repositorio: [github.com/Riverplate9088/bitacora-inspectores](https://github.com/Riverplate9088/bitacora-inspectores)
