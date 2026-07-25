from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QFrame, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QDoubleSpinBox, QAbstractItemView, QComboBox, QInputDialog
)

from product_service import get_product_by_barcode
from sales_service import save_invoice
from printing_service import save_text_file, format_invoice_text
from settings import CURRENCY


PAYMENT_METHODS = {
    "كاش": [],
    "فيزا": [
        "فيزا البنك الأهلي",
        "فيزا بنك مصر",
        "فيزا QNB",
        "ميزة",
        "ماستر كارد"
    ],
    "تحويل إلكتروني": [
        "فودافون كاش",
        "أورنج كاش",
        "اتصالات كاش",
        "إنستا باي",
        "محفظة إلكترونية"
    ],
    "تحويل بنكي": [
        "تحويل بنكي"
    ]
}


class SalesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.cart = []
        self.setup_ui()

    def setup_ui(self):
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QWidget { background: #f4f7fb; font-family: Arial; }
            QFrame#card { background: white; border: 1px solid #dbe3ef; border-radius: 18px; }
            QLabel#pageTitle { font-size: 24px; font-weight: bold; color: #0f172a; }
            QLabel#pageSubtitle { font-size: 13px; color: #64748b; }
            QLabel#summaryLabel { font-size: 16px; font-weight: bold; color: #111827; }
            QLineEdit, QDoubleSpinBox, QComboBox {
                padding: 10px; border: 1px solid #cbd5e1; border-radius: 10px; background: white; min-height: 18px;
            }
            QPushButton {
                border: none; border-radius: 10px; padding: 10px 14px; font-weight: bold; color: white;
            }
            QPushButton#primaryBtn { background: #2563eb; }
            QPushButton#primaryBtn:hover { background: #1d4ed8; }
            QPushButton#successBtn { background: #16a34a; }
            QPushButton#successBtn:hover { background: #15803d; }
            QPushButton#dangerBtn { background: #dc2626; }
            QPushButton#dangerBtn:hover { background: #b91c1c; }
            QPushButton#warningBtn { background: #d97706; }
            QPushButton#warningBtn:hover { background: #b45309; }
            QTableWidget { background: white; border: none; gridline-color: #e5e7eb; border-radius: 12px; }
            QHeaderView::section {
                background: #eff6ff; padding: 10px; border: none; font-weight: bold; color: #0f172a;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        title = QLabel("شاشة البيع")
        title.setObjectName("pageTitle")
        subtitle = QLabel("إضافة المنتجات بالباركود، تعديل الكميات، خصم، ووسائل دفع متعددة")
        subtitle.setObjectName("pageSubtitle")

        root.addWidget(title)
        root.addWidget(subtitle)
        root.addWidget(self.build_top_card())
        root.addWidget(self.build_table_card())
        root.addWidget(self.build_bottom_card())

    def build_top_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        row1 = QHBoxLayout()
        row2 = QHBoxLayout()

        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("امسح الباركود أو أدخله")
        self.barcode_input.returnPressed.connect(self.add_by_barcode)

        add_btn = QPushButton("إضافة")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_by_barcode)

        self.customer_input = QLineEdit()
        self.customer_input.setPlaceholderText("اسم العميل")
        self.customer_input.setText("عميل نقدي")

        self.discount_input = QDoubleSpinBox()
        self.discount_input.setMaximum(999999999)
        self.discount_input.setDecimals(2)
        self.discount_input.valueChanged.connect(self.refresh_summary)

        row1.addWidget(QLabel("الباركود:"))
        row1.addWidget(self.barcode_input, 2)
        row1.addWidget(add_btn)
        row1.addWidget(QLabel("العميل:"))
        row1.addWidget(self.customer_input, 1)
        row1.addWidget(QLabel("الخصم:"))
        row1.addWidget(self.discount_input, 1)

        self.payment_method_combo = QComboBox()
        self.payment_method_combo.addItems(list(PAYMENT_METHODS.keys()))
        self.payment_method_combo.currentTextChanged.connect(self.update_submethods)

        self.payment_submethod_combo = QComboBox()

        self.paid_input = QDoubleSpinBox()
        self.paid_input.setMaximum(999999999)
        self.paid_input.setDecimals(2)
        self.paid_input.valueChanged.connect(self.refresh_summary)

        row2.addWidget(QLabel("طريقة الدفع:"))
        row2.addWidget(self.payment_method_combo, 1)
        row2.addWidget(QLabel("التفصيل:"))
        row2.addWidget(self.payment_submethod_combo, 1)
        row2.addWidget(QLabel("المدفوع:"))
        row2.addWidget(self.paid_input, 1)

        layout.addLayout(row1)
        layout.addLayout(row2)

        self.update_submethods()
        return card

    def build_table_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)

        self.table = QTableWidget(0, 9)
        self.table.setHorizontalHeaderLabels([
            "ID", "الباركود", "المنتج", "الكمية", "السعر", "الإجمالي", "+", "تعديل", "حذف"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)
        return card

    def build_bottom_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)

        self.subtotal_label = QLabel(f"الإجمالي قبل الخصم: 0.00 {CURRENCY}")
        self.subtotal_label.setObjectName("summaryLabel")

        self.total_label = QLabel(f"الإجمالي النهائي: 0.00 {CURRENCY}")
        self.total_label.setObjectName("summaryLabel")

        self.remaining_label = QLabel(f"المتبقي: 0.00 {CURRENCY}")
        self.remaining_label.setObjectName("summaryLabel")

        save_btn = QPushButton("حفظ الفاتورة")
        save_btn.setObjectName("successBtn")
        save_btn.clicked.connect(self.finalize_sale)

        clear_btn = QPushButton("إلغاء الفاتورة")
        clear_btn.setObjectName("dangerBtn")
        clear_btn.clicked.connect(self.clear_cart)

        layout.addWidget(self.subtotal_label)
        layout.addWidget(self.total_label)
        layout.addWidget(self.remaining_label)
        layout.addStretch()
        layout.addWidget(save_btn)
        layout.addWidget(clear_btn)

        return card

    def update_submethods(self):
        method = self.payment_method_combo.currentText()
        self.payment_submethod_combo.clear()
        submethods = PAYMENT_METHODS.get(method, [])

        if submethods:
            self.payment_submethod_combo.addItems(submethods)
            self.payment_submethod_combo.setEnabled(True)
        else:
            self.payment_submethod_combo.addItem("-")
            self.payment_submethod_combo.setEnabled(False)

    def add_by_barcode(self):
        barcode = self.barcode_input.text().strip()
        if not barcode:
            return

        product = get_product_by_barcode(barcode)
        if not product:
            QMessageBox.warning(self, "تنبيه", "المنتج غير موجود")
            self.barcode_input.selectAll()
            self.barcode_input.setFocus()
            return

        if product.quantity <= 0:
            QMessageBox.warning(self, "تنبيه", "المنتج غير متاح في المخزون")
            self.barcode_input.clear()
            return

        found = None
        for item in self.cart:
            if item["barcode"] == barcode:
                found = item
                break

        if found:
            if found["quantity"] + 1 > product.quantity:
                QMessageBox.warning(self, "تنبيه", "لا توجد كمية كافية")
                return
            found["quantity"] += 1
            found["line_total"] = found["quantity"] * found["unit_price"]
        else:
            self.cart.append({
                "product_id": product.id,
                "barcode": product.barcode,
                "product_name": product.name,
                "quantity": 1,
                "unit_price": product.sale_price,
                "line_total": product.sale_price,
                "product_ref": product,
            })

        self.barcode_input.clear()
        self.refresh_cart()

    def increase_quantity(self, row):
        if row < 0 or row >= len(self.cart):
            return

        item = self.cart[row]
        product = item["product_ref"]

        if item["quantity"] + 1 > product.quantity:
            QMessageBox.warning(self, "تنبيه", "لا توجد كمية كافية")
            return

        item["quantity"] += 1
        item["line_total"] = item["quantity"] * item["unit_price"]
        self.refresh_cart()

    def edit_quantity(self, row):
        if row < 0 or row >= len(self.cart):
            return

        item = self.cart[row]
        product = item["product_ref"]

        value, ok = QInputDialog.getDouble(
            self,
            "تعديل الكمية",
            f"أدخل الكمية للمنتج: {item['product_name']}",
            item["quantity"],
            0.01,
            product.quantity,
            2
        )

        if ok:
            item["quantity"] = value
            item["line_total"] = item["quantity"] * item["unit_price"]
            self.refresh_cart()

    def remove_row(self, row):
        if 0 <= row < len(self.cart):
            self.cart.pop(row)
            self.refresh_cart()

    def refresh_cart(self):
        self.table.setRowCount(0)

        for row, item in enumerate(self.cart):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(item["product_id"])))
            self.table.setItem(row, 1, QTableWidgetItem(item["barcode"]))
            self.table.setItem(row, 2, QTableWidgetItem(item["product_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(f'{item["quantity"]:.2f}'))
            self.table.setItem(row, 4, QTableWidgetItem(f'{item["unit_price"]:.2f}'))
            self.table.setItem(row, 5, QTableWidgetItem(f'{item["line_total"]:.2f}'))

            plus_btn = QPushButton("+")
            plus_btn.setObjectName("primaryBtn")
            plus_btn.clicked.connect(lambda _, r=row: self.increase_quantity(r))
            self.table.setCellWidget(row, 6, plus_btn)

            edit_btn = QPushButton("تعديل")
            edit_btn.setObjectName("warningBtn")
            edit_btn.clicked.connect(lambda _, r=row: self.edit_quantity(r))
            self.table.setCellWidget(row, 7, edit_btn)

            delete_btn = QPushButton("حذف")
            delete_btn.setObjectName("dangerBtn")
            delete_btn.clicked.connect(lambda _, r=row: self.remove_row(r))
            self.table.setCellWidget(row, 8, delete_btn)

        self.refresh_summary()

    def refresh_summary(self):
        subtotal = sum(item["line_total"] for item in self.cart)
        discount = self.discount_input.value()
        total = max(0, subtotal - discount)
        paid = self.paid_input.value()
        remaining = total - paid

        self.subtotal_label.setText(f"الإجمالي قبل الخصم: {subtotal:.2f} {CURRENCY}")
        self.total_label.setText(f"الإجمالي النهائي: {total:.2f} {CURRENCY}")
        self.remaining_label.setText(f"المتبقي: {remaining:.2f} {CURRENCY}")

    def clear_cart(self):
        self.cart = []
        self.discount_input.setValue(0)
        self.paid_input.setValue(0)
        self.customer_input.setText("عميل نقدي")
        self.refresh_cart()
        self.barcode_input.setFocus()

    def finalize_sale(self):
        if not self.cart:
            QMessageBox.warning(self, "تنبيه", "لا توجد عناصر في الفاتورة")
            return

        customer_name = self.customer_input.text().strip() or "عميل نقدي"
        paid_amount = self.paid_input.value()
        discount_amount = self.discount_input.value()
        payment_method = self.payment_method_combo.currentText()
        payment_submethod = "" if not self.payment_submethod_combo.isEnabled() else self.payment_submethod_combo.currentText()

        ok, result = save_invoice(
            customer_name=customer_name,
            paid_amount=paid_amount,
            cart_items=self.cart,
            discount_amount=discount_amount,
            payment_method=payment_method,
            payment_submethod=payment_submethod
        )

        if ok:
            invoice_text = format_invoice_text(
                result["invoice_number"],
                customer_name,
                result["total_amount"],
                result["paid_amount"],
                result["remaining_amount"],
                self.cart,
                CURRENCY,
                discount_amount=discount_amount,
                payment_method=payment_method,
                payment_submethod=payment_submethod
            )
            path = save_text_file("invoice", invoice_text)

            QMessageBox.information(
                self,
                "تم",
                f"تم حفظ الفاتورة بنجاح\n"
                f"رقمها: {result['invoice_number']}\n"
                f"طريقة الدفع: {payment_method} {payment_submethod}\n"
                f"تم حفظ ملف الطباعة في:\n{path}"
            )
            self.clear_cart()
        else:
            QMessageBox.critical(self, "خطأ", result)
