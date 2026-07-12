import os
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

classes = [
    "Front",
    "MultiTires",
    "ocr",
    "side"
]

model = models.resnet18(weights=None)
model.fc = nn.Linear(model.fc.in_features, len(classes))

model.load_state_dict(torch.load("tire_classifier.pth", map_location=device))
model.to(device)
model.eval()

transform = transforms.Compose([
    transforms.Resize((128,128)),
    transforms.ToTensor()
])

test_folder = r"C:\Users\alnus\OneDrive\Desktop\Tasks\FinalTask\random"
print("="*50)

for file in os.listdir(test_folder):

    if file.lower().endswith((".jpg",".jpeg",".png",".bmp")):
        path = os.path.join(test_folder,file)
        image = Image.open(path).convert("RGB")
        image = transform(image).unsqueeze(0).to(device)
        with torch.no_grad():
            output = model(image)
            prediction = output.argmax(1).item()

        print(f"{file}  --->  {classes[prediction]}")