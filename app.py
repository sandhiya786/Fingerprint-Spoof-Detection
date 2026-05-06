import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify
from tensorflow.keras.models import load_model

app = Flask(__name__,
            template_folder="frontend",
            static_folder="frontend/static")

model = load_model("model.h5")

IMG_SIZE = 128


# -------------------------
# HOME
# -------------------------
@app.route("/")
def home():
    return render_template("template.html")


# -------------------------
# REAL-TIME PAGE
# -------------------------
@app.route("/realtime")
def realtime():
    return render_template("realtime.html")


# -------------------------
# PREDICT API
# -------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"result": "No file uploaded"})

    file = request.files["file"]

    try:
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)

        # 🔥 PREPROCESSING (VERY IMPORTANT)
        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        img = cv2.GaussianBlur(img, (5, 5), 0)
        img = cv2.equalizeHist(img)

        img = img / 255.0
        img = img.reshape(1, IMG_SIZE, IMG_SIZE, 1)

        pred = model.predict(img)[0][0]

        if pred > 0.5:
            return jsonify({
                "result": "Spoof",
                "confidence": float(pred)
            })
        else:
            return jsonify({
                "result": "Real",
                "confidence": float(1 - pred)
            })

    except Exception as e:
        return jsonify({"result": f"Error: {str(e)}"})


# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)