const video = document.getElementById("video");

navigator.mediaDevices.getUserMedia({
    video: {
        width: 400,
        height: 400
    }
})
.then(stream => {
    video.srcObject = stream;
})
.catch(() => {
    alert("Camera access denied");
});

async function captureFingerprint() {

    const canvas = document.getElementById("canvas");
    const ctx = canvas.getContext("2d");

    canvas.width = 300;
    canvas.height = 300;

    // Capture center area
    const sx = video.videoWidth / 2 - 150;
    const sy = video.videoHeight / 2 - 150;

    ctx.drawImage(
        video,
        sx,
        sy,
        300,
        300,
        0,
        0,
        300,
        300
    );

    // Convert to blob
    canvas.toBlob(async (blob) => {

        const formData = new FormData();

        formData.append("file", blob, "fingerprint.png");

        // -----------------------------------
        // SEND TO MODEL
        // -----------------------------------

        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        console.log(data);

        // -----------------------------------
        // CHECK RESULT
        // -----------------------------------

        if (data.result === "Real") {

            // Save image only if REAL
            const imageData = canvas.toDataURL("image/png");

            document.getElementById(
                "fingerprint_data"
            ).value = imageData;

            const status = document.getElementById(
                "captureStatus"
            );

            status.className = "password-status valid";

            status.innerHTML =
                "✓ Real fingerprint captured successfully";

        } else {

            document.getElementById(
                "fingerprint_data"
            ).value = "";

            const status = document.getElementById(
                "captureStatus"
            );

            status.className = "password-status invalid";

            status.innerHTML =
                "✕ Spoof fingerprint detected";

        }

    }, "image/png");
}