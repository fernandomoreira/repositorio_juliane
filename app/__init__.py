"""App factory do IndicaDI."""
import os

from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "designer.login"


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave-dev-nao-usar-em-producao")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///indicadi.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    login_manager.init_app(app)

    from app import models

    @login_manager.user_loader
    def carregar_usuario(usuario_id):
        return db.session.get(models.Usuario, int(usuario_id))

    from app.routes.api import bp as api_bp
    from app.routes.designer import bp as designer_bp
    from app.routes.publico import bp as publico_bp

    app.register_blueprint(publico_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(designer_bp)

    from app.seed import registrar_comando_seed

    registrar_comando_seed(app)

    return app
