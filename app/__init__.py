from flask import Flask

from app.config import Config
from app.database.connection import get_connection
from app.database.schema import init_database
from app.routes import register_blueprints


def create_app() -> Flask:
  app = Flask(__name__)
  app.config.from_object(Config)

  Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
  Config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
  Config.EXPORT_DIR.mkdir(parents=True, exist_ok=True)

  connection = get_connection()
  init_database(connection)
  connection.close()

  register_blueprints(app)
  return app
