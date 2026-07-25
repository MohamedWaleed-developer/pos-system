from pathlib import Path
from datetime import datetime
import os

PRINTS_DIR = Path("data/prints")
PRINTS_DIR.mkdir(parents=True, exist_ok=True)


def save_text_file(prefix, content):
    filename = PRINTS_DIR / f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filename.write_text(content, encoding="utf-8")
    return str(filename)


def print_text_file(file_path):
    try:
        os.startfile(file_path, "print")
        return True, "تم إرسال الملف للطباعة"
    except Exception as e:
        return False, str(e)


def format_invoice_text(
    invoice_number,
    customer_name,
    total_amount,
    paid_amount,
    remaining_amount,
    cart_items,
    currency,
    discount_amount=0,
    payment_method="كاش",
    payment_submethod=""
):
    lines = []
    lines.append("=" * 42)
    lines.append("            DRAGON POS")
    lines.append("=" * 42)
    lines.append(f"رقم الفاتورة: {invoice_number}")
    lines.append(f"العميل: {customer_name}")
    lines.append(f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"طريقة الدفع: {payment_method} {payment_submethod}".strip())
    lines.append("-" * 42)

    subtotal = 0
    for item in cart_items:
        subtotal += item["line_total"]
        lines.append(f'{item["product_name"]}')
        lines.append(f'  {item["quantity"]} x {item["unit_price"]:.2f} = {item["line_total"]:.2f} {currency}')

    lines.append("-" * 42)
    lines.append(f"الإجمالي قبل الخصم: {subtotal:.2f} {currency}")
    lines.append(f"الخصم: {discount_amount:.2f} {currency}")
    lines.append(f"الإجمالي النهائي: {total_amount:.2f} {currency}")
    lines.append(f"المدفوع: {paid_amount:.2f} {currency}")
    lines.append(f"المتبقي: {remaining_amount:.2f} {currency}")
    lines.append("=" * 42)
    lines.append("شكراً لزيارتكم")
    return "\n".join(lines)


def format_barcode_text(product_name, barcode):
    return f"""
==============================
اسم المنتج: {product_name}
الباركود: {barcode}
||||| {barcode} |||||
==============================
""".strip()
