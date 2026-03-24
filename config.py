"""config.py — centralised Flask configuration loaded from .env"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # ── Core ────────────────────────────────────────────────
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE  = "Lax"

    # ── MySQL / SQLAlchemy ───────────────────────────────────
    _DB_HOST     = os.getenv("DB_HOST", "localhost")
    _DB_PORT     = os.getenv("DB_PORT", "3306")
    _DB_NAME     = os.getenv("DB_NAME", "lend_logic")
    _DB_USER     = os.getenv("DB_USER", "root")
    _DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{_DB_USER}:{_DB_PASSWORD}"
        f"@{_DB_HOST}:{_DB_PORT}/{_DB_NAME}?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    # ── Mail ─────────────────────────────────────────────────
    MAIL_SERVER         = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT           = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS        = os.getenv("MAIL_USE_TLS", "True") == "True"
    MAIL_USERNAME       = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD       = os.getenv("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "noreply@lendlogic.com")