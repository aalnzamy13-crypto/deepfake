from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QPushButton
)

from PySide6.QtCore import Qt, QPoint


class TitleBar(QWidget):

    def __init__(self, parent=None):
        super().__init__()

        self.parent = parent

        self.start = QPoint(0, 0)
        self.pressing = False

        self.setFixedHeight(45)

        self.setStyleSheet("""
            background-color: #0f0f0f;
        """)

        layout = QHBoxLayout()

        layout.setContentsMargins(10, 0, 10, 0)

        # ======================
        # العنوان
        # ======================

        title = QLabel("DeepFake Detector")

        title.setStyleSheet("""
            color: white;
            font-size: 15px;
            font-weight: bold;
        """)

        # ======================
        # الأزرار
        # ======================

        self.min_btn = QPushButton("—")
        self.max_btn = QPushButton("□")
        self.close_btn = QPushButton("✕")

        buttons = [
            self.min_btn,
            self.max_btn,
            self.close_btn
        ]

        for btn in buttons:

            btn.setFixedSize(40, 30)

            btn.setStyleSheet("""
                QPushButton{
                    background-color: transparent;
                    color: white;
                    border: none;
                    font-size: 16px;
                }

                QPushButton:hover{
                    background-color: #2a2a2a;
                }
            """)

        self.close_btn.setStyleSheet("""
            QPushButton{
                background-color: transparent;
                color: white;
                border: none;
                font-size: 16px;
            }

            QPushButton:hover{
                background-color: red;
            }
        """)

        # ======================
        # وظائف الأزرار
        # ======================

        self.min_btn.clicked.connect(
            self.parent.showMinimized
        )

        self.max_btn.clicked.connect(
            self.toggle_max_restore
        )

        self.close_btn.clicked.connect(
            self.parent.close
        )

        # ======================
        # التخطيط
        # ======================

        layout.addWidget(title)

        layout.addStretch()

        layout.addWidget(self.min_btn)
        layout.addWidget(self.max_btn)
        layout.addWidget(self.close_btn)

        self.setLayout(layout)

    # ==========================
    # تكبير / استعادة
    # ==========================

    def toggle_max_restore(self):

        if self.parent.isMaximized():
            self.parent.showNormal()
        else:
            self.parent.showMaximized()

    # ==========================
    # تحريك النافذة
    # ==========================

    def mousePressEvent(self, event):

        self.start = event.globalPosition().toPoint()

        self.pressing = True

    def mouseMoveEvent(self, event):

        if self.pressing:

            end = event.globalPosition().toPoint()

            movement = end - self.start

            self.parent.move(
                self.parent.pos() + movement
            )

            self.start = end

    def mouseReleaseEvent(self, event):

        self.pressing = False