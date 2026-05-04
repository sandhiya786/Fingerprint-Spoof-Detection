import os
import cv2

IMG_SIZE = 128

# Get base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Input paths
REAL_INPUT = os.path.join(BASE_DIR, "archive", "SOCOFing", "Real")
SPOOF_INPUT = os.path.join(BASE_DIR, "archive", "SOCOFing", "Altered")

# Output paths
REAL_OUTPUT = os.path.join(BASE_DIR, "preprocess", "preprocessed", "real")
SPOOF_OUTPUT = os.path.join(BASE_DIR, "preprocess", "preprocessed", "spoof")

# Create output folders
os.makedirs(REAL_OUTPUT, exist_ok=True)
os.makedirs(SPOOF_OUTPUT, exist_ok=True)


def preprocess_and_save(input_dir, output_dir):
    count = 0

    for root, dirs, files in os.walk(input_dir):
        for file in files:
            input_path = os.path.join(root, file)
            output_path = os.path.join(output_dir, file)

            try:
                img = cv2.imread(input_path, cv2.IMREAD_GRAYSCALE)

                if img is None:
                    continue

                # Resize
                img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))

                # Noise reduction
                img = cv2.GaussianBlur(img, (5, 5), 0)

                # Contrast enhancement
                img = cv2.equalizeHist(img)

                cv2.imwrite(output_path, img)
                count += 1

            except Exception as e:
                print(f"Error: {input_path} -> {e}")

    return count


print("Processing REAL fingerprints...")
real_count = preprocess_and_save(REAL_INPUT, REAL_OUTPUT)

print("Processing SPOOF fingerprints...")
spoof_count = preprocess_and_save(SPOOF_INPUT, SPOOF_OUTPUT)

print(f"\n✅ Real processed: {real_count}")
print(f"❌ Spoof processed: {spoof_count}")