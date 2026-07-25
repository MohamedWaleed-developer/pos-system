from database import SessionLocal
from invoice_model import Invoice, InvoiceItem
from product_model import Product


def get_all_invoices():
    session = SessionLocal()
    try:
        return session.query(Invoice).order_by(Invoice.id.desc()).all()
    finally:
        session.close()


def get_invoice_by_number(invoice_number):
    session = SessionLocal()
    try:
        return session.query(Invoice).filter(Invoice.invoice_number == invoice_number).first()
    finally:
        session.close()


def get_invoice_with_items(invoice_number):
    session = SessionLocal()
    try:
        return session.query(Invoice).filter(Invoice.invoice_number == invoice_number).first()
    finally:
        session.close()


def delete_invoice(invoice_number):
    session = SessionLocal()
    try:
        invoice = session.query(Invoice).filter(Invoice.invoice_number == invoice_number).first()
        if not invoice:
            return False, "الفاتورة غير موجودة"

        for item in invoice.items:
            product = session.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.quantity += item.quantity

        session.delete(invoice)
        session.commit()
        return True, "تم حذف الفاتورة وإرجاع الكميات للمخزون"
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()


def get_invoice_stats():
    session = SessionLocal()
    try:
        total = session.query(Invoice).count()
        total_sales = sum(inv.total_amount for inv in session.query(Invoice).all())
        total_discount = sum(inv.discount_amount for inv in session.query(Invoice).all())
        total_remaining = sum(inv.remaining_amount for inv in session.query(Invoice).all())

        return {
            "count": total,
            "total_sales": float(total_sales),
            "total_discount": float(total_discount),
            "total_remaining": float(total_remaining),
        }
    finally:
        session.close()
