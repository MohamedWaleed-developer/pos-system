from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QDateEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QGridLayout
)
from inventory_service import get_inventory_summary, get_inventory_details
from settings import CURRENCY


class SummaryCard(QFrame):
    def __init__(self, title, value, color="#2563eb"):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
            }}
            QLabel#cardTitle {{
                color: #64748b;
                font-size: 12px;
                font-weight: bold;
            }}
            QLabel#cardValue {{
                color: {color};
                font-size: 22px;
                font-weight: bold;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)

        title_lbl = QLabel(title)
        title_lbl.setObjectName("cardTitle")

        value_lbl = QLabel(value)
        value_lbl.setObjectName("cardValue")

        layout.addWidget(title_lbl)
        layout.addWidget(value_lbl)


class InventoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QWidget {
                background: #f4f7fb;
                font-family: Arial;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: bold;
                color: #0f172a;
            }
            QLabel#subtitle {
                font-size: 13px;
                color: #64748b;
            }
            QFrame#card {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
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
            QComboBox, QDateEdit {
                padding: 10px;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                background: white;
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

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        title = QLabel("الجرد والتقارير الزمنية")
        title.setObjectName("title")
        subtitle = QLabel("عرض الجرد اليومي والشهري والسنوي")
        subtitle.setObjectName("subtitle")

        root.addWidget(title)
        root.addWidget(subtitle)

        top = QFrame()
        top.setObjectName("card")
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(18, 18, 18, 18)

        self.period_combo = QComboBox()
        self.period_combo.addItem("يومي", "daily")
        self.period_combo.addItem("شهري", "monthly")
        self.period_combo.addItem("سنوي", "yearly")

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())

        refresh_btn = QPushButton("عرض")
        refresh_btn.clicked.connect(self.load_data)

        top_layout.addWidget(QLabel("نوع الجرد:"))
        top_layout.addWidget(self.period_combo)
        top_layout.addWidget(QLabel("التاريخ المرجعي:"))
        top_layout.addWidget(self.date_edit)
        top_layout.addStretch()
        top_layout.addWidget(refresh_btn)

        self.cards_layout = QGridLayout()
        self.cards_layout.setSpacing(14)

        table_card = QFrame()
        table_card.setObjectName("card")
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(18, 18, 18, 18)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["المنتج", "الكمية المباعة", "إجمالي المبيعات"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        table_layout.addWidget(self.table)

        root.addWidget(top)
        root.addLayout(self.cards_layout)
        root.addWidget(table_card)

    def clear_cards(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def load_data(self):
        period_type = self.period_combo.currentData()
        selected_date = self.date_edit.date().toString("yyyy-MM-dd")

        summary = get_inventory_summary(period_type, selected_date)
        details = get_inventory_details(period_type, selected_date)

        self.clear_cards()

        cards = [
            ("إجمالي المبيعات", f'{summary["total_sales"]:.2f} {CURRENCY}', "#16a34a"),
            ("عدد الفواتير", str(summary["total_invoices"]), "#2563eb"),
            ("إجمالي الأصناف المباعة", f'{summary["total_items"]:.2f}', "#7c3aed"),
            ("منتجات منخفضة", str(summary["low_stock_count"]), "#dc2626"),
        ]

        for i, (title, value, color) in enumerate(cards):
            self.cards_layout.addWidget(SummaryCard(title, value, color), i // 2, i % 2)

        self.table.setRowCount(0)
        for row, item in enumerate(details):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(item["product_name"]))
            self.table.setItem(row, 1, QTableWidgetItem(f'{item["sold_qty"]:.2f}'))
            self.table.setItem(row, 2, QTableWidgetItem(f'{item["sales_total"]:.2f} {CURRENCY}'))
