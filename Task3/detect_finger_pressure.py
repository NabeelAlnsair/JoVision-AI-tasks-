import sys
import os
import glob
import numpy as np
from PIL import Image
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
 
FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
IMAGE_EXTENSIONS = ("*.jpg", "*.jpeg", "*.png", "*.bmp", "*.tif", "*.tiff")
 
def otsu_threshold(gray_array: np.ndarray) -> int:
    hist, _ = np.histogram(gray_array.flatten(), bins=256, range=(0, 256))
    total = gray_array.size
    sum_total = np.dot(np.arange(256), hist)
    sum_b = 0.0
    weight_b = 0.0
    max_variance = 0.0
    threshold = 0
 
    for t in range(256):
        weight_b += hist[t]
        if weight_b == 0:
            continue
        weight_f = total - weight_b
        if weight_f == 0:
            break
 
        sum_b += t * hist[t]
        mean_b = sum_b / weight_b
        mean_f = (sum_total - sum_b) / weight_f
 
        variance_between = weight_b * weight_f * (mean_b - mean_f) ** 2
        if variance_between > max_variance:
            max_variance = variance_between
            threshold = t
    return threshold
 
def detect_bottom_line_color(img: Image.Image) -> str:
    rgb = img.convert("RGB")
    width, height = rgb.size
    strip_height = max(1, int(height * 0.02))  # bottom 2% of image
    strip = np.array(rgb.crop((0, height - strip_height, width, height)))
    avg_r = strip[:, :, 0].mean()
    avg_g = strip[:, :, 1].mean()
    avg_b = strip[:, :, 2].mean()
 
    if avg_g > avg_r:
        return "Pressure"
    else:
        return "No Pressure"
 
def analyze_image(image_path: str):
    img = Image.open(image_path)
    width, height = img.size
    line_status = detect_bottom_line_color(img)
    strip_height = max(1, int(height * 0.03))
    usable_height = height - strip_height
    right_half = img.crop((width // 2, 0, width, usable_height)).convert("L")
    right_arr = np.array(right_half)
    threshold = otsu_threshold(right_arr)
    hot_mask = right_arr > threshold
    finger_width = right_arr.shape[1] // 5
    hot_fractions = []
    for i in range(5):
        x_start = i * finger_width
        x_end = right_arr.shape[1] if i == 4 else (i + 1) * finger_width
        region_mask = hot_mask[:, x_start:x_end]
        hot_fractions.append(region_mask.mean())

    avg_fraction = float(np.mean(hot_fractions))
    overall_hot_fraction = float(hot_mask.mean())
    absolute_floor = max(overall_hot_fraction, 0.05)
    finger_values = [
        1 if (frac > avg_fraction or frac > absolute_floor) else 0
        for frac in hot_fractions
    ]

    if line_status == "No Pressure":
        finger_values = [0] * 5
    elif line_status == "Pressure" and sum(finger_values) == 0:
        max_index = int(np.argmax(hot_fractions))
        finger_values[max_index] = 1
 
    return finger_values, line_status
 
 
def detect_hand_side(image_path: str) -> str:
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    left_half = np.array(img.crop((0, 0, width // 2, height)))
    r = left_half[:, :, 0].astype(int)
    g = left_half[:, :, 1].astype(int)
    b = left_half[:, :, 2].astype(int)
    brightness = (r + g + b) / 3
    hand_mask = (brightness > 150) & (r > b)
    if hand_mask.sum() == 0:
        return "Unknown"
    ys, xs = np.nonzero(hand_mask)
    centroid_x = xs.mean()
    mid_x = hand_mask.shape[1] / 2
    return "Right" if centroid_x < mid_x else "Left"
 
 
def main():
    if len(sys.argv) < 2:
        folder = input("Enter folder path containing images: ").strip().strip('"')
    else:
        folder = sys.argv[1]
 
    if not os.path.isdir(folder):
        print(f"Error: folder not found: {folder}")
        sys.exit(1)
 
    image_paths = []
    for ext in IMAGE_EXTENSIONS:
        image_paths.extend(glob.glob(os.path.join(folder, ext)))
    image_paths.sort()
 
    if not image_paths:
        print(f"No images found in {folder}")
        sys.exit(1)
 
    wb = Workbook()
    sheet = wb.active
    sheet.title = "Finger Pressure"
 
    headers = ["Image", "Hand"] + FINGER_NAMES + ["Bottom Line Status"]
    sheet.append(headers)
    for col in range(1, len(headers) + 1):
        cell = sheet.cell(row=1, column=col)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", start_color="4472C4")
        cell.alignment = Alignment(horizontal="center")
 
    for image_path in image_paths:
        filename = os.path.basename(image_path)
        print(f"Processing {filename}...")
 
        try:
            finger_values, line_status = analyze_image(image_path)
        except Exception as e:
            print(f"  Error processing {filename}: {e}")
            continue
 
        hand = detect_hand_side(image_path)
        row = [filename, hand] + finger_values + [line_status]
        sheet.append(row)
 
    for col_cells in sheet.columns:
        length = max(len(str(c.value)) for c in col_cells)
        sheet.column_dimensions[col_cells[0].column_letter].width = length + 4
 
    output_path = os.path.join(folder, "finger_pressure_results.xlsx")
    wb.save(output_path)
    print(f"\nSaved results to: {output_path}")
 
 
if __name__ == "__main__":
    main()
 