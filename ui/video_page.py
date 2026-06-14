from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QSizePolicy,
    QSlider,
    QScrollArea
)

from PySide6.QtCore import (
    Qt,
    QUrl
)

from PySide6.QtMultimedia import (
    QMediaPlayer,
    QAudioOutput
)

from PySide6.QtMultimediaWidgets import (
    QVideoWidget
)

from utils.video_detector import detect_video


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
# صفحة الفيديو
# ==========================================

class VideoPage(QWidget):

    def __init__(self):
        super().__init__()

        self.video_path = None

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
            "نتيجة تحليل الفيديو"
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
            "لم يتم الفحص بعد"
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
            "نسبة الثقة: --"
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
        # صندوق الفيديو
        # ==================================

        video_box = QFrame()

        video_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        video_layout = QVBoxLayout()

        video_layout.setSpacing(15)

        video_title = QLabel(
            "معاينة الفيديو"
        )

        video_title.setAlignment(
            Qt.AlignRight
        )

        video_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)

        # ==================================
        # إطار الفيديو
        # ==================================

        self.video_container = QFrame()

        self.video_container.setFixedSize(
            800,
            450
        )

        self.video_container.setStyleSheet("""
            QFrame{
                background-color: black;
                border-radius: 15px;
            }
        """)

        self.video_widget = QVideoWidget()

        container_layout = QVBoxLayout()

        container_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        container_layout.addWidget(
            self.video_widget
        )

        self.video_container.setLayout(
            container_layout
        )

        # ==================================
        # مشغل الوسائط
        # ==================================

        self.media_player = QMediaPlayer()

        self.audio_output = QAudioOutput()

        self.media_player.setAudioOutput(
            self.audio_output
        )

        self.media_player.setVideoOutput(
            self.video_widget
        )

        # ==================================
        # شريط الوقت
        # ==================================

        self.position_slider = QSlider(
            Qt.Horizontal
        )

        self.position_slider.setFixedHeight(20)

        self.position_slider.sliderMoved.connect(
            self.set_position
        )

        self.media_player.positionChanged.connect(
            self.position_changed
        )

        self.media_player.durationChanged.connect(
            self.duration_changed
        )

        # ==================================
        # أزرار التحكم
        # ==================================

        controls_layout = QHBoxLayout()

        self.play_btn = QPushButton(
            "▶ تشغيل"
        )

        self.pause_btn = QPushButton(
            "⏸ إيقاف"
        )

        self.stop_btn = QPushButton(
            "⏹ إنهاء"
        )

        self.upload_btn = QPushButton(
            "رفع فيديو"
        )

        buttons = [
            self.play_btn,
            self.pause_btn,
            self.stop_btn,
            self.upload_btn
        ]

        for btn in buttons:

            btn.setFixedHeight(50)

            btn.setStyleSheet("""
                QPushButton{
                    background-color: #2563eb;
                    color: white;
                    border: none;
                    border-radius: 12px;
                    font-size: 16px;
                    font-weight: bold;
                }

                QPushButton:hover{
                    background-color: #3b82f6;
                }
            """)

        self.play_btn.clicked.connect(
            self.media_player.play
        )

        self.pause_btn.clicked.connect(
            self.media_player.pause
        )

        self.stop_btn.clicked.connect(
            self.media_player.stop
        )

        self.upload_btn.clicked.connect(
            self.open_video
        )

        controls_layout.addWidget(
            self.play_btn
        )

        controls_layout.addWidget(
            self.pause_btn
        )

        controls_layout.addWidget(
            self.stop_btn
        )

        controls_layout.addWidget(
            self.upload_btn
        )

        # ==================================
        # إضافة العناصر
        # ==================================

        video_layout.addWidget(video_title)

        video_layout.addWidget(
            self.video_container,
            alignment=Qt.AlignCenter
        )

        video_layout.addWidget(
            self.position_slider
        )

        video_layout.addLayout(
            controls_layout
        )

        video_box.setLayout(video_layout)

        # ==================================
        # توزيع الجزء العلوي
        # ==================================

        top_layout.addWidget(
        result_box,
        1,
        Qt.AlignTop
        )

        top_layout.addWidget(
        video_box,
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

        main_layout.addLayout(
            top_layout
        )

        main_layout.addLayout(
            bottom_layout
        )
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

    # ==========================================
    # فتح الفيديو
    # ==========================================

    def open_video(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختر فيديو",
            "",
            "Videos (*.mp4 *.avi *.mov)"
        )

        if not file_path:
            return

        self.video_path = file_path

        self.media_player.setSource(
            QUrl.fromLocalFile(file_path)
        )

        self.media_player.play()

        result = detect_video(file_path)

        if result.get("label") == "خطأ":

            self.result_label.setText("خطأ")

            self.confidence_label.setText(
                result.get("error", "")
            )

            return

        label = result["label"]

        confidence = result["confidence"]

        response_time = result["response_time"]

        error_rate = result["error_rate"]

        accuracy = result["accuracy"]

        self.result_label.setText(label)

        self.confidence_label.setText(
            f"نسبة الثقة: {confidence:.2f}%"
        )

        if label == "حقيقي":

            self.result_label.setStyleSheet("""
                font-size: 32px;
                font-weight: bold;
                color: #22c55e;
                background-color: #111111;
                border-radius: 15px;
                padding: 25px;
            """)

        else:

            self.result_label.setStyleSheet("""
                font-size: 32px;
                font-weight: bold;
                color: #ef4444;
                background-color: #111111;
                border-radius: 15px;
                padding: 25px;
            """)

        self.error_card.set_value(
            f"{error_rate:.2f}%"
        )

        self.time_card.set_value(
            f"{response_time:.3f} ث"
        )

        self.accuracy_card.set_value(
            f"{accuracy:.2f}%"
        )

    # ==========================================
    # تحديث الوقت
    # ==========================================

    def position_changed(self, position):

        self.position_slider.setValue(
            position
        )

    def duration_changed(self, duration):

        self.position_slider.setRange(
            0,
            duration
        )

    def set_position(self, position):

        self.media_player.setPosition(
            position
        )