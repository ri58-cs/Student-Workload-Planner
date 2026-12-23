import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

DB_PATH = os.getenv("DB_PATH", str(DATA_DIR / "workload_planner.db"))
SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "student-workload-planner-development-secret-change-before-deployment"
)
TOKEN_EXPIRY_HOURS = 24
