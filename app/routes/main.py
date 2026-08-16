from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for

from app.config import Config
from app.services import ExportService, InformeService, InspectorService, ObraService

main_bp = Blueprint("main", __name__)
obra_service = ObraService()
inspector_service = InspectorService()
informe_service = InformeService()
export_service = ExportService()


@main_bp.route("/")
def index():
  stats = export_service.estadisticas()
  informes = informe_service.listar()[:5]
  return render_template("index.html", stats=stats, informes=informes)


@main_bp.route("/obras", methods=["GET", "POST"])
def obras():
  if request.method == "POST":
    try:
      obra_service.crear(
        request.form.get("nombre", ""),
        request.form.get("ubicacion", ""),
        request.form.get("fecha_inicio") or None,
      )
      flash("Obra registrada correctamente.", "success")
    except Exception as error:
      flash(str(error), "error")
    return redirect(url_for("main.obras"))

  return render_template("obras/list.html", obras=obra_service.listar())


@main_bp.route("/obras/<int:obra_id>")
def obra_detalle(obra_id: int):
  obra = obra_service.obtener(obra_id)
  if not obra:
    flash("Obra no encontrada.", "error")
    return redirect(url_for("main.obras"))
  informes = informe_service.listar_por_obra(obra_id)
  return render_template("obras/detail.html", obra=obra, informes=informes)


@main_bp.route("/inspectores", methods=["GET", "POST"])
def inspectores():
  if request.method == "POST":
    try:
      inspector_service.crear(
        request.form.get("nombre", ""),
        request.form.get("legajo", ""),
        request.form.get("especialidad", ""),
      )
      flash("Inspector registrado correctamente.", "success")
    except Exception as error:
      flash(str(error), "error")
    return redirect(url_for("main.inspectores"))

  return render_template("inspectores/list.html", inspectores=inspector_service.listar())


@main_bp.route("/informes", methods=["GET"])
def informes():
  keyword = request.args.get("q", "")
  informes_list = informe_service.buscar(keyword) if keyword else informe_service.listar()
  return render_template("informes/list.html", informes=informes_list, keyword=keyword)


@main_bp.route("/informes/nuevo", methods=["GET", "POST"])
def informe_nuevo():
  if request.method == "POST":
    try:
      archivos = request.files.getlist("imagenes")
      descripciones = request.form.getlist("descripciones_imagen")
      informe_id = informe_service.crear(
        int(request.form["obra_id"]),
        int(request.form["inspector_id"]),
        request.form.get("observacion", ""),
        archivos,
        descripciones,
      )
      flash(f"Informe #{informe_id} registrado correctamente.", "success")
      return redirect(url_for("main.informe_detalle", informe_id=informe_id))
    except Exception as error:
      flash(str(error), "error")

  return render_template(
    "informes/form.html",
    obras=obra_service.listar(),
    inspectores=inspector_service.listar(),
  )


@main_bp.route("/informes/<int:informe_id>")
def informe_detalle(informe_id: int):
  data = informe_service.obtener(informe_id)
  if not data:
    flash("Informe no encontrado.", "error")
    return redirect(url_for("main.informes"))
  return render_template("informes/detail.html", **data)


@main_bp.route("/exportar")
def exportar():
  archivo = export_service.exportar_db()
  return send_file(archivo, as_attachment=True, download_name=archivo.name)


@main_bp.route("/importar", methods=["POST"])
def importar():
  archivo = request.files.get("archivo_db")
  if not archivo or not archivo.filename:
    flash("Debe seleccionar un archivo .db", "error")
    return redirect(url_for("main.index"))

  try:
    export_service.importar_db(archivo)
    flash("Base de datos importada correctamente.", "success")
  except Exception as error:
    flash(str(error), "error")

  return redirect(url_for("main.index"))


@main_bp.route("/uploads/<path:filename>")
def uploads(filename: str):
  archivo = (Config.UPLOAD_DIR / filename).resolve()
  if not str(archivo).startswith(str(Config.UPLOAD_DIR.resolve())):
    flash("Archivo no encontrado.", "error")
    return redirect(url_for("main.index"))
  if not archivo.is_file():
    flash("Archivo no encontrado.", "error")
    return redirect(url_for("main.index"))
  return send_file(archivo)
