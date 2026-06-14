from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QProgressBar,
    QSizePolicy,
    QScrollArea
)
from PySide6.QtCore import Qt


class HomePage(QWidget):

    def __init__(self):
        super().__init__()

        # ==================================
        # Scroll Area (للتجاوب مع الشاشة)
        # ==================================
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")

        container = QWidget()
        scroll.setWidget(container)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(40)

        # ==================================
        # الجزء العلوي
        # ==================================
        top_layout = QHBoxLayout()
        top_layout.setSpacing(60)

        # 1. قسم النصوص (سيظهر على اليمين تلقائياً بفضل الـ RTL)
        text_side = QVBoxLayout()
        text_side.setSpacing(20)

        title = QLabel("نظام كشف التزييف العميق")
        title.setWordWrap(True)
        title.setStyleSheet("""
            font-size: 38px;
            font-weight: bold;
            color: white;
        """)

        description = QLabel("""
نظام ذكاء اصطناعي متقدم لكشف التزييف العميق (DeepFake).

يقوم المشروع بتحليل الوسائط المختلفة وتشمل:
• الصور
• الفيديو
• المقاطع الصوتية
• البث المباشر (سطح المكتب)
• تسجيلات الميكروفون الحية

يعتمد النظام على تقنيات التعلم العميق الحديثة والشبكات العصبية لضمان دقة عالية في اكتشاف التزييف.
        """)
        description.setWordWrap(True)
        description.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        description.setStyleSheet("""
            font-size: 18px;
            color: #d0d0d0;
            line-height: 30px;
        """)

        text_side.addWidget(title)
        text_side.addWidget(description)
        text_side.addStretch()

        # 2. قسم الإحصائيات (سيظهر على اليسار تلقائياً)
        stats_side = QVBoxLayout()
        stats_side.setSpacing(15)

        stats_title = QLabel("دقة النماذج المستخدمة")
        stats_title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: white;
        """)
        stats_side.addWidget(stats_title)

        def create_bar(title_text, value):
            container = QVBoxLayout()
            container.setSpacing(5)

            label = QLabel(title_text)
            label.setStyleSheet("font-size: 16px; color: white;")

            bar = QProgressBar()
            bar.setValue(value)
            bar.setFixedHeight(24)
            # إجبار البار ليكون من اليسار لليمين حتى لو التطبيق RTL
            bar.setLayoutDirection(Qt.LeftToRight) 
            bar.setStyleSheet("""
                QProgressBar {
                    background-color: #1e1e1e;
                    border-radius: 10px;
                    text-align: center;
                    color: white;
                    font-weight: bold;
                    font-size: 14px;
                }
                QProgressBar::chunk {
                    background-color: #3b82f6;
                    border-radius: 10px;
                }
            """)

            container.addWidget(label)
            container.addWidget(bar)
            return container

        stats_side.addLayout(create_bar("دقة مودل الصور (EfficientNet)", 94))
        stats_side.addLayout(create_bar("دقة مودل الفيديو (ResNet + LSTM)", 91))
        stats_side.addLayout(create_bar("دقة مودل الصوت (Wav2Vec2)", 89))
        stats_side.addStretch()

        # إضافة الأقسام للشريط العلوي
        # أضفنا النص أولاً (ليكون باليمين) ثم الإحصائيات (لتكون باليسار)
        top_layout.addLayout(text_side, 3) 
        top_layout.addLayout(stats_side, 2)

        # ==================================
        # البطاقة السفلية
        # ==================================
        bottom_card = QFrame()
        bottom_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        bottom_card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 20px;
                padding: 30px;
            }
        """)

        bottom_layout = QVBoxLayout()
        bottom_layout.setSpacing(15)

        bottom_title = QLabel("معلومات تقنية")
        bottom_title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: white;
        """)

        bottom_text = QLabel("""
• تم بناء النظام باستخدام مكاتب بايثون المتقدمة: PyTorch, Transformers, و OpenCV.
• تتم معالجة الفيديو عن طريق استخراج الإطارات وتحليلها تسلسلياً باستخدام تقنية LSTM.
• تتم معالجة الصوت بتحويله إلى ميزات طيفية وتحليلها باستخدام نماذج اللغة الصوتية.
• يدعم البرنامج الفحص المباشر (Real-Time) لالتقاط التزييف أثناء الاجتماعات.
        """)
        bottom_text.setWordWrap(True)
        bottom_text.setStyleSheet("""
            font-size: 16px;
            color: #d0d0d0;
            line-height: 28px;
        """)

        bottom_layout.addWidget(bottom_title)
        bottom_layout.addWidget(bottom_text)
        bottom_card.setLayout(bottom_layout)

        # ==================================
        # إضافة الكل للنافذة
        # ==================================
        main_layout.addLayout(top_layout)
        main_layout.addWidget(bottom_card)

        final_layout = QVBoxLayout()
        final_layout.setContentsMargins(0, 0, 0, 0)
        final_layout.addWidget(scroll)
        self.setLayout(final_layout)