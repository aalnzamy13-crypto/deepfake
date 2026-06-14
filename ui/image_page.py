# ui/image_page.py

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QSizePolicy
)

from PySide6.QtGui import QPixmap

from PySide6.QtCore import Qt

from utils.image_detector import detect_image


# ==========================================
# بطاقة معلومات
# ==========================================

class InfoCard(QFrame):

    def __init__(self, title, value="--"):
        super().__init__()

        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        self.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 18px;
                padding: 15px;
            }
        """)

        layout = QVBoxLayout()

        layout.setSpacing(8)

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
            font-size: 22px;
            color: white;
            font-weight: bold;
        """)

        layout.addWidget(self.title_label)

        layout.addWidget(self.value_label)

        self.setLayout(layout)

    def set_value(self, value):

        self.value_label.setText(value)


# ==========================================
# الصفحة الرئيسية
# ==========================================

class ImagePage(QWidget):

    def __init__(self):
        super().__init__()

        self.current_pixmap = None

        # ==================================
        # التخطيط الرئيسي
        # ==================================

        main_layout = QVBoxLayout()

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

        result_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        result_box.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        result_layout = QVBoxLayout()

        result_layout.setSpacing(20)

        result_title = QLabel("نتيجة الفحص")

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
            padding: 10px;
        """)

        result_layout.addWidget(result_title)

        result_layout.addWidget(self.result_label)

        result_layout.addWidget(self.confidence_label)

        result_layout.addStretch()

        result_box.setLayout(result_layout)

        # ==================================
        # صندوق الصورة
        # ==================================

        image_box = QFrame()

        image_box.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 20px;
            }
        """)

        image_box.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        image_layout = QVBoxLayout()

        image_layout.setSpacing(15)

        image_title = QLabel("معاينة الصورة")

        image_title.setAlignment(
            Qt.AlignRight
        )

        image_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
        """)

        self.image_label = QLabel(
            "لا توجد صورة"
        )

        self.image_label.setAlignment(
            Qt.AlignCenter
        )

        self.image_label.setMinimumSize(
            300,
            300
        )

        self.image_label.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        self.image_label.setStyleSheet("""
            background-color: #111111;
            border: 2px dashed #3b82f6;
            border-radius: 15px;
            color: #aaaaaa;
            font-size: 18px;
        """)

        self.upload_btn = QPushButton(
            "رفع صورة"
        )

        self.upload_btn.setMinimumHeight(50)

        self.upload_btn.setStyleSheet("""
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

        self.upload_btn.clicked.connect(
            self.open_image
        )

        image_layout.addWidget(image_title)

        image_layout.addWidget(
            self.image_label,
            1
        )

        image_layout.addWidget(
            self.upload_btn
        )

        image_box.setLayout(image_layout)

        # ==================================
        # توزيع الجزء العلوي
        # ==================================

        top_layout.addWidget(
            result_box,
            1
        )

        top_layout.addWidget(
            image_box,
            1
        )

        # ==================================
        # الجزء السفلي
        # ==================================

        bottom_layout = QHBoxLayout()

        bottom_layout.setSpacing(20)

        self.error_card = InfoCard(
            "معدل الخطأ",
            "--"
        )

        self.time_card = InfoCard(
            "زمن الاستجابة",
            "--"
        )

        self.accuracy_card = InfoCard(
            "دقة الكشف",
            "--"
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
            top_layout,
            5
        )

        main_layout.addLayout(
            bottom_layout,
            1
        )

        self.setLayout(main_layout)

    # ==========================================
    # تحديث الصورة
    # ==========================================

    def update_image(self):

        if self.current_pixmap:

            scaled = self.current_pixmap.scaled(
                self.image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            self.image_label.setPixmap(
                scaled
            )

    # ==========================================
    # تغيير حجم النافذة
    # ==========================================

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.update_image()

    # ==========================================
    # فتح صورة
    # ==========================================

    def open_image(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختر صورة",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )

        if not file_path:
            return

        # ==================================
        # عرض الصورة
        # ==================================

        self.current_pixmap = QPixmap(
            file_path
        )

        self.update_image()

        # ==================================
        # تحليل الصورة
        # ==================================

        result = detect_image(file_path)

        if result.get("label") == "خطأ":

            self.result_label.setText(
                "خطأ"
            )

            self.confidence_label.setText(
                f"التفاصيل: {result.get('error', 'غير معروف')}"
            )

            return

        label = result["label"]

        confidence = result["confidence"]

        response_time = result["response_time"]

        error_rate = result["error_rate"]

        accuracy = result["accuracy"]

        # ==================================
        # تحديث النتيجة
        # ==================================

        self.result_label.setText(label)

        self.confidence_label.setText(
            f"نسبة الثقة: {confidence:.2f}%"
        )

        # ==================================
        # الألوان
        # ==================================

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

        # ==================================
        # تحديث البطاقات
        # ==================================

        self.error_card.set_value(
            f"{error_rate:.2f}%"
        )

        self.time_card.set_value(
            f"{response_time:.3f} ث"
        )

        self.accuracy_card.set_value(
            f"{accuracy:.2f}%"
        )