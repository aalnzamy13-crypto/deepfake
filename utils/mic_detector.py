import time
import torch
import librosa
import tempfile
import sounddevice as sd
import soundfile as sf

from transformers import (
    AutoModelForAudioClassification,
    AutoFeatureExtractor
)


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==========================================
# تحميل المودل
# ==========================================

model = AutoModelForAudioClassification.from_pretrained(
    "models/audio_model"
).to(device)

feature_extractor = AutoFeatureExtractor.from_pretrained(
    "models/audio_model"
)

model.eval()


# ==========================================
# إعدادات التسجيل
# ==========================================

SAMPLE_RATE = 16000

DURATION = 5


# ==========================================
# تسجيل
# ==========================================

def record_audio():

    recording = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        blocking=True
    )

    return recording


# ==========================================
# التحليل
# ==========================================

def detect_mic():

    try:

        start_time = time.time()

        # ==================================
        # تسجيل
        # ==================================

        recording = record_audio()

        # ==================================
        # رفع الصوت
        # ==================================

        recording = recording / max(
            abs(recording.max()),
            abs(recording.min()),
            1e-6
        )

        # ==================================
        # حفظ مؤقت
        # ==================================

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        )

        sf.write(
            temp_file.name,
            recording,
            SAMPLE_RATE
        )

        # ==================================
        # تحميل
        # ==================================

        waveform, sample_rate = librosa.load(
            temp_file.name,
            sr=16000,
            mono=True
        )

        # ==================================
        # الخصائص
        # ==================================

        inputs = feature_extractor(
            waveform,
            sampling_rate=sample_rate,
            return_tensors="pt"
        )

        inputs = {
            k: v.to(device)
            for k, v in inputs.items()
        }

        # ==================================
        # التنبؤ
        # ==================================

        with torch.inference_mode():

            outputs = model(**inputs)

            probs = torch.softmax(
                outputs.logits,
                dim=1
            )

            pred = outputs.logits.argmax(
                dim=1
            ).item()

        # ==================================
        # النتيجة
        # ==================================

        confidence = probs.max().item() * 100

        label = (
            "حقيقي"
            if pred == 0
            else "مزيف"
        )

        response_time = (
            time.time() - start_time
        )

        accuracy = confidence

        error_rate = 100 - confidence

        print(
            f"[MIC] "
            f"{label} "
            f"{confidence:.2f}%"
        )

        # ==================================
        # حذف المؤقت
        # ==================================

        try:
            temp_file.close()
        except:
            pass

        # ==================================
        # إعادة البيانات
        # ==================================

        return {

            "label": label,

            "confidence": confidence,

            "response_time": response_time,

            "accuracy": accuracy,

            "error_rate": error_rate
        }

    except Exception as e:

        print(
            "[MIC ERROR]",
            e
        )

        return {

            "label": "خطأ",

            "confidence": 0,

            "response_time": 0,

            "accuracy": 0,

            "error_rate": 0
        }