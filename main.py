import sys

from PySide6.QtWidgets import ( # pyright: ignore[reportMissingImports]
    QApplication,
    QWidget,
    QVBoxLayout,
    QTabWidget
)

from PySide6.QtCore import Qt # pyright: ignore[reportMissingImports]

from ui.title_bar import TitleBar

from ui.home_page import HomePage
from ui.image_page import ImagePage
from ui.video_page import VideoPage
from ui.audio_page import AudioPage
from ui.screen_page import ScreenPage
from ui.mic_page import MicPage


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        # إزالة إطار ويندوز
        self.setWindowFlags(
            Qt.FramelessWindowHint
        )

        self.resize(1300, 750)

        self.setLayoutDirection(
            Qt.RightToLeft
        )

        self.setStyleSheet("""
            background-color: #121212;
            color: white;
        """)

        layout = QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        layout.setSpacing(0)

        # ======================
        # الشريط العلوي
        # ======================

        self.title_bar = TitleBar(self)

        # ======================
        # التبويبات
        # ======================

        tabs = QTabWidget()

        tabs.addTab(HomePage(), "الرئيسية")
        tabs.addTab(ImagePage(), "الصور")
        tabs.addTab(VideoPage(), "الفيديو")
        tabs.addTab(AudioPage(), "الصوت")
        tabs.addTab(ScreenPage(), "سطح المكتب")
        tabs.addTab(MicPage(), "الميكروفون")

        tabs.setStyleSheet("""

            QTabWidget::pane{
                border: none;
            }

            QTabBar::tab{
                background: #1f1f1f;
                color: white;
                padding: 12px;
                min-width: 120px;
                border-radius: 8px;
                margin: 4px;
            }

            QTabBar::tab:selected{
                background: #3b82f6;
            }

        """)

        # ======================
        # الإضافة
        # ======================

        layout.addWidget(self.title_bar)

        layout.addWidget(tabs)

        self.setLayout(layout)


app = QApplication(sys.argv)

window = MainWindow()

window.show()

sys.exit(app.exec())