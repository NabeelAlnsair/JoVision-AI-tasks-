import os

import shutil
label_folder = r"C:\Users\alnus\MyFirstPythonProject\Task4\chess-piece-detector\yolov5\dataset\labels\train"

for filename in os.listdir(label_folder):

    if not filename.endswith(".txt"):
        continue

    if "_" in filename:
        continue

    path = os.path.join(label_folder, filename)
    
    with open(path, "r") as f:
        lines = f.readlines()

    original = []
    blur = []
    brightness = []
    flip = []
    rotate = []

    for line in lines:
        cls, x, y, w, h = line.strip().split()

        x = float(x)
        y = float(y)
        w = float(w)
        h = float(h)

        original.append(f"{cls} {x} {y} {w} {h}\n")
        blur.append(f"{cls} {x} {y} {w} {h}\n")
        brightness.append(f"{cls} {x} {y} {w} {h}\n")
        new_x = 1 - x
        flip.append(
            f"{cls} {new_x} {y} {w} {h}\n"
        )

        rx = y
        ry = 1 - x
        rw = h
        rh = w

        rotate.append(
            f"{cls} {rx} {ry} {rw} {rh}\n"
        )

    base = filename[:-4]
    files = {
        f"{base}_original.txt": original,
        f"{base}_blur.txt": blur,
        f"{base}_brightness.txt": brightness,
        f"{base}_flip.txt": flip,
        f"{base}_rotate90.txt": rotate,
    }

    for name, data in files.items():

        with open(os.path.join(label_folder, name), "w") as f:
            f.writelines(data)

print("Done!")