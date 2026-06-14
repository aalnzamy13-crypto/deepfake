# ui/mic_page.py

import time
import threading

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QSizePolicy,
    QScrollArea
)

from PySide6.QtCore import (
    Qt,
    QTimer
)

from utils.mic_detector import (
    detect_mic
)


# ==========================================
# بطاقة المعلومات
# ==========================================

class InfoCard(QFrame):

    def __init__(self, title, value="--"):
        super().__init__()

        self.setFixedHeight(160)

        self.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 18px;
                padding: 15px;
            }
        """)

        layout = QVBoxLayout()

        layout.setSpacing(10)

        self.title_label = QLabel(title)

        self.title_label.setAlignment(
            Qt.AlignCenter
        )

        self.title_label.setStyleSheet("""
            font-size: 16px;
            color: #bdbdbd;
            font-weight: bold;
        """)

        self.value_label = QLabel(value)

        self.value_label.setAlignment(
            Qt.AlignCenter
        )

        self.value_label.setWordWrap(True)

        self.value_label.setStyleSheet("""
            font-size: 20px;
            color: white;
            font-weight: bold;
        """)

        layout.addWidget(self.title_label)

        layout.addWidget(self.value_label)

        layout.addStretch()

        self.setLayout(layout)

    def set_value(self, value):

        self.value_label.setText(value)


# ==========================================
# صفحة المايك
# ==========================================

class MicPage(QWidget):

    def __init__(self):
        super().__init__()

        self.running = False

        # ==================================
        # Scroll Area
        # ==================================

        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setStyleSheet("""
            border: none;
        """)

        container = QWidget()

        scroll.setWidget(container)

        # ==================================
        # التخطيط الرئيسي
        # ==================================

        main_layout = QVBoxLayout(container)

        main_layout.setContentsMargins(
            25,
            25,
            25,
            25
        )

        main_layout.setSpacing(25)

        # ==================================
        # الجزء العلوي
        # ==================================

        top_layout = QHBoxLayout()

        top_layout.setSpacing(25)

        # ==================================
        # صندوق النتيجة
        # ==================================

        result_box = QFrame()

        result_box.setMinimumWidth(350)

        result_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        result_layout = QVBoxLayout()

        result_title = QLabel(
            "نتيجة فحص الميكروفون"
        )

        result_title.setAlignment(
            Qt.AlignRight
        )

        result_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)

        self.result_label = QLabel(
            "متوقف"
        )

        self.result_label.setAlignment(
            Qt.AlignCenter
        )

        self.result_label.setMinimumHeight(120)

        self.result_label.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #3b82f6;
            background-color: #111111;
            border-radius: 15px;
            padding: 25px;
        """)

        self.confidence_label = QLabel(
            "الثقة: --"
        )

        self.confidence_label.setAlignment(
            Qt.AlignCenter
        )

        self.confidence_label.setStyleSheet("""
            font-size: 20px;
            color: #d6d6d6;
        """)

        result_layout.addWidget(result_title)

        result_layout.addSpacing(20)

        result_layout.addWidget(self.result_label)

        result_layout.addWidget(self.confidence_label)

        result_layout.addStretch()

        result_box.setLayout(result_layout)

        # ==================================
        # صندوق الميكروفون
        # ==================================

        mic_box = QFrame()

        mic_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        mic_layout = QVBoxLayout()

        mic_layout.setSpacing(20)

        mic_title = QLabel(
            "الاستماع المباشر"
        )

        mic_title.setAlignment(
            Qt.AlignRight
        )

        mic_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)

        # ==================================
        # الحالة
        # ==================================

        self.status_label = QLabel(
            "الميكروفون متوقف"
        )

        self.status_label.setAlignment(
            Qt.AlignCenter
        )

        self.status_label.setMinimumHeight(120)

        self.status_label.setStyleSheet("""
            background-color: #111111;
            border-radius: 15px;
            color: #cccccc;
            font-size: 22px;
            padding: 20px;
        """)

        # ==================================
        # مؤشر الاستماع
        # ==================================

        self.listen_label = QLabel(
            "●"
        )

        self.listen_label.setAlignment(
            Qt.AlignCenter
        )

        self.listen_label.setStyleSheet("""
            font-size: 60px;
            color: #444444;
        """)

        # ==================================
        # زر التشغيل
        # ==================================

        self.toggle_btn = QPushButton(
            "بدء الاستماع"
        )

        self.toggle_btn.setFixedHeight(55)

        self.toggle_btn.setStyleSheet("""
            QPushButton{
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 18px;
                font-weight: bold;
            }

            QPushButton:hover{
                background-color: #3b82f6;
            }
        """)

        self.toggle_btn.clicked.connect(
            self.toggle_listening
        )

        # ==================================
        # الإضافة
        # ==================================

        mic_layout.addWidget(mic_title)

        mic_layout.addWidget(
            self.status_label
        )

        mic_layout.addWidget(
            self.listen_label
        )

        mic_layout.addWidget(
            self.toggle_btn
        )

        mic_box.setLayout(mic_layout)

        # ==================================
        # توزيع الجزء العلوي
        # ==================================

        top_layout.addWidget(
            result_box,
            1,
            Qt.AlignTop
        )

        top_layout.addWidget(
            mic_box,
            2,
            Qt.AlignTop
        )

        # ==================================
        # الجزء السفلي
        # ==================================

        bottom_layout = QHBoxLayout()

        bottom_layout.setSpacing(20)

        self.error_card = InfoCard(
            "معدل الخطأ"
        )

        self.time_card = InfoCard(
            "زمن الاستجابة"
        )

        self.accuracy_card = InfoCard(
            "دقة الكشف"
        )

        bottom_layout.addWidget(
            self.error_card
        )

        bottom_layout.addWidget(
            self.time_card
        )

        bottom_layout.addWidget(
            self.accuracy_card
        )

        # ==================================
        # إضافة التخطيطات
        # ==================================

        main_layout.addLayout(top_layout)

        main_layout.addLayout(bottom_layout)

        main_layout.addSpacing(40)

        # ==================================
        # التخطيط النهائي
        # ==================================

        final_layout = QVBoxLayout()

        final_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        final_layout.addWidget(scroll)

        self.setLayout(final_layout)

        # ==================================
        # المؤقت
        # ==================================

        self.animation_timer = QTimer()

        self.animation_timer.timeout.connect(
            self.animate_indicator
        )

        self.animation_state = False

    # ==========================================
    # تشغيل / إيقاف
    # ==========================================

    def toggle_listening(self):

        if not self.running:

            self.running = True

            self.toggle_btn.setText(
                "إيقاف الاستماع"
            )

            self.status_label.setText(
                "يستمع الآن..."
            )

            self.animation_timer.start(
                500
            )

            threading.Thread(
                target=self.listen_loop,
                daemon=True
            ).start()

        else:

            self.running = False

            self.toggle_btn.setText(
                "بدء الاستماع"
            )

            self.status_label.setText(
                "الميكروفون متوقف"
            )

            self.listen_label.setStyleSheet("""
                font-size: 60px;
                color: #444444;
            """)

            self.animation_timer.stop()

    # ==========================================
    # الحركة
    # ==========================================

    def animate_indicator(self):

        if self.animation_state:

            self.listen_label.setStyleSheet("""
                font-size: 60px;
                color: #ef4444;
            """)

        else:

            self.listen_label.setStyleSheet("""
                font-size: 60px;
                color: #991b1b;
            """)

        self.animation_state = (
            not self.animation_state
        )

    # ==========================================
    # الاستماع المستمر
    # ==========================================

    def listen_loop(self):

        while self.running:

            try:

                start = time.time()

                result = detect_mic()

                if not isinstance(result, dict):

                    continue

                label = result["label"]

                confidence = result[
                    "confidence"
                ]

                error_rate = result[
                    "error_rate"
                ]

                accuracy = result[
                    "accuracy"
                ]

                response_time = (
                    time.time() - start
                )

                # ==================================
                # اللون
                # ==================================

                if label == "حقيقي":

                    color = "#22c55e"

                else:

                    color = "#ef4444"

                # ==================================
                # النتيجة
                # ==================================

                self.result_label.setText(
                    label
                )

                self.result_label.setStyleSheet(f"""
                    font-size: 32px;
                    font-weight: bold;
                    color: {color};
                    background-color: #111111;
                    border-radius: 15px;
                    padding: 25px;
                """)

                self.confidence_label.setText(
                    f"الثقة: "
                    f"{confidence:.1f}%"
                )

                self.error_card.set_value(
                    f"{error_rate:.2f}%"
                )

                self.time_card.set_value(
                    f"{response_time:.2f} ث"
                )

                self.accuracy_card.set_value(
                    f"{accuracy:.2f}%"
                )

            except Exception as e:

                print(
                    "[MIC ERROR]",
                    e
                )

                self.result_label.setText(
                    "خطأ"
                )