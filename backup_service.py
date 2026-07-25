import shutil
from datetime import datetime
from pathlib import Path
from settings import DB_PATH

BACKUP_DIR = Path("data/backups")
BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def create_backup():
    if not DB_PATH.exists():
        return False, "ملف قاعدة البيانات غير موجود"

    backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    backup_path = BACKUP_DIR / backup_name
    shutil.copy2(DB_PATH, backup_path)
    return True, str(backup_path)


def list_backups():
    return sorted(BACKUP_DIR.glob("*.db"), reverse=True)


def restore_backup(backup_file):
    backup_path = Path(backup_file)
    if not backup_path.exists():
        return False, "ملف النسخة الاحتياطية غير موجود"

    shutil.copy2(backup_path, DB_PATH)
    return True, "تمت الاستعادة بنجاح"
