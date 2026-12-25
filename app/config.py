import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base Flask configuration, loaded from environment variables (.env)."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")

    # PostgreSQL connection string in the form:
    # postgresql://<user>:<password>@<host>:<port>/<dbname>
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "SQLALCHEMY_DATABASE_URI",
        "postgresql://postgres:postgres@localhost:5432/revoshop_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # "1"/"true"/"yes" -> True, anything else (including unset) -> False.
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")


class TestConfig(Config):
    """
    Config used only by the pytest suite (see tests/conftest.py).
    Runs against an in-memory SQLite DB instead of the real local Postgres,
    so tests are fast, isolated, and don't touch dev data.
    """

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
