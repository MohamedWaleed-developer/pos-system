from pathlib import Path
from datetime import datetime
import barcode
from barcode.writer import ImageWriter

BARCODE_DIR = Path("data/barcodes")
BARCODE_DIR.mkdir(parents=True, exist_ok=True)


def generate_barcode_png(barcode_value, file_prefix="barcode"):
    filename = BARCODE_DIR / f"{file_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    barcode_class = barcode.get("code128", barcode_value, writer=ImageWriter())
    saved_path = barcode_class.save(str(filename))
    return saved_path
