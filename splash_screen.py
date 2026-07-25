from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QGraphicsOpacityEffect
from settings import APP_NAME


class SplashScreen(QWidget):
    def __init__(self, on_finished):
        super().__init__()
        self.on_finished = on_finished
        self.setup_ui()
        self.start_animation()

    def setup_ui(self):
        self.setFixedSize(760, 420)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.container = QWidget(self)
        self.container.setGeometry(20, 20, 720, 380)
        self.container.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #0f172a, stop:0.5 #1e3a8a, stop:1 #2563eb);
                border-radius: 24px;
            }
            QLabel {
                color: white;
                background: transparent;
            }
            QProgressBar {
                border: none;
                background: rgba(255,255,255,0.15);
                border-radius: 8px;
                height: 16px;
                text-align: center;
                color: white;
                font-weight: bold;
            }
            QProgressBar::chunk {
                border-radius: 8px;
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #22c55e, stop:1 #4ade80);
            }
        """)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(14)

        self.title = QLabel(APP_NAME)
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Arial", 30, QFont.Bold))

        self.subtitle = QLabel("Modern Offline POS")
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setFont(QFont("Arial", 13))

        self.status = QLabel("جاري تجهيز النظام...")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setFont(QFont("Arial", 11))

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        self.footer = QLabel("Powered by Dragon")
        self.footer.setAlignment(Qt.AlignCenter)
        self.footer.setFont(QFont("Arial", 10))

        layout.addStretch()
        layout.addWidget(self.title)
        layout.addWidget(self.subtitle)
        layout.addSpacing(12)
        layout.addWidget(self.status)
        layout.addWidget(self.progress)
        layout.addStretch()
        layout.addWidget(self.footer)

    def start_animation(self):
        self.opacity = QGraphicsOpacityEffect()
        self.container.setGraphicsEffect(self.opacity)

        self.fade = QPropertyAnimation(self.opacity, b"opacity")
        self.fade.setDuration(900)
        self.fade.setStartValue(0.0)
        self.fade.setEndValue(1.0)
        self.fade.setEasingCurve(QEasingCurve.OutCubic)
        self.fade.start()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.timer.start(35)

    def showEvent(self, event):
        super().showEvent(event)
        screen = self.screen().availableGeometry()
        self.move(
            screen.center().x() - self.width() // 2,
            screen.center().y() - self.height() // 2
        )

    def advance(self):
        value = self.progress.value() + 2
        self.progress.setValue(value)

        if value < 30:
            self.status.setText("تحميل المكونات...")
        elif value < 60:
            self.status.setText("فحص قاعدة البيانات...")
        elif value < 90:
            self.status.setText("تجهيز الواجهة...")
        else:
            self.status.setText("تم، جاري الدخول...")

        if value >= 100:
            self.timer.stop()
            QTimer.singleShot(300, self.finish)

    def finish(self):
        self.close()
        self.on_finished()
