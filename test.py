import os
import cv2
import numpy as np
from tensorflow.keras.models import load_model
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

IMG_SIZE = 128

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "preprocess", "preprocessed")

# Load model
model = load_model("model.h5")


# -------------------------------
# LOAD DATA (for evaluation)
# -------------------------------
def load_data():
    data = []
    labels = []

    categories = ["real", "spoof"]

    for category in categories:
        path = os.path.join(DATA_DIR, category)
        label = 0 if category == "real" else 1

        for img_name in os.listdir(path):
            img_path = os.path.join(path, img_name)

            try:
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                img = img / 255.0

                data.append(img)
                labels.append(label)
            except:
                pass

    return np.array(data), np.array(labels)


# -------------------------------
# SINGLE IMAGE PREDICTION
# -------------------------------
def predict_image(image_path):
    print("🔍 Testing single image...\n")

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if img is None:
        print("❌ Error: Image not found!")
        return

    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    img = img / 255.0
    img = img.reshape(1, IMG_SIZE, IMG_SIZE, 1)

    pred = model.predict(img)

    if pred > 0.5:
        print("❌ Spoof Fingerprint")
    else:
        print("✅ Real Fingerprint")


# -------------------------------
# EVALUATION (CONFUSION MATRIX)
# -------------------------------
def evaluate_model():
    print("\n📊 Evaluating model (Confusion Matrix)...\n")

    X, y = load_data()

    if len(X) == 0:
        print("❌ No data found in preprocessed folder!")
        return

    X = X.reshape(-1, IMG_SIZE, IMG_SIZE, 1)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    y_pred = (model.predict(X_test) > 0.5).astype("int32")

    cm = confusion_matrix(y_test, y_pred)

    print("Confusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # Plot heatmap
    plt.figure(figsize=(6,5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Real', 'Spoof'],
                yticklabels=['Real', 'Spoof'])

    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title("Confusion Matrix")
    plt.show()


# -------------------------------
# MAIN (NO MODES)
# -------------------------------
if __name__ == "__main__":

    # Change this to your test image
    IMAGE_PATH = "test.png"

    predict_image(IMAGE_PATH)
    evaluate_model()