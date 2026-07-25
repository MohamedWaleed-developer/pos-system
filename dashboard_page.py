from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGridLayout, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout
)

from report_service import get_dashboard_stats, get_low_stock_products, get_recent_invoices
from inventory_service import get_inventory_summary
from settings import CURRENCY


class StatCard(QFrame):
    def __init__(self, title, value, color):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
            }}
            QLabel#title {{
                color: #64748b;
                font-size: 12px;
                font-weight: bold;
            }}
            QLabel#value {{
                color: {color};
                font-size: 24px;
                font-weight: bold;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)

        title_label = QLabel(title)
        title_label.setObjectName("title")

        value_label = QLabel(value)
        value_label.setObjectName("value")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QWidget { background: #f4f7fb; font-family: Arial; }
            QFrame#tableCard {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
            }
            QLabel#pageTitle {
                font-size: 24px;
                font-weight: bold;
                color: #0f172a;
            }
            QLabel#pageSubtitle {
                font-size: 13px;
                color: #64748b;
            }
            QLabel#sectionTitle {
                font-size: 17px;
                font-weight: bold;
                color: #1e293b;
            }
            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 10px 14px;
                font-weight: bold;
                background: #2563eb;
                color: white;
            }
            QPushButton:hover {
                background: #1d4ed8;
            }
            QTableWidget {
                background: white;
                border: none;
                gridline-color: #e5e7eb;
            }
            QHeaderView::section {
                background: #eff6ff;
                padding: 10px;
                border: none;
                font-weight: bold;
                color: #0f172a;
            }
        """)

        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(20, 20, 20, 20)
        self.root.setSpacing(16)

        header_row = QHBoxLayout()

        title_box = QVBoxLayout()
        title = QLabel("لوحة التحكم")
        title.setObjectName("pageTitle")

        subtitle = QLabel("نظرة سريعة على المبيعات، الجرد، المخزون، وآخر العمليات")
        subtitle.setObjectName("pageSubtitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.refresh_btn = QPushButton("تحديث البيانات")
        self.refresh_btn.clicked.connect(self.load_data)

        header_row.addLayout(title_box)
        header_row.addStretch()
        header_row.addWidget(self.refresh_btn)

        self.cards_layout = QGridLayout()
        self.cards_layout.setSpacing(14)

        self.low_stock_card = self.build_low_stock_card()
        self.recent_invoices_card = self.build_recent_invoices_card()

        self.root.addLayout(header_row)
        self.root.addLayout(self.cards_layout)
        self.root.addWidget(self.low_stock_card, 1)
        self.root.addWidget(self.recent_invoices_card, 1)

    def build_low_stock_card(self):
        card = QFrame()
        card.setObjectName("tableCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("منتجات قاربت على النفاد")
        title.setObjectName("sectionTitle")

        self.low_stock_table = QTableWidget(0, 3)
        self.low_stock_table.setHorizontalHeaderLabels(["الباركود", "المنتج", "الكمية"])
        self.low_stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        layout.addWidget(title)
        layout.addWidget(self.low_stock_table)

        return card

    def build_recent_invoices_card(self):
        card = QFrame()
        card.setObjectName("tableCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("آخر الفواتير")
        title.setObjectName("sectionTitle")

        self.recent_invoices_table = QTableWidget(0, 4)
        self.recent_invoices_table.setHorizontalHeaderLabels([
            "رقم الفاتورة", "العميل", "الإجمالي", "التاريخ"
        ])
        self.recent_invoices_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        layout.addWidget(title)
        layout.addWidget(self.recent_invoices_table)

        return card

    def clear_cards(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def load_data(self):
        self.load_stats()
        self.load_low_stock()
        self.load_recent_invoices()

    def load_stats(self):
        stats = get_dashboard_stats()
        daily_inventory = get_inventory_summary("daily")

        self.clear_cards()

        cards = [
            ("مبيعات اليوم", f'{stats["today_sales"]:.2f} {CURRENCY}', "#16a34a"),
            ("فواتير اليوم", str(stats["today_invoices"]), "#2563eb"),
            ("عدد المنتجات", str(stats["total_products"]), "#7c3aed"),
            ("منتجات منخفضة", str(stats["low_stock"]), "#dc2626"),
            ("أصناف مباعة اليوم", f'{daily_inventory["total_items"]:.2f}', "#0ea5e9"),
            ("جرد اليوم", f'{daily_inventory["total_sales"]:.2f} {CURRENCY}', "#f59e0b"),
        ]

        for i, (title, value, color) in enumerate(cards):
            self.cards_layout.addWidget(StatCard(title, value, color), i // 3, i % 3)

    def load_low_stock(self):
        products = get_low_stock_products()
        self.low_stock_table.setRowCount(0)

        for row, product in enumerate(products):
            self.low_stock_table.insertRow(row)
            self.low_stock_table.setItem(row, 0, QTableWidgetItem(product.barcode))
            self.low_stock_table.setItem(row, 1, QTableWidgetItem(product.name))
            self.low_stock_table.setItem(row, 2, QTableWidgetItem(f"{product.quantity:.2f}"))

    def load_recent_invoices(self):
        invoices = get_recent_invoices()
        self.recent_invoices_table.setRowCount(0)

        for row, inv in enumerate(invoices):
            self.recent_invoices_table.insertRow(row)
            self.recent_invoices_table.setItem(row, 0, QTableWidgetItem(inv.invoice_number))
            self.recent_invoices_table.setItem(row, 1, QTableWidgetItem(inv.customer_name))
            self.recent_invoices_table.setItem(row, 2, QTableWidgetItem(f"{inv.total_amount:.2f} {CURRENCY}"))
            self.recent_invoices_table.setItem(row, 3, QTableWidgetItem(str(inv.created_at)))
