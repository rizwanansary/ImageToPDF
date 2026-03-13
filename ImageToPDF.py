from PIL import Image
import os
import re
import sys

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff", ".tif")

# Extract the index number from the filename for sorting (e.g. "Deck-19.jpg" -> 19)
def extract_index(filename):
    match = re.search(r"-(\d+)\.(?:jpg|jpeg|png|webp|gif|bmp|tiff?)$", filename, re.IGNORECASE)
    return int(match.group(1)) if match else 0

def get_image_paths(folder_path):
    """Return sorted list of image file paths in folder (order by index in filename, then name)."""
    if not os.path.isdir(folder_path):
        return []
    names = [f for f in os.listdir(folder_path) if f.lower().endswith(IMAGE_EXTENSIONS)]
    names.sort(key=lambda f: (extract_index(f), f))
    return [os.path.join(folder_path, name) for name in names]

def output_name_from_files(file_paths):
    """Derive a PDF filename from the common prefix of image filenames and their index range."""
    if not file_paths:
        return "combined.pdf"
    basenames = [os.path.splitext(os.path.basename(p))[0] for p in file_paths]
    # Longest common prefix
    prefix = basenames[0]
    for name in basenames[1:]:
        while not name.startswith(prefix) and prefix:
            prefix = prefix[:-1]
    prefix = prefix.rstrip("-_").strip()
    if not prefix:
        return "combined.pdf"
    indices = [extract_index(os.path.basename(p)) for p in file_paths]
    min_i, max_i = min(indices), max(indices)
    if min_i != max_i:
        name = f"{prefix}_{min_i}-to-{max_i}.pdf"
    else:
        name = f"{prefix}.pdf"
    # Sanitize: keep only safe filename chars
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    return name or "combined.pdf"

# Input: path to folder containing images (command-line arg or prompt)
if len(sys.argv) >= 2:
    folder_path = os.path.abspath(sys.argv[1])
else:
    folder_path = os.path.abspath(input("Enter the path to the folder containing images: ").strip())

if not os.path.isdir(folder_path):
    print(f"Error: '{folder_path}' is not a valid folder.")
    sys.exit(1)

sorted_files = get_image_paths(folder_path)
if not sorted_files:
    print(f"No image files found in '{folder_path}'.")
    sys.exit(1)

images = []
loaded_paths = []
for file_path in sorted_files:
    try:
        img = Image.open(file_path)
        # Convert to RGB (required for saving as PDF; handles transparency and paletted images)
        if img.mode != "RGB":
            img = img.convert("RGB")
        images.append(img)
        loaded_paths.append(file_path)
    except Exception as e:
        print(f"Warning: Could not open {file_path}: {e}")

# Save the combined images as a single PDF
if images:
    output_filename = output_name_from_files(loaded_paths)
    output_pdf = os.path.join(folder_path, output_filename)
    images[0].save(
        output_pdf,
        "PDF",
        resolution=100.0,  # Increase to 150 or 300 for higher quality / larger file size
        save_all=True,
        append_images=images[1:],
    )
    print(f"Success! '{output_pdf}' has been created with {len(images)} page(s).")
else:
    print("No images could be loaded from the given folder.")