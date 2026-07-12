import sys
import os
from PIL import Image
import pytesseract
 
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
def extract_text(image_path: str) -> str:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"No such file: {image_path}")
 
    image = Image.open(image_path)
    image = image.convert("L")
    text = pytesseract.image_to_string(image)
    return text.strip()
def main():
    if len(sys.argv) < 2:
        image_path = input("Enter path to image: ").strip().strip('"')
    else:
        image_path = sys.argv[1]
 
    try:
        text = extract_text(image_path)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
 
    print("\n--- Extracted Text ---\n")
    print(text if text else "(No text found)")
 
if __name__ == "__main__":
    main()