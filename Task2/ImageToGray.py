import sys
import os
from PIL import Image
 
def ImageToGray(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    width, height = img.size
    gray_img = Image.new("L", (width, height))
    src_pixels = img.load()
    dst_pixels = gray_img.load()
 
    for y in range(height):
        for x in range(width):
            r, g, b = src_pixels[x, y]
            gray_value = int(0.299 * r + 0.587 * g + 0.114 * b)
            gray_value = max(0, min(255, gray_value))
            dst_pixels[x, y] = gray_value
    return gray_img
 
def main():
    if len(sys.argv) < 2:
        image_path = input("Enter path to image: ").strip().strip('"')
    else:
        image_path = sys.argv[1]
 
    if not os.path.isfile(image_path):
        print(f"Error: No such file: {image_path}")
        sys.exit(1)
 
    img = Image.open(image_path)
    gray_img = ImageToGray(img)
    base, ext = os.path.splitext(image_path)
    output_path = f"{base}_gray{ext}"
    gray_img.save(output_path)
    print(f"Grayscale image saved to: {output_path}")
 
if __name__ == "__main__":
    main()