from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame
)
from license_manager import activate_license, is_license_activated


class LicenseWindow(QWidget):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("تفعيل البرنامج")
        self.resize(520, 260)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QWidget {
                background: #f4f7fb;
                font-family: Arial;
            }
            QFrame {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 18px;
            }
            QLabel#title {
                font-size: 22px;
                font-weight: bold;
                color: #0f172a;
            }
            QLabel#subtitle {
                color: #64748b;
            }
            QLineEdit {
                padding: 12px;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                background: white;
            }
            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-weight: bold;
                background: #2563eb;
                color: white;
            }
            QPushButton:hover {
                background: #1d4ed8;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)

        card = QFrame()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("تفعيل البرنامج")
        title.setObjectName("title")

        subtitle = QLabel("أدخل مفتاح الترخيص للمتابعة")
        subtitle.setObjectName("subtitle")

        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("مفتاح الترخيص")
        self.key_input.returnPressed.connect(self.handle_activate)

        activate_btn = QPushButton("تفعيل")
        activate_btn.clicked.connect(self.handle_activate)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.key_input)
        layout.addWidget(activate_btn)

        root.addWidget(card)

    def handle_activate(self):
        key = self.key_input.text().strip()
        ok, msg = activate_license(key)
        if ok and is_license_activated():
            QMessageBox.information(self, "تم", msg)
            self.close()
            self.on_success()
        else:
            QMessageBox.critical(self, "خطأ", msg)
