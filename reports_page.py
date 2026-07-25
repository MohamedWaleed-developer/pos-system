from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QHBoxLayout, QFrame
)
from report_service import get_profit_report
from invoice_service import get_invoice_stats
from settings import CURRENCY


class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setLayoutDirection(Qt.RightToLeft)
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background: #f4f7fb;
                font-family: Arial;
            }
            QFrame#card {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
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
            QLabel#profitLabel {
                font-size: 18px;
                font-weight: bold;
                color: #16a34a;
            }
            QLabel#summaryLabel {
                font-size: 16px;
                font-weight: bold;
                color: #2563eb;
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

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        top = QHBoxLayout()

        title_box = QVBoxLayout()
        title = QLabel("التقارير")
        title.setObjectName("title")
        subtitle = QLabel("تقارير الأرباح والخصومات والفواتير")
        subtitle.setObjectName("subtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        refresh_btn = QPushButton("تحديث")
        refresh_btn.clicked.connect(self.load_data)

        top.addLayout(title_box)
        top.addStretch()
        top.addWidget(refresh_btn)

        summary_card = QFrame()
        summary_card.setObjectName("card")
        summary_layout = QHBoxLayout(summary_card)
        summary_layout.setContentsMargins(18, 18, 18, 18)

        self.invoices_count_label = QLabel("عدد الفواتير: 0")
        self.invoices_count_label.setObjectName("summaryLabel")

        self.sales_total_label = QLabel(f"إجمالي المبيعات: 0.00 {CURRENCY}")
        self.sales_total_label.setObjectName("summaryLabel")

        self.discount_total_label = QLabel(f"إجمالي الخصومات: 0.00 {CURRENCY}")
        self.discount_total_label.setObjectName("summaryLabel")

        self.remaining_total_label = QLabel(f"إجمالي المتبقي: 0.00 {CURRENCY}")
        self.remaining_total_label.setObjectName("summaryLabel")

        summary_layout.addWidget(self.invoices_count_label)
        summary_layout.addWidget(self.sales_total_label)
        summary_layout.addWidget(self.discount_total_label)
        summary_layout.addWidget(self.remaining_total_label)

        table_card = QFrame()
        table_card.setObjectName("card")
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(18, 18, 18, 18)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "المنتج", "الكمية المباعة", "المبيعات", "التكلفة", "الربح"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        self.total_profit_label = QLabel("إجمالي الربح: 0.00")
        self.total_profit_label.setObjectName("profitLabel")

        table_layout.addWidget(self.table)
        table_layout.addWidget(self.total_profit_label)

        root.addLayout(top)
        root.addWidget(summary_card)
        root.addWidget(table_card)

    def load_data(self):
        data = get_profit_report()
        stats = get_invoice_stats()

        self.table.setRowCount(0)
        total_profit = 0

        for row, item in enumerate(data):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(item["product_name"]))
            self.table.setItem(row, 1, QTableWidgetItem(f'{item["quantity"]:.2f}'))
            self.table.setItem(row, 2, QTableWidgetItem(f'{item["sales"]:.2f} {CURRENCY}'))
            self.table.setItem(row, 3, QTableWidgetItem(f'{item["cost"]:.2f} {CURRENCY}'))
            self.table.setItem(row, 4, QTableWidgetItem(f'{item["profit"]:.2f} {CURRENCY}'))
            total_profit += item["profit"]

        self.total_profit_label.setText(f"إجمالي الربح: {total_profit:.2f} {CURRENCY}")
        self.invoices_count_label.setText(f"عدد الفواتير: {stats['count']}")
        self.sales_total_label.setText(f"إجمالي المبيعات: {stats['total_sales']:.2f} {CURRENCY}")
        self.discount_total_label.setText(f"إجمالي الخصومات: {stats['total_discount']:.2f} {CURRENCY}")
        self.remaining_total_label.setText(f"إجمالي المتبقي: {stats['total_remaining']:.2f} {CURRENCY}")
