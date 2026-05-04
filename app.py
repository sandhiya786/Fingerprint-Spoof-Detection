import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify
from tensorflow.keras.models import load_model

app = Flask(__name__, 
            template_folder="frontend",
            static_folder="frontend/static")

# Load model
model = load_model("model.h5")

IMG_SIZE = 128


# -------------------------
# HOME PAGE
# -------------------------
@app.route("/")
def home():
    return render_template("template.html")


# -------------------------
# PREDICTION API
# -------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"result": "No file uploaded"})

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"result": "No selected file"})

    try:
        # Read image
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)

        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        img = img / 255.0
        img = img.reshape(1, IMG_SIZE, IMG_SIZE, 1)

        pred = model.predict(img)

        prob = float(pred[0][0])

        if prob > 0.5:
            return jsonify({
                "result": "Spoof",
                "confidence": prob
            })
        else:
            return jsonify({
                "result": "Real",
                "confidence": 1 - prob
            })

    except Exception as e:
        return jsonify({"result": f"Error: {str(e)}"})
# -------------------------
# RUN APP
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)