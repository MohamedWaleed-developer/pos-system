from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox,
    QHBoxLayout, QLineEdit, QFileDialog, QFrame
)

from backup_service import create_backup, list_backups, restore_backup
from license_manager import activate_license, get_license_info, is_license_activated
from printing_service import save_text_file, print_text_file


class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh_license_status()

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
            QLabel#status {
                color: #334155;
                line-height: 1.6;
            }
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
            QPushButton:hover {
                background: #1d4ed8;
            }
            QPushButton#mutedBtn {
                background: #e5e7eb;
                color: #111827;
            }
            QPushButton#mutedBtn:hover {
                background: #d1d5db;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        title = QLabel("الإعدادات")
        title.setObjectName("pageTitle")
        subtitle = QLabel("الترخيص، النسخ الاحتياطي، الاستعادة، والطباعة")
        subtitle.setObjectName("pageSubtitle")

        root.addWidget(title)
        root.addWidget(subtitle)

        root.addWidget(self.build_license_card())
        root.addWidget(self.build_backup_card())
        root.addWidget(self.build_print_card())
        root.addStretch()

    def build_license_card(self):
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("الترخيص")
        title.setObjectName("sectionTitle")

        self.license_status = QLabel()
        self.license_status.setObjectName("status")
        self.license_status.setWordWrap(True)

        row = QHBoxLayout()
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("أدخل مفتاح الترخيص")

        activate_btn = QPushButton("تفعيل الترخيص")
        activate_btn.clicked.connect(self.handle_activate_license)

        row.addWidget(self.license_input)
        row.addWidget(activate_btn)

        layout.addWidget(title)
        layout.addWidget(self.license_status)
        layout.addLayout(row)
        return card

    def build_backup_card(self):
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("النسخ الاحتياطي")
        title.setObjectName("sectionTitle")

        row = QHBoxLayout()

        backup_btn = QPushButton("إنشاء نسخة احتياطية")
        backup_btn.clicked.connect(self.handle_backup)

        restore_btn = QPushButton("استعادة نسخة احتياطية")
        restore_btn.clicked.connect(self.handle_restore)

        count_btn = QPushButton("عرض عدد النسخ")
        count_btn.setObjectName("mutedBtn")
        count_btn.clicked.connect(self.handle_list_backups)

        row.addWidget(backup_btn)
        row.addWidget(restore_btn)
        row.addWidget(count_btn)

        layout.addWidget(title)
        layout.addLayout(row)
        return card

    def build_print_card(self):
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("الطباعة")
        title.setObjectName("sectionTitle")

        row = QHBoxLayout()

        test_print_btn = QPushButton("طباعة تجريبية")
        test_print_btn.clicked.connect(self.handle_test_print)

        save_file_btn = QPushButton("حفظ ملف تجريبي")
        save_file_btn.setObjectName("mutedBtn")
        save_file_btn.clicked.connect(self.handle_save_test_file)

        row.addWidget(test_print_btn)
        row.addWidget(save_file_btn)

        layout.addWidget(title)
        layout.addLayout(row)
        return card

    def refresh_license_status(self):
        info = get_license_info()
        if is_license_activated():
            self.license_status.setText(
                f"حالة الترخيص: مفعل\n"
                f"المفتاح: {info.get('license_key')}\n"
                f"الجهاز: {info.get('machine_id')}\n"
                f"ملاحظة: هذا الترخيص محلي حاليًا ويحتاج ربطًا أقوى للإنتاج."
            )
        else:
            self.license_status.setText("حالة الترخيص: غير مفعل")

    def handle_activate_license(self):
        key = self.license_input.text().strip()
        ok, msg = activate_license(key)
        if ok:
            QMessageBox.information(self, "تم", msg)
            self.refresh_license_status()
            self.license_input.clear()
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_backup(self):
        ok, result = create_backup()
        if ok:
            QMessageBox.information(self, "تم", f"تم إنشاء النسخة الاحتياطية:\n{result}")
        else:
            QMessageBox.critical(self, "خطأ", result)

    def handle_restore(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختر نسخة احتياطية",
            "data/backups",
            "Database Files (*.db)"
        )
        if not file_path:
            return

        ok, msg = restore_backup(file_path)
        if ok:
            QMessageBox.information(self, "تم", msg)
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def handle_list_backups(self):
        backups = list_backups()
        QMessageBox.information(self, "النسخ الاحتياطية", f"عدد النسخ الاحتياطية: {len(backups)}")

    def handle_test_print(self):
        path = save_text_file("test_print", "هذه طباعة تجريبية من Dragon POS")
        ok, msg = print_text_file(path)
        if ok:
            QMessageBox.information(self, "تم", f"{msg}\n{path}")
        else:
            QMessageBox.warning(self, "تعذر الطباعة", f"{msg}\nتم حفظ الملف هنا:\n{path}")

    def handle_save_test_file(self):
        path = save_text_file("test_file", "هذا ملف تجريبي محفوظ من صفحة الإعدادات")
        QMessageBox.information(self, "تم", f"تم حفظ الملف:\n{path}")
