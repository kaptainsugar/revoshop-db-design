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

    from app.routes.auth import auth_bp
    from app.routes.categories import categories_bp
    from app.routes.orders import orders_bp
    from app.routes.products import products_bp
    from app.routes.users import users_bp

    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(orders_bp)

    @app.get("/")
    def index():
        return {"status": "ok", "service": "revoshop-flask"}

    @app.errorhandler(404)
    def not_found(_error):
        return {"error": "resource not found"}, 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return {"error": "internal server error"}, 500

    return app
