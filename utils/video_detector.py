import time
import torch
import torch.nn as nn
import torchvision.models as models
import cv2

from PIL import Image
from torchvision import transforms


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==========================================
# مودل الفيديو
# ==========================================

class DeepFakeVideoModel(nn.Module):

    def __init__(self):
        super().__init__()

        resnet = models.resnet50(
            weights=None
        )

        self.cnn = nn.Sequential(
            *list(resnet.children())[:-1]
        )

        self.lstm = nn.LSTM(
            input_size=2048,
            hidden_size=256,
            num_layers=2,
            batch_first=True,
            bidirectional=True
        )

        self.classifier = nn.Sequential(
            nn.Linear(512, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 2)
        )

    def forward(self, x):

        batch_size, seq_len, c, h, w = x.size()

        x = x.view(
            batch_size * seq_len,
            c,
            h,
            w
        )

        features = self.cnn(x)

        features = features.view(
            batch_size,
            seq_len,
            -1
        )

        lstm_out, _ = self.lstm(features)

        output = lstm_out[:, -1, :]

        return self.classifier(output)


# ==========================================
# تحميل المودل
# ==========================================

model = DeepFakeVideoModel().to(device)

state_dict = torch.load(
    "models/video_model.pth",
    map_location=device
)

model.load_state_dict(state_dict)

model.eval()


# ==========================================
# التحويلات
# ==========================================

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])


# ==========================================
# استخراج الفريمات
# ==========================================

def extract_frames(
    video_path,
    num_frames=10
):

    cap = cv2.VideoCapture(video_path)

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    frames = []

    step = max(
        total_frames // num_frames,
        1
    )

    for i in range(
        0,
        total_frames,
        step
    ):

        if len(frames) >= num_frames:
            break

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            i
        )

        ret, frame = cap.read()

        if ret:

            frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(frame)

            image = transform(image)

            frames.append(image)

    cap.release()

    return torch.stack(frames)


# ==========================================
# التحليل
# ==========================================

def detect_video(video_path):

    try:

        start_time = time.time()

        frames = extract_frames(video_path)

        frames = frames.unsqueeze(0).to(device)

        with torch.inference_mode():

            output = model(frames)

            probs = torch.softmax(
                output,
                dim=1
            )

            confidence = probs.max().item() * 100

            pred = output.argmax(1).item()

        label = "مزيف" if pred == 1 else "حقيقي"

        response_time = (
            time.time() - start_time
        )

        accuracy = confidence

        error_rate = 100 - confidence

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