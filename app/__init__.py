from flask import Flask

from app.config import Config
from app.extensions import db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate / Alembic can see every table when
    # autogenerating migrations.
    from app import models  # noqa: F401

    from app.routes.products_demo import products_demo_bp
    from app.routes.users import users_bp

    app.register_blueprint(products_demo_bp)
    app.register_blueprint(users_bp)

    @app.get("/")
    def index():
        return {"status": "ok", "service": "revoshop-flask"}

    return app
