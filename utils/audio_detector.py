import time
import torch
import librosa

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
# تحميل الصوت
# ==========================================

def load_audio(audio_path):

    waveform, sample_rate = librosa.load(
        audio_path,
        sr=16000,
        mono=True
    )

    waveform = waveform / max(
        abs(waveform.max()),
        abs(waveform.min()),
        1e-6
    )

    return waveform, sample_rate


# ==========================================
# تحليل الصوت
# ==========================================

def detect_audio(audio_path):

    try:

        start_time = time.time()

        waveform, sample_rate = load_audio(
            audio_path
        )

        inputs = feature_extractor(
            waveform,
            sampling_rate=sample_rate,
            return_tensors="pt"
        )

        inputs = {
            k: v.to(device)
            for k, v in inputs.items()
        }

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

        # عدل حسب مودلك
        label = "حقيقي" if pred == 0 else "مزيف"

        response_time = (
            time.time() - start_time
        )

        accuracy = confidence

        error_rate = 100 - confidence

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

        return {

            "label": "خطأ",

            "confidence": 0,

            "response_time": 0,

            "accuracy": 0,

            "error_rate": 0,

            "error": str(e)
        }