from datetime import datetime
from database import SessionLocal
from product_model import Product


def generate_barcode():
    return datetime.now().strftime("PRD%y%m%d%H%M%S")


def generate_unique_barcode():
    session = SessionLocal()
    try:
        while True:
            code = generate_barcode()
            exists = session.query(Product).filter(Product.barcode == code).first()
            if not exists:
                return code
    finally:
        session.close()
