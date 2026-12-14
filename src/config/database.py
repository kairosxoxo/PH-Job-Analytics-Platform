from pathlib import Path
import os
import psycopg

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured. Check your .env file.")

    connection = psycopg.connect(
        DATABASE_URL,
        sslmode="require"
    )

    return connection