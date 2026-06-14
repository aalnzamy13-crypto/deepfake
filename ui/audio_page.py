# ui/audio_page.py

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

from utils.audio_detector import detect_audio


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
# صفحة الصوت
# ==========================================

class AudioPage(QWidget):

    def __init__(self):
        super().__init__()

        self.audio_path = None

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
            "نتيجة تحليل الصوت"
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
        # صندوق الصوت
        # ==================================

        audio_box = QFrame()

        audio_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        audio_layout = QVBoxLayout()

        audio_layout.setSpacing(20)

        audio_title = QLabel(
            "مشغل الصوت"
        )

        audio_title.setAlignment(
            Qt.AlignRight
        )

        audio_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)

        # ==================================
        # اسم الملف
        # ==================================

        self.audio_name = QLabel(
            "لا يوجد ملف صوت"
        )

        self.audio_name.setAlignment(
            Qt.AlignCenter
        )

        self.audio_name.setWordWrap(True)

        self.audio_name.setMinimumHeight(80)

        self.audio_name.setStyleSheet("""
            background-color: #111111;
            border-radius: 15px;
            color: #cccccc;
            font-size: 18px;
            padding: 20px;
        """)

        # ==================================
        # مشغل الصوت
        # ==================================

        self.media_player = QMediaPlayer()

        self.audio_output = QAudioOutput()

        self.media_player.setAudioOutput(
            self.audio_output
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
            "رفع صوت"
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
            self.open_audio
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
        # Wave Placeholder
        # ==================================

        self.wave_box = QLabel()

        self.wave_box.setFixedHeight(180)

        self.wave_box.setAlignment(
            Qt.AlignCenter
        )

        self.wave_box.setText(
            "Waveform Visualization"
        )

        self.wave_box.setStyleSheet("""
            background-color: #111111;
            border-radius: 15px;
            border: 2px dashed #3b82f6;
            color: #666666;
            font-size: 18px;
        """)

        # ==================================
        # إضافة العناصر
        # ==================================

        audio_layout.addWidget(audio_title)

        audio_layout.addWidget(self.audio_name)

        audio_layout.addWidget(self.wave_box)

        audio_layout.addWidget(
            self.position_slider
        )

        audio_layout.addLayout(
            controls_layout
        )

        audio_box.setLayout(audio_layout)

        # ==================================
        # توزيع الجزء العلوي
        # ==================================

        top_layout.addWidget(
            result_box,
            1,
            Qt.AlignTop
        )

        top_layout.addWidget(
            audio_box,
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

    # ==========================================
    # فتح الصوت
    # ==========================================

    def open_audio(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختر ملف صوت",
            "",
            "Audio (*.mp3 *.wav)"
        )

        if not file_path:
            return

        self.audio_path = file_path

        # ==================================
        # تشغيل الصوت
        # ==================================

        self.media_player.setSource(
            QUrl.fromLocalFile(file_path)
        )

        self.media_player.play()

        self.audio_name.setText(file_path)

        # ==================================
        # تحليل الصوت
        # ==================================

        result = detect_audio(file_path)

        if isinstance(result, str):

            self.result_label.setText(result)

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