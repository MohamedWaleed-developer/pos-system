from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox, QCheckBox
)
from auth_service import authenticate_user
from main_window import MainWindow
from settings import APP_NAME


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.main_window = None
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle(f"{APP_NAME} - Login")
        self.resize(1020, 620)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QWidget {
                font-family: Arial;
                font-size: 12pt;
            }
            QWidget#root {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #eaf2ff, stop:1 #f8fbff);
            }
            QFrame#leftPanel {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #0f172a, stop:1 #2563eb);
                border-radius: 24px;
            }
            QFrame#rightCard {
                background: white;
                border: 1px solid #dbe3ef;
                border-radius: 24px;
            }
            QLabel#brand {
                font-size: 30px;
                font-weight: bold;
                color: white;
            }
            QLabel#leftText {
                font-size: 15px;
                color: #dbeafe;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: bold;
                color: #111827;
            }
            QLabel#subtitle {
                color: #64748b;
            }
            QLineEdit {
                padding: 12px;
                border: 1px solid #cbd5e1;
                border-radius: 12px;
                background: #f8fafc;
            }
            QLineEdit:focus {
                border: 2px solid #2563eb;
                background: white;
            }
            QPushButton {
                border: none;
                border-radius: 12px;
                padding: 12px;
                font-weight: bold;
            }
            QPushButton#loginBtn {
                background: #2563eb;
                color: white;
            }
            QPushButton#loginBtn:hover {
                background: #1d4ed8;
            }
            QPushButton#exitBtn {
                background: #e5e7eb;
                color: #111827;
            }
            QPushButton#exitBtn:hover {
                background: #d1d5db;
            }
        """)
        self.setObjectName("root")

        root = QHBoxLayout(self)
        root.setContentsMargins(36, 36, 36, 36)
        root.setSpacing(24)

        left = QFrame()
        left.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(32, 32, 32, 32)

        brand = QLabel(APP_NAME)
        brand.setObjectName("brand")

        left_text = QLabel("نظام كاشير حديث\nسريع - مستقر - أوفلاين بالكامل")
        left_text.setObjectName("leftText")
        left_text.setWordWrap(True)

        features = QLabel("• واجهة عصرية\n• إدارة منتجات وفواتير\n• تقارير وأرباح\n• باركود ونسخ احتياطي")
        features.setStyleSheet("color:white;font-size:14px;")
        features.setWordWrap(True)

        left_layout.addWidget(brand)
        left_layout.addSpacing(20)
        left_layout.addWidget(left_text)
        left_layout.addSpacing(20)
        left_layout.addWidget(features)
        left_layout.addStretch()

        right = QFrame()
        right.setObjectName("rightCard")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(40, 40, 40, 40)
        right_layout.setSpacing(14)

        title = QLabel("تسجيل الدخول")
        title.setObjectName("title")

        subtitle = QLabel("أدخل بيانات المستخدم للمتابعة")
        subtitle.setObjectName("subtitle")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("اسم المستخدم")
        self.username_input.setText("admin")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("كلمة المرور")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText("admin123")
        self.password_input.returnPressed.connect(self.handle_login)

        show_password = QCheckBox("إظهار كلمة المرور")
        show_password.toggled.connect(self.toggle_password)

        self.login_btn = QPushButton("دخول")
        self.login_btn.setObjectName("loginBtn")
        self.login_btn.clicked.connect(self.handle_login)

        exit_btn = QPushButton("إغلاق")
        exit_btn.setObjectName("exitBtn")
        exit_btn.clicked.connect(self.close)

        buttons = QHBoxLayout()
        buttons.addWidget(self.login_btn)
        buttons.addWidget(exit_btn)

        right_layout.addStretch()
        right_layout.addWidget(title)
        right_layout.addWidget(subtitle)
        right_layout.addSpacing(10)
        right_layout.addWidget(self.username_input)
        right_layout.addWidget(self.password_input)
        right_layout.addWidget(show_password)
        right_layout.addLayout(buttons)
        right_layout.addStretch()

        root.addWidget(left, 1)
        root.addWidget(right, 1)

    def toggle_password(self, checked):
        self.password_input.setEchoMode(
            QLineEdit.Normal if checked else QLineEdit.Password
        )

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "تنبيه", "أدخل اسم المستخدم وكلمة المرور")
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("جاري التحقق...")

        user = authenticate_user(username, password)

        self.login_btn.setEnabled(True)
        self.login_btn.setText("دخول")

        if not user:
            QMessageBox.critical(self, "خطأ", "بيانات الدخول غير صحيحة")
            self.password_input.selectAll()
            self.password_input.setFocus()
            return

        self.main_window = MainWindow(user)
        self.main_window.show()
        self.close()
