import torch
import timm
import mss

from PIL import Image
from torchvision import transforms


device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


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


def capture_screen():

    with mss.mss() as sct:

        monitor = sct.monitors[1]

        screenshot = sct.grab(monitor)

        image = Image.frombytes(
            "RGB",
            screenshot.size,
            screenshot.rgb
        )

        return image


def detect_screen():

    try:
        screenshot = capture_screen()

        image = transform(
            screenshot
        ).unsqueeze(0).to(device)

        with torch.no_grad():

            output = model(image)

            probs = torch.softmax(
                output,
                dim=1
            )

            confidence = probs.max().item() * 100

            pred = output.argmax(1).item()

        # عكس التصنيف
        label = "Real" if pred == 1 else "Fake"

        return f"{label} - {confidence:.2f}%"

    except Exception as e:
        return f"خطأ: {e}"