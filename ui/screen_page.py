# ui/screen_page.py

import cv2
import mss
import time
import torch
import numpy as np

from collections import deque

from PIL import Image

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QFrame,
    QDialog
)

from PySide6.QtCore import (
    Qt,
    QTimer
)

from utils.video_detector import (
    model,
    transform,
    device
)


# ==========================================
# النافذة العائمة
# ==========================================

class LiveScreenWindow(QDialog):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "فحص مباشر"
        )

        self.resize(280, 190)

        self.setWindowFlags(
            Qt.WindowStaysOnTopHint |
            Qt.CustomizeWindowHint |
            Qt.WindowCloseButtonHint
        )

        self.setStyleSheet("""
            QDialog{
                background-color: #121212;
                border: 2px solid #3b82f6;
                border-radius: 15px;
            }

            QLabel{
                color: white;
                font-family: Arial;
            }
        """)

        # ==================================
        # Buffer الفريمات
        # ==================================

        self.frames_buffer = deque(
            maxlen=10
        )

        self.collecting = False

        # ==================================
        # التخطيط
        # ==================================

        main_layout = QVBoxLayout()

        main_layout.setContentsMargins(
            20,
            20,
            20,
            20
        )

        main_layout.setSpacing(15)

        # ==================================
        # العنوان
        # ==================================

        title = QLabel(
            "فحص مباشر"
        )

        title.setAlignment(
            Qt.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #d6d6d6;
        """)

        # ==================================
        # النتيجة
        # ==================================

        self.result_label = QLabel(
            "بانتظار شخص..."
        )

        self.result_label.setAlignment(
            Qt.AlignCenter
        )

        self.result_label.setStyleSheet("""
            font-size: 30px;
            font-weight: bold;
            color: white;
        """)

        # ==================================
        # معلومات إضافية
        # ==================================

        self.info_label = QLabel(
            "لا يوجد تحليل"
        )

        self.info_label.setAlignment(
            Qt.AlignCenter
        )

        self.info_label.setStyleSheet("""
            font-size: 15px;
            color: #aaaaaa;
        """)

        # ==================================
        # زر الإيقاف
        # ==================================

        self.stop_btn = QPushButton(
            "إيقاف"
        )

        self.stop_btn.setFixedHeight(45)

        self.stop_btn.setStyleSheet("""
            QPushButton{
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
            }

            QPushButton:hover{
                background-color: #dc2626;
            }
        """)

        self.stop_btn.clicked.connect(
            self.stop_scan
        )

        # ==================================
        # الإضافة
        # ==================================

        main_layout.addWidget(title)

        main_layout.addStretch()

        main_layout.addWidget(
            self.result_label
        )

        main_layout.addWidget(
            self.info_label
        )

        main_layout.addStretch()

        main_layout.addWidget(
            self.stop_btn
        )

        self.setLayout(main_layout)

        # ==================================
        # المؤقت
        # ==================================

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.scan_screen
        )

    # ==========================================
    # بدء الفحص
    # ==========================================

    def start_scan(self):

        self.timer.start(300)

    # ==========================================
    # إيقاف الفحص
    # ==========================================

    def stop_scan(self):

        self.timer.stop()

        self.close()

    # ==========================================
    # التقاط الشاشة
    # ==========================================

    def capture_screen(self):

        with mss.mss() as sct:

            monitor = sct.monitors[1]

            screenshot = sct.grab(
                monitor
            )

            img = np.array(screenshot)

            img = cv2.cvtColor(
                img,
                cv2.COLOR_BGRA2BGR
            )

            return img

    # ==========================================
    # تحليل الفريمات
    # ==========================================

    def analyze_frames(self):

        try:

            start = time.time()

            frames = []

            for frame in self.frames_buffer:

                tensor = transform(frame)

                frames.append(tensor)

            frames = torch.stack(
                frames
            )

            frames = frames.unsqueeze(0).to(device)

            with torch.inference_mode():

                output = model(frames)

                probs = torch.softmax(
                    output,
                    dim=1
                )

                confidence = (
                    probs.max().item() * 100
                )

                pred = output.argmax(
                    1
                ).item()

            # ==================================
            # التصنيف
            # ==================================

            label = (
                "حقيقي"
                if pred == 1
                else "مزيف"
            )

            print(
                f"[LIVE VIDEO] "
                f"{label} "
                f"{confidence:.2f}%"
            )

            print(
                "Probabilities:",
                probs
            )

            # ==================================
            # اللون
            # ==================================

            if label == "حقيقي":

                color = "#22c55e"

            else:

                color = "#ef4444"

            # ==================================
            # تحديث النتيجة
            # ==================================

            self.result_label.setText(
                label
            )

            self.result_label.setStyleSheet(f"""
                font-size: 34px;
                font-weight: bold;
                color: {color};
            """)

            elapsed = (
                time.time() - start
            )

            self.info_label.setText(
                f"الثقة: "
                f"{confidence:.1f}%\n"
                f"الزمن: "
                f"{elapsed:.2f}ث"
            )

        except Exception as e:

            print(
                "[ANALYZE ERROR]",
                e
            )

            self.result_label.setText(
                "خطأ"
            )

    # ==========================================
    # الفحص المباشر
    # ==========================================

    def scan_screen(self):

        try:

            # ==================================
            # التقاط الشاشة
            # ==================================

            frame = self.capture_screen()

            h, w, _ = frame.shape

            # ==================================
            # كشف الوجه الحقيقي
            # ==================================

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades +
                "haarcascade_frontalface_default.xml"
            )

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(120, 120)
            )

            # ==================================
            # لا يوجد وجه
            # ==================================

            if len(faces) == 0:

                self.frames_buffer.clear()

                self.result_label.setText(
                    "لا يوجد وجه"
                )

                self.result_label.setStyleSheet("""
                    font-size: 26px;
                    font-weight: bold;
                    color: #aaaaaa;
                """)

                self.info_label.setText(
                    "بانتظار شخص..."
                )

                return

            # ==================================
            # أكبر وجه
            # ==================================

            largest_face = max(
                faces,
                key=lambda rect: rect[2] * rect[3]
            )

            x, y, w_face, h_face = largest_face

            # ==================================
            # توسيع المنطقة
            # ==================================

            margin = 0.7

            mx = int(w_face * margin)

            my = int(h_face * margin)

            x1 = max(0, x - mx)

            y1 = max(0, y - my)

            x2 = min(w, x + w_face + mx)

            y2 = min(h, y + h_face + my)

            crop = frame[
                y1:y2,
                x1:x2
            ]

            # ==================================
            # تحويل RGB
            # ==================================

            rgb = cv2.cvtColor(
                crop,
                cv2.COLOR_BGR2RGB
            )

            pil_image = Image.fromarray(
                rgb
            )

            # ==================================
            # إضافة الفريم
            # ==================================

            self.frames_buffer.append(
                pil_image
            )

            current = len(
                self.frames_buffer
            )

            self.info_label.setText(
                f"جمع الفريمات: "
                f"{current}/10"
            )

            # ==================================
            # انتظار الاكتمال
            # ==================================

            if current < 10:
                return

            # ==================================
            # التحليل
            # ==================================

            self.analyze_frames()

            # ==================================
            # إعادة التجميع
            # ==================================

            self.frames_buffer.clear()

        except Exception as e:

            print(
                "[LIVE ERROR]",
                e
            )

            self.result_label.setText(
                "خطأ"
            )


# ==========================================
# صفحة سطح المكتب
# ==========================================

class ScreenPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        layout.setContentsMargins(
            40,
            40,
            40,
            40
        )

        layout.setSpacing(25)

        # ==================================
        # العنوان
        # ==================================

        title = QLabel(
            "فحص سطح المكتب المباشر"
        )

        title.setAlignment(
            Qt.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 34px;
            font-weight: bold;
            color: white;
        """)

        # ==================================
        # الوصف
        # ==================================

        description = QLabel("""
يقوم النظام بجمع
عدة فريمات للوجه
ثم تحليلها باستخدام
مودل الفيديو لكشف التزييف.
        """)

        description.setAlignment(
            Qt.AlignCenter
        )

        description.setStyleSheet("""
            font-size: 18px;
            color: #cccccc;
            line-height: 30px;
        """)

        # ==================================
        # زر التشغيل
        # ==================================

        self.start_btn = QPushButton(
            "تشغيل الفحص المباشر"
        )

        self.start_btn.setFixedHeight(60)

        self.start_btn.setStyleSheet("""
            QPushButton{
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 15px;
                font-size: 20px;
                font-weight: bold;
            }

            QPushButton:hover{
                background-color: #3b82f6;
            }
        """)

        self.start_btn.clicked.connect(
            self.open_live_window
        )

        # ==================================
        # البطاقة
        # ==================================

        card = QFrame()

        card.setStyleSheet("""
            QFrame{
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 40px;
            }
        """)

        card_layout = QVBoxLayout()

        card_layout.setSpacing(25)

        card_layout.addWidget(title)

        card_layout.addWidget(description)

        card_layout.addWidget(
            self.start_btn
        )

        card.setLayout(card_layout)

        # ==================================
        # الإضافة
        # ==================================

        layout.addStretch()

        layout.addWidget(card)

        layout.addStretch()

        self.setLayout(layout)

    # ==========================================
    # فتح النافذة
    # ==========================================

    def open_live_window(self):

        self.live_window = LiveScreenWindow()

        self.live_window.show()

        self.live_window.start_scan()