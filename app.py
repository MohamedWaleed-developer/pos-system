import sys
from PySide6.QtWidgets import QApplication
from database import init_db
from splash_screen import SplashScreen
from login_window import LoginWindow
from license_window import LicenseWindow
from license_manager import is_license_activated


def start_app():
    global login_window, license_window

    if is_license_activated():
        login_window = LoginWindow()
        login_window.show()
    else:
        license_window = LicenseWindow(on_success=show_login_after_license)
        license_window.show()


def show_login_after_license():
    global login_window
    login_window = LoginWindow()
    login_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    init_db()
    splash = SplashScreen(on_finished=start_app)
    splash.show()
    sys.exit(app.exec())
