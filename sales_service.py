from datetime import datetime
from database import SessionLocal
from invoice_model import Invoice, InvoiceItem


def generate_invoice_number():
    return datetime.now().strftime("INV%Y%m%d%H%M%S")


def save_invoice(customer_name, paid_amount, cart_items, discount_amount=0, payment_method="كاش", payment_submethod=""):
    session = SessionLocal()
    try:
        if not cart_items:
            return False, "الفاتورة فارغة"

        subtotal_amount = sum(item["line_total"] for item in cart_items)

        if discount_amount < 0:
            return False, "قيمة الخصم غير صحيحة"

        if discount_amount > subtotal_amount:
            return False, "الخصم لا يمكن أن يكون أكبر من إجمالي الفاتورة"

        total_amount = subtotal_amount - discount_amount
        remaining_amount = total_amount - paid_amount
        invoice_number = generate_invoice_number()

        for item in cart_items:
            product = item["product_ref"]
            if product.quantity < item["quantity"]:
                session.rollback()
                return False, f"الكمية غير كافية للمنتج: {product.name}"

        invoice = Invoice(
            invoice_number=invoice_number,
            customer_name=customer_name or "عميل نقدي",
            subtotal_amount=subtotal_amount,
            discount_amount=discount_amount,
            total_amount=total_amount,
            paid_amount=paid_amount,
            remaining_amount=remaining_amount,
            payment_method=payment_method,
            payment_submethod=payment_submethod,
        )
        session.add(invoice)
        session.flush()

        for item in cart_items:
            product = session.merge(item["product_ref"])
            product.quantity -= item["quantity"]

            invoice_item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=item["product_id"],
                product_name=item["product_name"],
                barcode=item["barcode"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                line_total=item["line_total"],
            )
            session.add(invoice_item)

        session.commit()
        return True, {
            "invoice_number": invoice_number,
            "subtotal_amount": subtotal_amount,
            "discount_amount": discount_amount,
            "total_amount": total_amount,
            "paid_amount": paid_amount,
            "remaining_amount": remaining_amount,
            "payment_method": payment_method,
            "payment_submethod": payment_submethod,
        }
    except Exception as e:
        session.rollback()
        return False, str(e)
    finally:
        session.close()
