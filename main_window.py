from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget
)

from settings import APP_NAME
from dashboard_page import DashboardPage
from products_page import ProductsPage
from sales_page import SalesPage
from invoices_page import InvoicesPage
from users_page import UsersPage
from settings_page import SettingsPage
from reports_page import ReportsPage
from inventory_page import InventoryPage


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.buttons = []
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle(f"{APP_NAME} - {self.user.full_name}")
        self.resize(1360, 820)

        self.setStyleSheet("""
            QMainWindow, QWidget#centralWidget {
                background: #f4f7fb;
                font-family: Arial;
            }

            QFrame#sidebar {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #0f172a, stop:1 #1e293b);
            }

            QLabel#brand {
                font-size: 22px;
                font-weight: bold;
                color: white;
            }

            QLabel#userInfo {
                color: #cbd5e1;
                font-size: 11px;
            }

            QPushButton#navBtn {
                background: transparent;
                color: white;
                text-align: right;
                padding: 10px 12px;
                border-radius: 10px;
                font-size: 11pt;
                font-weight: bold;
            }

            QPushButton#navBtn:hover {
                background: rgba(255,255,255,0.12);
            }

            QPushButton#navBtnActive {
                background: rgba(255,255,255,0.18);
                color: white;
                text-align: right;
                padding: 10px 12px;
                border-radius: 10px;
                font-size: 11pt;
                font-weight: bold;
            }
        """)

        central = QWidget()
        central.setObjectName("centralWidget")
        central.setLayoutDirection(Qt.LeftToRight)
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.stack = QStackedWidget()

        self.dashboard_page = DashboardPage()
        self.sales_page = SalesPage()
        self.products_page = ProductsPage()
        self.invoices_page = InvoicesPage(self.user.role)
        self.inventory_page = InventoryPage()

        self.stack.addWidget(self.dashboard_page)   # 0
        self.stack.addWidget(self.sales_page)       # 1
        self.stack.addWidget(self.products_page)    # 2
        self.stack.addWidget(self.invoices_page)    # 3
        self.stack.addWidget(self.inventory_page)   # 4

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(180)
        sidebar.setLayoutDirection(Qt.RightToLeft)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12, 18, 12, 18)
        side_layout.setSpacing(8)

        brand = QLabel(APP_NAME)
        brand.setObjectName("brand")

        user_info = QLabel(f"{self.user.full_name}\nالصلاحية: {self.user.role}")
        user_info.setObjectName("userInfo")

        side_layout.addWidget(brand)
        side_layout.addWidget(user_info)
        side_layout.addSpacing(10)

        self.add_nav_button(side_layout, "🏠 الرئيسية", 0)
        self.add_nav_button(side_layout, "💰 البيع", 1)
        self.add_nav_button(side_layout, "📦 المنتجات", 2)
        self.add_nav_button(side_layout, "🧾 الفواتير", 3)
        self.add_nav_button(side_layout, "📋 الجرد", 4)

        next_index = 5
        if self.user.role == "admin":
            self.users_page = UsersPage()
            self.reports_page = ReportsPage()
            self.settings_page = SettingsPage()

            self.stack.addWidget(self.users_page)
            self.stack.addWidget(self.reports_page)
            self.stack.addWidget(self.settings_page)

            self.add_nav_button(side_layout, "👥 المستخدمون", next_index)
            self.add_nav_button(side_layout, "📊 التقارير", next_index + 1)
            self.add_nav_button(side_layout, "⚙️ الإعدادات", next_index + 2)

        side_layout.addStretch()

        exit_btn = QPushButton("خروج")
        exit_btn.setObjectName("navBtn")
        exit_btn.clicked.connect(self.close)
        side_layout.addWidget(exit_btn)

        # مهم جدًا: المحتوى أولًا ثم القائمة
        root.addWidget(self.stack, 1)
        root.addWidget(sidebar)

        self.set_active_button(0)

    def add_nav_button(self, layout, text, index):
        btn = QPushButton(text)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.switch_page(index))
        layout.addWidget(btn)
        self.buttons.append(btn)

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)
        self.set_active_button(index)

        current_widget = self.stack.currentWidget()
        if hasattr(current_widget, "load_data"):
            current_widget.load_data()
        elif hasattr(current_widget, "load_products"):
            current_widget.load_products()
        elif hasattr(current_widget, "load_invoices"):
            current_widget.load_invoices()
        elif hasattr(current_widget, "load_users"):
            current_widget.load_users()

    def set_active_button(self, active_index):
        for i, btn in enumerate(self.buttons):
            btn.setObjectName("navBtnActive" if i == active_index else "navBtn")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
