from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from settings import DB_PATH

DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    future=True
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


def _column_exists(connection, table_name, column_name):
    result = connection.execute(text(f"PRAGMA table_info({table_name})"))
    columns = [row[1] for row in result.fetchall()]
    return column_name in columns


def migrate_db():
    with engine.begin() as connection:
        if not _column_exists(connection, "invoices", "subtotal_amount"):
            connection.execute(text("ALTER TABLE invoices ADD COLUMN subtotal_amount FLOAT NOT NULL DEFAULT 0"))

        if not _column_exists(connection, "invoices", "discount_amount"):
            connection.execute(text("ALTER TABLE invoices ADD COLUMN discount_amount FLOAT NOT NULL DEFAULT 0"))

        if not _column_exists(connection, "invoices", "payment_method"):
            connection.execute(text("ALTER TABLE invoices ADD COLUMN payment_method VARCHAR(100) NOT NULL DEFAULT 'كاش'"))

        if not _column_exists(connection, "invoices", "payment_submethod"):
            connection.execute(text("ALTER TABLE invoices ADD COLUMN payment_submethod VARCHAR(100) NOT NULL DEFAULT ''"))


def init_db():
    from user_model import User
    from product_model import Product
    from invoice_model import Invoice, InvoiceItem
    from security import hash_password

    Base.metadata.create_all(bind=engine)
    migrate_db()

    session = SessionLocal()
    try:
        admin = session.query(User).filter(User.username == "admin").first()
        if not admin:
            session.add(
                User(
                    username="admin",
                    full_name="مدير النظام",
                    password_hash=hash_password("admin123"),
                    role="admin",
                    is_active=True,
                )
            )
            session.commit()
    finally:
        session.close()
