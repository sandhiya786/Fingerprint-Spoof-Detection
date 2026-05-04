import os
import cv2
import numpy as np
from tensorflow.keras import layers, models
from sklearn.model_selection import train_test_split

IMG_SIZE = 128

# Correct path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "preprocess", "preprocessed")

# Load data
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


print("Loading data...")
X, y = load_data()

# Safety check
print("Data shape:", X.shape)
print("Labels shape:", y.shape)

# Reshape for CNN
X = X.reshape(-1, IMG_SIZE, IMG_SIZE, 1)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Building model...")

# CNN Model
model = models.Sequential([
    layers.Conv2D(32, (3,3), activation='relu', input_shape=(IMG_SIZE, IMG_SIZE, 1)),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(64, (3,3), activation='relu'),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(128, (3,3), activation='relu'),
    layers.MaxPooling2D(2,2),

    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dense(1, activation='sigmoid')
])

# Compile
model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)

print("Training model...")

# Train
history = model.fit(
    X_train, y_train,
    epochs=10,
    validation_data=(X_test, y_test)
)

# Save model
model.save("model.h5")

print("✅ Model trained and saved!")