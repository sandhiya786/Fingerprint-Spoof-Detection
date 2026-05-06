
﻿/* ============================================================
   Fingerprint Spoof Detection System — script.js
   ============================================================ */
 
   (() => {
    /* ── Element refs ── */
    const fileInput      = document.getElementById('fileInput');
    const dropZone       = document.getElementById('dropZone');
    const idleState      = document.getElementById('idleState');
    const previewState   = document.getElementById('previewState');
    const previewImg     = document.getElementById('previewImg');
    const fileMeta       = document.getElementById('fileMeta');
    const fileName       = document.getElementById('fileName');
    const fileSize       = document.getElementById('fileSize');
    const analyzeBtn     = document.getElementById('analyzeBtn');
    const btnContent     = analyzeBtn.querySelector('.btn-content');
    const btnLoading     = document.getElementById('btnLoading');
    const resultSection  = document.getElementById('resultSection');
    const resultCard     = document.getElementById('resultCard');
    const resultIcon     = document.getElementById('resultIcon');
    const resultLabel    = document.getElementById('resultLabel');
    const resultConf     = document.getElementById('resultConfidence');
    const resultDetail   = document.getElementById('resultDetail');
    const footerTime     = document.getElementById('footerTime');
   
    let selectedFile = null;
   
    /* ── Footer clock ── */
    function updateClock() {
      footerTime.textContent = new Date().toUTCString().replace('GMT', 'UTC');
    }
    updateClock();
    setInterval(updateClock, 1000);
   
    /* ── Drag & Drop ── */
    ['dragenter', 'dragover'].forEach(evt =>
      dropZone.addEventListener(evt, e => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
      })
    );
   
    ['dragleave', 'drop'].forEach(evt =>
      dropZone.addEventListener(evt, e => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
      })
    );
   
    dropZone.addEventListener('drop', e => {
      const file = e.dataTransfer?.files?.[0];
      if (file && file.type.startsWith('image/')) loadFile(file);
    });
   
    /* ── File input change ── */
    fileInput.addEventListener('change', () => {
      if (fileInput.files[0]) loadFile(fileInput.files[0]);
    });
   
    /* ── Load & preview file ── */
    function loadFile(file) {
        if (!file.type.startsWith("image/")) {
          showError("Please upload a valid image file.");
          return;
        }
      
        if (file.size > 5 * 1024 * 1024) {
          showError("File too large (max 5MB).");
          return;
        }
      
        selectedFile = file;
      
        const reader = new FileReader();
        reader.onload = ev => {
          previewImg.src = ev.target.result;
      
          idleState.classList.add('hidden');
          previewState.classList.remove('hidden');
          fileMeta.classList.remove('hidden');
      
          fileName.textContent = truncate(file.name, 36);
          fileSize.textContent = formatBytes(file.size);
      
          analyzeBtn.disabled = false;
          hideResult();
        };
        reader.readAsDataURL(file);
      }
   
    /* ── Analyze button ── */
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return;
      
        setLoading(true);
        hideResult();
      
        try {
          const formData = new FormData();
          formData.append('file', selectedFile);
      
          const response = await fetch('/predict', {
            method: 'POST',
            body: formData
          });
      
          const data = await response.json();
      
          // Simulate AI processing delay (looks professional)
          setTimeout(() => {
            showResult(data);
          }, 800);
      
        } catch (err) {
          showError("Server error. Try again.");
        } finally {
          setLoading(false);
        }
      });
    /* ── UI state helpers ── */
   
    function setLoading(on) {
      if (on) {
        btnContent.classList.add('hidden');
        btnLoading.classList.remove('hidden');
        analyzeBtn.disabled = true;
      } else {
        btnContent.classList.remove('hidden');
        btnLoading.classList.add('hidden');
        analyzeBtn.disabled = !selectedFile;
      }
    }
   
    function hideResult() {
      resultSection.classList.add('hidden');
      resultCard.className = 'result-card';
    }
   
    /**
     * Expected API response shape (flexible):
     * { result: "Real" | "Spoof", confidence: 0.97, detail: "..." }
     * OR { prediction: "Real" | "Spoof", score: 0.97 }
     * OR { label: "real" | "spoof", probability: 0.97 }
     */
    function showResult(data) {
        console.log("API Response:", data);
      
        const label = (data.result || "").toLowerCase();
      
        const isReal = label.includes("real");
        const isSpoof = label.includes("spoof");
      
        let conf = data.confidence ?? null;
        if (conf !== null) {
          conf = Math.min(Math.max(conf, 0), 1);
        }
      
        if (!isReal && !isSpoof) {
          showError("Invalid response from server");
          return;
        }
      
        resultCard.className = `result-card ${isReal ? 'real' : 'spoof'}`;
        resultIcon.textContent = isReal ? '✓' : '✕';
        resultLabel.textContent = isReal ? 'GENUINE' : 'SPOOF';
      
        resultConf.textContent = conf !== null
          ? `Confidence: ${(conf * 100).toFixed(2)}%`
          : 'Confidence: —';
      
        resultDetail.textContent = isReal
          ? "Live fingerprint detected. No spoofing patterns found."
          : "Spoof detected. Possible artificial or replicated fingerprint.";
      
        resultSection.classList.remove('hidden');
      }
   
    function showError(msg) {
      resultCard.className = 'result-card spoof';
      resultIcon.textContent = '⚠';
      resultLabel.textContent = 'ERROR';
      resultConf.textContent = '';
      resultDetail.textContent = msg;
      resultSection.classList.remove('hidden');
    }
   
    /* ── Utils ── */
    function formatBytes(bytes) {
      if (bytes < 1024)        return `${bytes} B`;
      if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
      return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
    }
   
    function truncate(str, max) {
      return str.length <= max ? str : `${str.slice(0, max - 1)}…`;
    }
   
  })();
   