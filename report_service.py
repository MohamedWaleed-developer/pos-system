from datetime import datetime, date
from sqlalchemy import func
from database import SessionLocal
from invoice_model import Invoice, InvoiceItem
from product_model import Product


def get_dashboard_stats():
    session = SessionLocal()
    try:
        today = date.today()

        today_sales = session.query(func.coalesce(func.sum(Invoice.total_amount), 0)).filter(
            func.date(Invoice.created_at) == today
        ).scalar() or 0

        today_invoices = session.query(func.count(Invoice.id)).filter(
            func.date(Invoice.created_at) == today
        ).scalar() or 0

        total_products = session.query(func.count(Product.id)).scalar() or 0

        low_stock = session.query(func.count(Product.id)).filter(Product.quantity <= 5).scalar() or 0

        return {
            "today_sales": float(today_sales),
            "today_invoices": int(today_invoices),
            "total_products": int(total_products),
            "low_stock": int(low_stock),
        }
    finally:
        session.close()


def get_low_stock_products():
    session = SessionLocal()
    try:
        return session.query(Product).filter(Product.quantity <= 5).order_by(Product.quantity.asc()).all()
    finally:
        session.close()


def get_recent_invoices(limit=10):
    session = SessionLocal()
    try:
        return session.query(Invoice).order_by(Invoice.id.desc()).limit(limit).all()
    finally:
        session.close()


def get_profit_report():
    session = SessionLocal()
    try:
        rows = session.query(
            InvoiceItem.product_name,
            func.sum(InvoiceItem.quantity).label("qty"),
            func.sum(InvoiceItem.line_total).label("sales"),
            Product.cost_price
        ).join(
            Product, Product.id == InvoiceItem.product_id
        ).group_by(
            InvoiceItem.product_id, InvoiceItem.product_name, Product.cost_price
        ).all()

        result = []
        for row in rows:
            qty = float(row.qty or 0)
            sales = float(row.sales or 0)
            cost_price = float(row.cost_price or 0)
            total_cost = qty * cost_price
            profit = sales - total_cost
            result.append({
                "product_name": row.product_name,
                "quantity": qty,
                "sales": sales,
                "cost": total_cost,
                "profit": profit,
            })

        result.sort(key=lambda x: x["profit"], reverse=True)
        return result
    finally:
        session.close()
