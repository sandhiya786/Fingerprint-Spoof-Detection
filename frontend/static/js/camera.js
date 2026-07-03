const video = document.getElementById("video");

const resultCard = document.getElementById("resultCard");
const resultLabel = document.getElementById("resultLabel");
const resultConfidence = document.getElementById("resultConfidence");

// ✅ Better camera settings
navigator.mediaDevices.getUserMedia({
    video: {
        width: { ideal: 240 },
        height: { ideal: 240 },
        facingMode: "environment"
    }
})
.then(stream => {
    video.srcObject = stream;
})
.catch(() => alert("Camera access denied"));


// 🔥 CONTINUOUS SCAN
setInterval(capture, 1500);


// 🔥 CAPTURE FUNCTION
function capture() {

    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");

    const size = 200;
    canvas.width = size;
    canvas.height = size;

    const sx = video.videoWidth / 2 - size / 2;
    const sy = video.videoHeight / 2 - size / 2;

    ctx.drawImage(video, sx, sy, size, size, 0, 0, size, size);

    // 🔥 IMAGE PROCESSING
    let imgData = ctx.getImageData(0, 0, size, size);
    let data = imgData.data;

    for (let i = 0; i < data.length; i += 4) {

        let gray = 0.3 * data[i] + 0.59 * data[i+1] + 0.11 * data[i+2];

        // threshold for fingerprint lines
        gray = gray > 120 ? 255 : 0;

        data[i] = data[i+1] = data[i+2] = gray;
    }

    ctx.putImageData(imgData, 0, 0);

    canvas.toBlob(blob => {

        // get username
        const username =
            document.getElementById("username").value;
    
        const formData = new FormData();
    
        // send captured fingerprint
        formData.append("file", blob, "capture.png");
    
        // send username
        formData.append("username", username);
    
        // call verify route
        fetch("/verify", {
    
            method: "POST",
    
            body: formData
    
        })
        .then(res => res.json())
        .then(data => showResult(data));
    
    });
}


// 🔥 RESULT UI
function showResult(data) {

    const isReal = data.result.toLowerCase().includes("real");
    const conf = data.confidence || 0;

    resultCard.className = `result-card ${isReal ? 'real' : 'spoof'}`;

    resultLabel.textContent = isReal ? "GENUINE" : "SPOOF";

    resultConfidence.textContent =
        `Confidence: ${(conf * 100).toFixed(2)}%`;
}