import json
import uuid
import hashlib
from pathlib import Path

LICENSE_FILE = Path("data/license.json")
SECRET_SALT = "DRAGON_POS_2026"


def get_machine_id():
    return str(uuid.getnode())


def generate_local_license_signature(license_key, machine_id):
    raw = f"{license_key}:{machine_id}:{SECRET_SALT}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ensure_license_file():
    LICENSE_FILE.parent.mkdir(exist_ok=True)
    if not LICENSE_FILE.exists():
        LICENSE_FILE.write_text(json.dumps({
            "license_key": "",
            "machine_id": "",
            "signature": "",
            "is_activated": False
        }, ensure_ascii=False, indent=2), encoding="utf-8")


def load_license():
    ensure_license_file()
    return json.loads(LICENSE_FILE.read_text(encoding="utf-8"))


def save_license(data):
    ensure_license_file()
    LICENSE_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def activate_license(license_key):
    machine_id = get_machine_id()

    if not license_key or len(license_key.strip()) < 6:
        return False, "مفتاح الترخيص غير صالح"

    signature = generate_local_license_signature(license_key.strip(), machine_id)

    data = {
        "license_key": license_key.strip(),
        "machine_id": machine_id,
        "signature": signature,
        "is_activated": True
    }
    save_license(data)
    return True, "تم تفعيل الترخيص محليًا"


def is_license_activated():
    data = load_license()
    if not data.get("is_activated", False):
        return False

    license_key = data.get("license_key", "")
    machine_id = data.get("machine_id", "")
    signature = data.get("signature", "")

    if not license_key or not machine_id or not signature:
        return False

    current_machine_id = get_machine_id()
    if machine_id != current_machine_id:
        return False

    expected_signature = generate_local_license_signature(license_key, machine_id)
    return signature == expected_signature


def get_license_info():
    return load_license()
