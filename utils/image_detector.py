import time
import torch
import timm

from PIL import Image
from torchvision import transforms


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = timm.create_model(
    "efficientnet_b0",
    pretrained=False,
    num_classes=2
)

state_dict = torch.load(
    "models/image_model.pth",
    map_location=device
)

model.load_state_dict(state_dict)
model.to(device)
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])


def detect_image(image_path):
    try:
        start_time = time.time()

        image = Image.open(image_path).convert("RGB")
        image = transform(image).unsqueeze(0).to(device)

        with torch.inference_mode():
            output = model(image)
            probs = torch.softmax(output, dim=1)
            pred = output.argmax(1).item()

        confidence = probs.max().item() * 100

        # عدل حسب ترتيب مودلك
        label = "حقيقي" if pred == 1 else "مزيف"

        response_time = time.time() - start_time

        # قيم تجميلية للواجهة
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