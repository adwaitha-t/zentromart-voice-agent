"""Settings read from environment variables (.env file in the project root)."""
import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes"}


def build_database_url() -> str:
    """Build the SQLAlchemy URL for SQL Server from the DB_* variables.

    Set DATABASE_URL yourself to override everything (advanced).
    """
    explicit = os.getenv("DATABASE_URL", "").strip()
    if explicit:
        return explicit

    server = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")
    name = os.getenv("DB_NAME", "ZentroMart")
    driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    user = os.getenv("DB_USER", "").strip()
    password = os.getenv("DB_PASSWORD", "")
    trust_cert = "yes" if _bool("DB_TRUST_SERVER_CERT", True) else "no"

    if user:
        auth = f"UID={user};PWD={password};"
    else:  # Windows Authentication
        auth = "Trusted_Connection=yes;"

    odbc = (
        f"DRIVER={{{driver}}};SERVER={server};DATABASE={name};"
        f"{auth}TrustServerCertificate={trust_cert};"
    )
    return "mssql+pyodbc:///?odbc_connect=" + quote_plus(odbc)


DATABASE_URL = build_database_url()
GNANI_API_KEY = os.getenv("GNANI_API_KEY", "").strip()
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000,"
        "http://localhost:5500,http://127.0.0.1:5500",
    ).split(",")
    if o.strip()
]
