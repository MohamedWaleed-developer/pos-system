from sqlalchemy import or_
from database import SessionLocal
from product_model import Product


def get_all_products():
    session = SessionLocal()
    try:
        return session.query(Product).order_by(Product.id.desc()).all()
    finally:
        session.close()


def get_product_by_barcode(barcode: str):
    session = SessionLocal()
    try:
        return session.query(Product).filter(Product.barcode == barcode).first()
    finally:
        session.close()


def search_products(keyword: str):
    session = SessionLocal()
    try:
        kw = f"%{keyword.strip()}%"
        return session.query(Product).filter(
            or_(Product.name.like(kw), Product.barcode.like(kw))
        ).order_by(Product.id.desc()).all()
    finally:
        session.close()


def add_product(barcode, name, sale_price, cost_price, quantity, unit):
    session = SessionLocal()
    try:
        exists = session.query(Product).filter(
            or_(Product.barcode == barcode, Product.name == name)
        ).first()
        if exists:
            return False, "المنتج موجود بالفعل"

        product = Product(
            barcode=barcode,
            name=name,
            sale_price=sale_price,
            cost_price=cost_price,
            quantity=quantity,
            unit=unit
        )
        session.add(product)
        session.commit()
        return True, "تمت إضافة المنتج"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def update_product(product_id, barcode, name, sale_price, cost_price, quantity, unit):
    session = SessionLocal()
    try:
        product = session.query(Product).filter(Product.id == product_id).first()
        if not product:
            return False, "المنتج غير موجود"

        duplicate = session.query(Product).filter(
            Product.id != product_id,
            or_(Product.barcode == barcode, Product.name == name)
        ).first()
        if duplicate:
            return False, "يوجد منتج آخر بنفس الاسم أو الباركود"

        product.barcode = barcode
        product.name = name
        product.sale_price = sale_price
        product.cost_price = cost_price
        product.quantity = quantity
        product.unit = unit

        session.commit()
        return True, "تم التعديل"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def delete_product(product_id):
    session = SessionLocal()
    try:
        product = session.query(Product).filter(Product.id == product_id).first()
        if not product:
            return False, "المنتج غير موجود"

        session.delete(product)
        session.commit()
        return True, "تم الحذف"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def decrease_product_quantity(product_id, qty):
    session = SessionLocal()
    try:
        product = session.query(Product).filter(Product.id == product_id).first()
        if not product:
            return False, "المنتج غير موجود"

        if product.quantity < qty:
            return False, f"الكمية غير كافية. المتاح: {product.quantity}"

        product.quantity -= qty
        session.commit()
        return True, "تم تحديث الكمية"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()
