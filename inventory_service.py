from datetime import date, datetime, timedelta
from sqlalchemy import func
from database import SessionLocal
from invoice_model import Invoice, InvoiceItem
from product_model import Product


def _range_dates(period_type, selected_date=None):
    if selected_date is None:
        selected_date = date.today()

    if isinstance(selected_date, str):
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()

    if period_type == "daily":
        start = selected_date
        end = selected_date
    elif period_type == "monthly":
        start = selected_date.replace(day=1)
        if selected_date.month == 12:
            next_month = selected_date.replace(year=selected_date.year + 1, month=1, day=1)
        else:
            next_month = selected_date.replace(month=selected_date.month + 1, day=1)
        end = next_month - timedelta(days=1)
    elif period_type == "yearly":
        start = selected_date.replace(month=1, day=1)
        end = selected_date.replace(month=12, day=31)
    else:
        start = selected_date
        end = selected_date

    return start, end


def get_inventory_summary(period_type="daily", selected_date=None):
    session = SessionLocal()
    try:
        start, end = _range_dates(period_type, selected_date)

        total_sales = session.query(func.coalesce(func.sum(Invoice.total_amount), 0)).filter(
            func.date(Invoice.created_at) >= start,
            func.date(Invoice.created_at) <= end
        ).scalar() or 0

        total_invoices = session.query(func.count(Invoice.id)).filter(
            func.date(Invoice.created_at) >= start,
            func.date(Invoice.created_at) <= end
        ).scalar() or 0

        total_items = session.query(func.coalesce(func.sum(InvoiceItem.quantity), 0)).join(
            Invoice, Invoice.id == InvoiceItem.invoice_id
        ).filter(
            func.date(Invoice.created_at) >= start,
            func.date(Invoice.created_at) <= end
        ).scalar() or 0

        low_stock_count = session.query(func.count(Product.id)).filter(Product.quantity <= 5).scalar() or 0

        return {
            "start": start,
            "end": end,
            "total_sales": float(total_sales),
            "total_invoices": int(total_invoices),
            "total_items": float(total_items),
            "low_stock_count": int(low_stock_count),
        }
    finally:
        session.close()


def get_inventory_details(period_type="daily", selected_date=None):
    session = SessionLocal()
    try:
        start, end = _range_dates(period_type, selected_date)

        rows = session.query(
            InvoiceItem.product_name,
            func.sum(InvoiceItem.quantity).label("sold_qty"),
            func.sum(InvoiceItem.line_total).label("sales_total")
        ).join(
            Invoice, Invoice.id == InvoiceItem.invoice_id
        ).filter(
            func.date(Invoice.created_at) >= start,
            func.date(Invoice.created_at) <= end
        ).group_by(
            InvoiceItem.product_name
        ).order_by(
            func.sum(InvoiceItem.line_total).desc()
        ).all()

        result = []
        for row in rows:
            result.append({
                "product_name": row.product_name,
                "sold_qty": float(row.sold_qty or 0),
                "sales_total": float(row.sales_total or 0),
            })

        return result
    finally:
        session.close()
