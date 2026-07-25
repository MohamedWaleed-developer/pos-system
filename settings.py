from pathlib import Path

APP_NAME = "Dragon POS"
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "app.db"
CURRENCY = "ج.م"
