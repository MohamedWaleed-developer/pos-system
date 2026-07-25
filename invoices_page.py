from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QHBoxLayout, QMessageBox, QLineEdit
)
from invoice_service import get_all_invoices, get_invoice_with_items, delete_invoice
from printing_service import save_text_file, format_invoice_text
from settings import CURRENCY


class InvoicesPage(QWidget):
    def __init__(self, user_role="cashier"):
        super().__init__()
        self.user_role = user_role
        self.setLayoutDirection(Qt.RightToLeft)
        self.setup_ui()
        self.load_invoices()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget { background: #f4f7fb; font-family: Arial; }
            QLabel#title { font-size:22px; font-weight:bold; color:#0f172a; }
            QLabel#subtitle { font-size:13px; color:#64748b; }
            QLineEdit {
                padding: 10px;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                background: white;
            }
            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 10px 14px;
                font-weight: bold;
                background: #2563eb;
                color: white;
            }
            QPushButton:hover { background: #1d4ed8; }
            QPushButton#dangerBtn { background: #dc2626; }
            QPushButton#dangerBtn:hover { background: #b91c1c; }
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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("الفواتير")
        title.setObjectName("title")
        subtitle = QLabel("عرض الفواتير والخصومات وطرق الدفع")
        subtitle.setObjectName("subtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        top = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("ابحث برقم الفاتورة أو اسم العميل")
        self.search_input.textChanged.connect(self.load_invoices)

        print_btn = QPushButton("إعادة طباعة")
        print_btn.clicked.connect(self.print_selected_invoice)

        refresh_btn = QPushButton("تحديث")
        refresh_btn.clicked.connect(self.load_invoices)

        self.delete_btn = QPushButton("حذف الفاتورة")
        self.delete_btn.setObjectName("dangerBtn")
        self.delete_btn.clicked.connect(self.delete_selected_invoice)
        self.delete_btn.setVisible(self.user_role == "admin")

        top.addWidget(self.search_input)
        top.addWidget(print_btn)
        top.addWidget(refresh_btn)
        top.addWidget(self.delete_btn)

        layout.addLayout(top)

        self.table = QTableWidget(0, 9)
        self.table.setHorizontalHeaderLabels([
            "رقم الفاتورة", "العميل", "قبل الخصم", "الخصم", "الإجمالي", "المدفوع",
            "المتبقي", "طريقة الدفع", "التاريخ"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

    def load_invoices(self):
        keyword = self.search_input.text().strip().lower()
        invoices = get_all_invoices()

        if keyword:
            invoices = [
                inv for inv in invoices
                if keyword in inv.invoice_number.lower() or keyword in inv.customer_name.lower()
            ]

        self.table.setRowCount(0)
        for row, inv in enumerate(invoices):
            payment_text = inv.payment_method
            if getattr(inv, "payment_submethod", ""):
                payment_text += f" - {inv.payment_submethod}"

            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(inv.invoice_number))
            self.table.setItem(row, 1, QTableWidgetItem(inv.customer_name))
            self.table.setItem(row, 2, QTableWidgetItem(f"{inv.subtotal_amount:.2f} {CURRENCY}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{inv.discount_amount:.2f} {CURRENCY}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{inv.total_amount:.2f} {CURRENCY}"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{inv.paid_amount:.2f} {CURRENCY}"))
            self.table.setItem(row, 6, QTableWidgetItem(f"{inv.remaining_amount:.2f} {CURRENCY}"))
            self.table.setItem(row, 7, QTableWidgetItem(payment_text))
            self.table.setItem(row, 8, QTableWidgetItem(str(inv.created_at)))

    def get_selected_invoice_number(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return self.table.item(row, 0).text()

    def print_selected_invoice(self):
        invoice_number = self.get_selected_invoice_number()
        if not invoice_number:
            QMessageBox.warning(self, "تنبيه", "اختر فاتورة أولًا")
            return

        invoice = get_invoice_with_items(invoice_number)
        if not invoice:
            QMessageBox.critical(self, "خطأ", "تعذر تحميل الفاتورة")
            return

        cart_items = []
        for item in invoice.items:
            cart_items.append({
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "line_total": item.line_total,
            })

        content = format_invoice_text(
            invoice.invoice_number,
            invoice.customer_name,
            invoice.total_amount,
            invoice.paid_amount,
            invoice.remaining_amount,
            cart_items,
            CURRENCY,
            discount_amount=invoice.discount_amount,
            payment_method=invoice.payment_method,
            payment_submethod=invoice.payment_submethod
        )
        path = save_text_file("invoice_reprint", content)
        QMessageBox.information(self, "تم", f"تم حفظ ملف الطباعة في:\n{path}")

    def delete_selected_invoice(self):
        if self.user_role != "admin":
            QMessageBox.warning(self, "تنبيه", "ليس لديك صلاحية حذف الفواتير")
            return

        invoice_number = self.get_selected_invoice_number()
        if not invoice_number:
            QMessageBox.warning(self, "تنبيه", "اختر فاتورة أولًا")
            return

        reply = QMessageBox.question(
            self,
            "تأكيد",
            "هل تريد حذف الفاتورة وإرجاع الكميات للمخزون؟"
        )
        if reply != QMessageBox.Yes:
            return

        ok, msg = delete_invoice(invoice_number)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.load_invoices()
        else:
            QMessageBox.critical(self, "خطأ", msg)
