import os
import re
import cv2
import base64
import numpy as np

from flask import Flask, render_template, request, jsonify, redirect
from flask_sqlalchemy import SQLAlchemy

from tensorflow.keras.models import load_model


# ---------------------------------------------------
# APP CONFIG
# ---------------------------------------------------

app = Flask(
    __name__,
    template_folder="frontend",
    static_folder="frontend/static"
)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

model = load_model("model.h5")

IMG_SIZE = 128


# ---------------------------------------------------
# FINGERPRINT MATCH
# ---------------------------------------------------

def match_fingerprints(img1, img2):

    orb = cv2.ORB_create()

    kp1, des1 = orb.detectAndCompute(img1, None)
    kp2, des2 = orb.detectAndCompute(img2, None)

    if des1 is None or des2 is None:
        return 0

    bf = cv2.BFMatcher(
        cv2.NORM_HAMMING,
        crossCheck=True
    )

    matches = bf.match(des1, des2)

    return len(matches)


# ---------------------------------------------------
# DATABASE MODEL
# ---------------------------------------------------

class User(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(100),
        nullable=False
    )

    fingerprint = db.Column(
        db.String(200)
    )


# ---------------------------------------------------
# CREATE DATABASE
# ---------------------------------------------------

with app.app_context():
    db.create_all()


# ---------------------------------------------------
# HOME
# ---------------------------------------------------

@app.route("/")
def home():
    return redirect("/login")


# ---------------------------------------------------
# LOGIN
# ---------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")


# ---------------------------------------------------
# REGISTER
# ---------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]

        email = request.form["email"]

        password = request.form["password"]

        confirm = request.form["confirm"]

        fingerprint_data = request.form["fingerprint_data"]

        import re
        import base64

        # PASSWORD VALIDATION

        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$'

        if not re.match(pattern, password):

            return render_template(
                "register.html",
                error="Password does not meet requirements"
            )

        if password != confirm:

            return render_template(
                "register.html",
                error="Passwords do not match"
            )

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:

            return render_template(
                "register.html",
                error="Username already exists"
            )

        # -----------------------------
        # SAVE FINGERPRINT
        # -----------------------------

        if fingerprint_data == "":

            return render_template(
                "register.html",
                error="Fingerprint not captured"
            )

        # remove base64 header
        image_data = fingerprint_data.split(",")[1]

        image_bytes = base64.b64decode(image_data)

        filename = username + ".png"

        save_path = os.path.join(
            "frontend/static/fingerprints",
            filename
        )

        with open(save_path, "wb") as f:

            f.write(image_bytes)

        # -----------------------------
        # SAVE USER
        # -----------------------------

        new_user = User(

            username=username,

            email=email,

            password=password,

            fingerprint=filename
        )

        db.session.add(new_user)

        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

# ---------------------------------------------------
# DASHBOARD
# ---------------------------------------------------

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------------------------------------------
# UPLOAD PAGE
# ---------------------------------------------------

@app.route("/upload")
def upload():
    return render_template("template.html")


# ---------------------------------------------------
# REALTIME PAGE
# ---------------------------------------------------

@app.route("/realtime")
def realtime():
    return render_template("realtime.html")


# ---------------------------------------------------
# PREDICT API
# ---------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    if "file" not in request.files:

        return jsonify({
            "result": "No file uploaded"
        })

    file = request.files["file"]

    try:

        file_bytes = np.frombuffer(
            file.read(),
            np.uint8
        )

        img = cv2.imdecode(
            file_bytes,
            cv2.IMREAD_GRAYSCALE
        )

        img = cv2.resize(
            img,
            (IMG_SIZE, IMG_SIZE)
        )

        img = cv2.GaussianBlur(
            img,
            (5, 5),
            0
        )

        img = cv2.equalizeHist(img)

        img = img / 255.0

        img = img.reshape(
            1,
            IMG_SIZE,
            IMG_SIZE,
            1
        )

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

        return jsonify({
            "result": f"Error: {str(e)}"
        })


# ---------------------------------------------------
# VERIFY FINGERPRINT
# ---------------------------------------------------

@app.route("/verify", methods=["POST"])
def verify():

    username = request.form["username"]

    user = User.query.filter_by(
        username=username
    ).first()

    if not user:

        return jsonify({
            "result": "User not found"
        })

    file = request.files["file"]

    # scanned image
    file_bytes = np.frombuffer(
        file.read(),
        np.uint8
    )

    scanned = cv2.imdecode(
        file_bytes,
        cv2.IMREAD_GRAYSCALE
    )

    scanned = cv2.resize(
        scanned,
        (300, 300)
    )

    # registered image
    registered_path = os.path.join(
        "frontend/static/fingerprints",
        user.fingerprint
    )

    registered = cv2.imread(
        registered_path,
        cv2.IMREAD_GRAYSCALE
    )

    registered = cv2.resize(
        registered,
        (300, 300)
    )

    # compare
    score = match_fingerprints(
        registered,
        scanned
    )

    if score > 20:

        return jsonify({
            "result": "MATCHED",
            "score": score
        })

    else:

        return jsonify({
            "result": "NOT MATCHED",
            "score": score
        })


# ---------------------------------------------------
# RUN
# ---------------------------------------------------

if __name__ == "__main__":
    app.run(debug=False)