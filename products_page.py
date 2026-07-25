from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QFrame, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFormLayout, QComboBox, QDoubleSpinBox, QAbstractItemView
)

from product_service import (
    get_all_products,
    add_product,
    update_product,
    delete_product,
    search_products
)
from barcode_service import generate_unique_barcode
from barcode_image_service import generate_barcode_png
from printing_service import save_text_file, format_barcode_text


class ProductsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_product_id = None
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        self.setLayoutDirection(Qt.RightToLeft)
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
                font-size: 16px;
                font-weight: bold;
                color: #1e293b;
            }

            QLabel#statsLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2563eb;
            }

            QLineEdit, QComboBox, QDoubleSpinBox {
                padding: 10px;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                background: white;
                min-height: 18px;
            }

            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #2563eb;
            }

            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 10px 14px;
                font-weight: bold;
                color: white;
            }

            QPushButton#primaryBtn { background: #2563eb; }
            QPushButton#primaryBtn:hover { background: #1d4ed8; }

            QPushButton#successBtn { background: #16a34a; }
            QPushButton#successBtn:hover { background: #15803d; }

            QPushButton#warningBtn { background: #d97706; }
            QPushButton#warningBtn:hover { background: #b45309; }

            QPushButton#dangerBtn { background: #dc2626; }
            QPushButton#dangerBtn:hover { background: #b91c1c; }

            QPushButton#mutedBtn {
                background: #e5e7eb;
                color: #111827;
            }
            QPushButton#mutedBtn:hover {
                background: #d1d5db;
            }

            QTableWidget {
                background: white;
                border: none;
                gridline-color: #e5e7eb;
                border-radius: 12px;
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

        title = QLabel("إدارة المنتجات")
        title.setObjectName("pageTitle")

        subtitle = QLabel("إضافة، تعديل، حذف، بحث، وتوليد باركود للمنتجات")
        subtitle.setObjectName("pageSubtitle")

        self.stats_label = QLabel("عدد المنتجات: 0")
        self.stats_label.setObjectName("statsLabel")

        root.addWidget(title)
        root.addWidget(subtitle)
        root.addWidget(self.stats_label)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        content_layout.addWidget(self.build_form_card(), 1)
        content_layout.addWidget(self.build_table_card(), 2)

        root.addLayout(content_layout)

    def build_form_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        section_title = QLabel("بيانات المنتج")
        section_title.setObjectName("sectionTitle")
        layout.addWidget(section_title)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignRight)

        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("أدخل الباركود أو ولّده تلقائيًا")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("اسم المنتج")

        self.sale_price_input = QDoubleSpinBox()
        self.sale_price_input.setMaximum(999999999)
        self.sale_price_input.setDecimals(2)

        self.cost_price_input = QDoubleSpinBox()
        self.cost_price_input.setMaximum(999999999)
        self.cost_price_input.setDecimals(2)

        self.quantity_input = QDoubleSpinBox()
        self.quantity_input.setMaximum(999999999)
        self.quantity_input.setDecimals(2)

        self.unit_input = QComboBox()
        self.unit_input.addItems(["قطعة", "علبة", "كيلو", "لتر", "متر", "طرد"])

        form.addRow("الباركود:", self.barcode_input)
        form.addRow("اسم المنتج:", self.name_input)
        form.addRow("سعر البيع:", self.sale_price_input)
        form.addRow("سعر الشراء:", self.cost_price_input)
        form.addRow("الكمية:", self.quantity_input)
        form.addRow("الوحدة:", self.unit_input)

        layout.addLayout(form)

        barcode_row = QHBoxLayout()

        generate_btn = QPushButton("توليد باركود")
        generate_btn.setObjectName("warningBtn")
        generate_btn.clicked.connect(self.handle_generate_barcode)

        save_text_btn = QPushButton("باركود نصي")
        save_text_btn.setObjectName("mutedBtn")
        save_text_btn.clicked.connect(self.handle_save_barcode)

        png_btn = QPushButton("باركود PNG")
        png_btn.setObjectName("primaryBtn")
        png_btn.clicked.connect(self.handle_export_barcode_png)

        barcode_row.addWidget(generate_btn)
        barcode_row.addWidget(save_text_btn)
        barcode_row.addWidget(png_btn)

        layout.addLayout(barcode_row)

        actions_row_1 = QHBoxLayout()
        actions_row_2 = QHBoxLayout()

        add_btn = QPushButton("إضافة")
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self.handle_add)

        update_btn = QPushButton("تعديل")
        update_btn.setObjectName("primaryBtn")
        update_btn.clicked.connect(self.handle_update)

        delete_btn = QPushButton("حذف")
        delete_btn.setObjectName("dangerBtn")
        delete_btn.clicked.connect(self.handle_delete)

        clear_btn = QPushButton("تفريغ")
        clear_btn.setObjectName("mutedBtn")
        clear_btn.clicked.connect(self.clear_form)

        actions_row_1.addWidget(add_btn)
        actions_row_1.addWidget(update_btn)
        actions_row_2.addWidget(delete_btn)
        actions_row_2.addWidget(clear_btn)

        layout.addLayout(actions_row_1)
        layout.addLayout(actions_row_2)
        layout.addStretch()

        return card

    def build_table_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        section_title = QLabel("قائمة المنتجات")
        section_title.setObjectName("sectionTitle")
        layout.addWidget(section_title)

        search_row = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("ابحث بالاسم أو الباركود")
        self.search_input.textChanged.connect(self.handle_live_search)

        search_btn = QPushButton("بحث")
        search_btn.setObjectName("primaryBtn")
        search_btn.clicked.connect(self.handle_search)

        refresh_btn = QPushButton("تحديث")
        refresh_btn.setObjectName("mutedBtn")
        refresh_btn.clicked.connect(self.load_products)

        search_row.addWidget(self.search_input)
        search_row.addWidget(search_btn)
        search_row.addWidget(refresh_btn)
        layout.addLayout(search_row)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "ID", "الباركود", "الاسم", "سعر البيع", "سعر الشراء", "الكمية", "الوحدة"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.select_row)

        layout.addWidget(self.table)
        return card

    def handle_generate_barcode(self):
        self.barcode_input.setText(generate_unique_barcode())

    def handle_save_barcode(self):
        barcode = self.barcode_input.text().strip()
        name = self.name_input.text().strip()
        if not barcode or not name:
            QMessageBox.warning(self, "تنبيه", "أدخل أو اختر منتجًا أولًا")
            return

        content = format_barcode_text(name, barcode)
        path = save_text_file("barcode", content)
        QMessageBox.information(self, "تم", f"تم حفظ ملف الباركود في:\n{path}")

    def handle_export_barcode_png(self):
        barcode = self.barcode_input.text().strip()
        if not barcode:
            QMessageBox.warning(self, "تنبيه", "أدخل أو اختر باركود أولًا")
            return

        try:
            path = generate_barcode_png(barcode, "product_barcode")
            QMessageBox.information(self, "تم", f"تم إنشاء صورة الباركود:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", str(e))

    def validate_form(self):
        barcode = self.barcode_input.text().strip()
        name = self.name_input.text().strip()

        if not barcode:
            QMessageBox.warning(self, "تنبيه", "الباركود مطلوب")
            return None
        if not name:
            QMessageBox.warning(self, "تنبيه", "اسم المنتج مطلوب")
            return None

        return (
            barcode,
            name,
            self.sale_price_input.value(),
            self.cost_price_input.value(),
            self.quantity_input.value(),
            self.unit_input.currentText(),
        )

    def clear_form(self):
        self.selected_product_id = None
        self.barcode_input.clear()
        self.name_input.clear()
        self.sale_price_input.setValue(0)
        self.cost_price_input.setValue(0)
        self.quantity_input.setValue(0)
        self.unit_input.setCurrentIndex(0)
        self.table.clearSelection()
        self.barcode_input.setFocus()

    def load_products(self):
        products = get_all_products()
        self.fill_table(products)
        self.stats_label.setText(f"عدد المنتجات: {len(products)}")

    def fill_table(self, products):
        self.table.setRowCount(0)
        for row_index, product in enumerate(products):
            self.table.insertRow(row_index)
            self.table.setItem(row_index, 0, QTableWidgetItem(str(product.id)))
            self.table.setItem(row_index, 1, QTableWidgetItem(product.barcode))
            self.table.setItem(row_index, 2, QTableWidgetItem(product.name))
            self.table.setItem(row_index, 3, QTableWidgetItem(f"{product.sale_price:.2f}"))
            self.table.setItem(row_index, 4, QTableWidgetItem(f"{product.cost_price:.2f}"))
            self.table.setItem(row_index, 5, QTableWidgetItem(f"{product.quantity:.2f}"))
            self.table.setItem(row_index, 6, QTableWidgetItem(product.unit))

    def select_row(self, row, _column):
        self.selected_product_id = int(self.table.item(row, 0).text())
        self.barcode_input.setText(self.table.item(row, 1).text())
        self.name_input.setText(self.table.item(row, 2).text())
        self.sale_price_input.setValue(float(self.table.item(row, 3).text()))
        self.cost_price_input.setValue(float(self.table.item(row, 4).text()))
        self.quantity_input.setValue(float(self.table.item(row, 5).text()))
        unit = self.table.item(row, 6).text()
        index = self.unit_input.findText(unit)
        if index >= 0:
            self.unit_input.setCurrentIndex(index)

    def handle_add(self):
        data = self.validate_form()
        if not data:
            return
        ok, msg = add_product(*data)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_products()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_update(self):
        if not self.selected_product_id:
            QMessageBox.warning(self, "تنبيه", "اختر منتجًا أولًا")
            return
        data = self.validate_form()
        if not data:
            return
        ok, msg = update_product(self.selected_product_id, *data)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_products()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_delete(self):
        if not self.selected_product_id:
            QMessageBox.warning(self, "تنبيه", "اختر منتجًا أولًا")
            return
        reply = QMessageBox.question(self, "تأكيد الحذف", "هل تريد حذف المنتج المحدد؟")
        if reply != QMessageBox.Yes:
            return

        ok, msg = delete_product(self.selected_product_id)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_products()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_search(self):
        keyword = self.search_input.text().strip()
        if not keyword:
            self.load_products()
            return
        products = search_products(keyword)
        self.fill_table(products)
        self.stats_label.setText(f"نتائج البحث: {len(products)}")

    def handle_live_search(self):
        keyword = self.search_input.text().strip()
        if not keyword:
            self.load_products()
            return
        products = search_products(keyword)
        self.fill_table(products)
        self.stats_label.setText(f"نتائج البحث: {len(products)}")
