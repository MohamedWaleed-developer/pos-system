from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QFrame, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QFormLayout, QComboBox, QCheckBox
)
from user_service import get_all_users, add_user, update_user, delete_user


class UsersPage(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_user_id = None
        self.setLayoutDirection(Qt.RightToLeft)
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget { background: #f4f7fb; font-family: Arial; }
            QFrame {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 16px;
            }
            QLabel#title {
                font-size: 22px;
                font-weight: bold;
                color: #0f172a;
            }
            QLineEdit, QComboBox {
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
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("إدارة المستخدمين")
        title.setObjectName("title")
        root.addWidget(title)

        top = QHBoxLayout()

        form_card = QFrame()
        form_layout = QVBoxLayout(form_card)

        form = QFormLayout()
        self.username_input = QLineEdit()
        self.fullname_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("اتركها فارغة بدون تغيير")
        self.role_input = QComboBox()
        self.role_input.addItems(["admin", "cashier"])
        self.active_input = QCheckBox("نشط")
        self.active_input.setChecked(True)

        form.addRow("اسم المستخدم:", self.username_input)
        form.addRow("الاسم الكامل:", self.fullname_input)
        form.addRow("كلمة المرور:", self.password_input)
        form.addRow("الصلاحية:", self.role_input)
        form.addRow("", self.active_input)

        form_layout.addLayout(form)

        btn_row = QHBoxLayout()
        add_btn = QPushButton("إضافة")
        add_btn.clicked.connect(self.handle_add)
        update_btn = QPushButton("تعديل")
        update_btn.clicked.connect(self.handle_update)
        delete_btn = QPushButton("حذف")
        delete_btn.clicked.connect(self.handle_delete)
        clear_btn = QPushButton("تفريغ")
        clear_btn.clicked.connect(self.clear_form)

        btn_row.addWidget(add_btn)
        btn_row.addWidget(update_btn)
        btn_row.addWidget(delete_btn)
        btn_row.addWidget(clear_btn)
        form_layout.addLayout(btn_row)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "اسم المستخدم", "الاسم الكامل", "الصلاحية", "الحالة"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.cellClicked.connect(self.select_row)

        top.addWidget(form_card, 1)
        top.addWidget(self.table, 2)

        root.addLayout(top)

    def load_users(self):
        users = get_all_users()
        self.table.setRowCount(0)
        for row, user in enumerate(users):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            self.table.setItem(row, 1, QTableWidgetItem(user.username))
            self.table.setItem(row, 2, QTableWidgetItem(user.full_name))
            self.table.setItem(row, 3, QTableWidgetItem(user.role))
            self.table.setItem(row, 4, QTableWidgetItem("نشط" if user.is_active else "معطل"))

    def clear_form(self):
        self.selected_user_id = None
        self.username_input.clear()
        self.fullname_input.clear()
        self.password_input.clear()
        self.role_input.setCurrentIndex(0)
        self.active_input.setChecked(True)

    def select_row(self, row, _):
        self.selected_user_id = int(self.table.item(row, 0).text())
        self.username_input.setText(self.table.item(row, 1).text())
        self.fullname_input.setText(self.table.item(row, 2).text())
        self.role_input.setCurrentText(self.table.item(row, 3).text())
        self.active_input.setChecked(self.table.item(row, 4).text() == "نشط")
        self.password_input.clear()

    def handle_add(self):
        username = self.username_input.text().strip()
        fullname = self.fullname_input.text().strip()
        password = self.password_input.text().strip()
        role = self.role_input.currentText()

        if not username or not fullname or not password:
            QMessageBox.warning(self, "تنبيه", "كل الحقول مطلوبة")
            return

        ok, msg = add_user(username, fullname, password, role)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_users()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_update(self):
        if not self.selected_user_id:
            QMessageBox.warning(self, "تنبيه", "اختر مستخدمًا أولًا")
            return

        ok, msg = update_user(
            self.selected_user_id,
            self.username_input.text().strip(),
            self.fullname_input.text().strip(),
            self.password_input.text().strip(),
            self.role_input.currentText(),
            self.active_input.isChecked(),
        )
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_users()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_delete(self):
        if not self.selected_user_id:
            QMessageBox.warning(self, "تنبيه", "اختر مستخدمًا أولًا")
            return

        ok, msg = delete_user(self.selected_user_id)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.clear_form()
            self.load_users()
        else:
            QMessageBox.critical(self, "خطأ", msg)
