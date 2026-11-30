"""
web_app.py
==========
ImageBrake - Web asosidagi SVD Rasm siqish dasturi (Flask).
HandBrake uslubidagi zamonaviy Dark interfeys.
Brauzer orqali to'g'ridan-to'g'ri ishlaydi: http://127.0.0.1:5000
"""

import os
import io
import base64
from flask import Flask, request, jsonify, send_file, render_template_string
from PIL import Image, ImageDraw
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from svd_engine import SVDEngine

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32MB max

# Global SVD dvigateli
engine = SVDEngine()
current_compressed_img = None
current_k = 30

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ImageBrake — SVD Image Compressor</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Outfit:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0a0f1d;
            --card-bg: #121929;
            --border: #23304c;
            --primary: #3b82f6;
            --primary-hover: #2563eb;
            --accent-green: #10b981;
            --accent-orange: #f59e0b;
            --accent-red: #ef4444;
            --text-light: #f8fafc;
            --text-muted: #94a3b8;
            --font-main: 'Bahnschrift', 'Century Gothic', sans-serif;
            --font-mono: 'Consolas', 'Cascadia Code', monospace;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: var(--font-main);
            background: var(--bg-dark);
            color: var(--text-light);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            transition: font-family 0.15s ease-in-out;
        }
        header {
            background: #121929;
            border-bottom: 2px solid var(--border);
            padding: 12px 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }
        .logo-area { display: flex; align-items: center; gap: 14px; }
        .logo-icon {
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            width: 44px; height: 44px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-size: 24px; font-weight: 900;
            box-shadow: 0 4px 16px rgba(59, 130, 246, 0.4);
        }
        .logo-text h1 { font-size: 20px; font-weight: 800; letter-spacing: 0.5px; }
        .logo-text p { font-size: 12px; color: var(--text-muted); }

        .toolbar-actions { display: flex; gap: 10px; align-items: center; }
        .btn {
            background: var(--primary);
            color: white; border: none;
            padding: 9px 16px; border-radius: 8px;
            font-family: inherit; font-size: 13px; font-weight: 700;
            cursor: pointer; transition: all 0.2s;
            display: inline-flex; align-items: center; gap: 6px;
        }
        .btn:hover { background: var(--primary-hover); transform: translateY(-1px); }
        .btn-secondary { background: #1a2337; border: 1px solid var(--border); color: #e2e8f0; }
        .btn-secondary:hover { background: #24324f; }
        .btn-success { background: var(--accent-green); }
        .btn-success:hover { background: #059669; }
        
        main {
            flex: 1; display: grid;
            grid-template-columns: 390px 1fr;
            gap: 18px; padding: 18px 24px;
        }
        .sidebar {
            display: flex; flex-direction: column; gap: 16px;
        }
        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px; padding: 18px;
            box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        }
        .card-title {
            font-size: 13px; font-weight: 800; margin-bottom: 14px;
            display: flex; align-items: center; justify-content: space-between;
            color: #60a5fa; text-transform: uppercase; letter-spacing: 0.8px;
        }
        .info-row {
            display: flex; justify-content: space-between; align-items: center;
            font-size: 14px; padding: 8px 0;
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }
        .info-row:last-child { border-bottom: none; }
        .info-label { color: var(--text-muted); }
        .info-val { font-weight: 700; font-family: var(--font-mono); }

        .slider-container { margin: 16px 0 12px 0; }
        .slider-header {
            display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 10px;
        }
        .slider-val {
            font-size: 18px; font-weight: 800; color: #60a5fa;
            font-family: var(--font-mono);
        }
        input[type="range"] {
            width: 100%; height: 8px; border-radius: 4px;
            background: #23304c; outline: none; -webkit-appearance: none;
            cursor: pointer;
        }
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none; width: 22px; height: 22px;
            border-radius: 50%; background: #3b82f6; cursor: pointer;
            box-shadow: 0 0 14px rgba(59,130,246,0.8);
            border: 2px solid #ffffff;
        }

        .presets-grid {
            display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px;
            margin-top: 10px;
        }
        .btn-preset {
            background: #1a2337; border: 1px solid var(--border);
            color: #cbd5e1; font-family: inherit; font-size: 12px; font-weight: 800;
            padding: 8px 2px; border-radius: 6px; cursor: pointer; text-align: center;
            transition: all 0.15s;
        }
        .btn-preset:hover { background: #2563eb; color: #fff; }

        .metrics-badge {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(59, 130, 246, 0.1));
            border: 2px solid rgba(16, 185, 129, 0.4);
            color: #34d399; padding: 16px; border-radius: 12px;
            text-align: center; margin-bottom: 12px;
        }
        .metrics-badge h2 { font-size: 26px; font-weight: 900; font-family: var(--font-mono); }
        .metrics-badge p { font-size: 13px; color: #94a3b8; font-weight: 600; margin-top: 2px; }

        .preview-area {
            display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
            height: calc(100vh - 120px);
        }
        .preview-box {
            background: #060a12; border: 1px solid var(--border);
            border-radius: 12px; display: flex; flex-direction: column;
            overflow: hidden; box-shadow: 0 8px 30px rgba(0,0,0,0.4);
        }
        .preview-header {
            background: #121929; padding: 12px 18px; font-size: 13px;
            font-weight: 800; letter-spacing: 0.6px; display: flex; justify-content: space-between;
            color: var(--text-muted); border-bottom: 1px solid var(--border);
        }
        .preview-img-wrap {
            flex: 1; display: flex; align-items: center; justify-content: center;
            overflow: hidden; padding: 16px; position: relative;
        }
        .preview-img-wrap img {
            max-width: 100%; max-height: 100%;
            object-fit: contain; border-radius: 6px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.6);
        }

        .upload-input { display: none; }
        
        .loading-overlay {
            position: absolute; top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(9, 13, 22, 0.8); backdrop-filter: blur(4px);
            display: none; align-items: center; justify-content: center;
            font-size: 15px; font-weight: 800; color: #60a5fa;
        }

        /* Modal */
        .modal {
            display: none; position: fixed; z-index: 100;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.85); backdrop-filter: blur(8px);
            align-items: center; justify-content: center;
        }
        .modal-content {
            background: #121929; border: 1px solid var(--border);
            border-radius: 14px; max-width: 820px; width: 90%;
            padding: 24px; position: relative; box-shadow: 0 20px 50px rgba(0,0,0,0.6);
        }
        .modal-close {
            position: absolute; top: 14px; right: 18px;
            background: none; border: none; color: #94a3b8; font-size: 24px;
            cursor: pointer;
        }
        .modal-close:hover { color: #fff; }
        .modal img { width: 100%; border-radius: 8px; }
    </style>
</head>
<body>

<header>
    <div class="logo-area">
        <div class="logo-icon">⚡</div>
        <div class="logo-text">
            <h1>ImageBrake</h1>
            <p>TIU PBL 1: SVD Rasm Siqish</p>
        </div>
    </div>

    <div class="toolbar-actions">
        <input type="file" id="fileInput" class="upload-input" accept="image/*" onchange="handleFileUpload(event)">
        <button class="btn btn-secondary" onclick="document.getElementById('fileInput').click()">📂 Rasm yuklash</button>
        <button class="btn btn-secondary" onclick="loadSample()">🎨 Namuna</button>
        <button class="btn btn-secondary" onclick="showSpectrum()">📈 Spektr</button>
        <button class="btn btn-success" onclick="downloadImage()">💾 Yuklab olish</button>
    </div>
</header>

<main>
    <div class="sidebar">
        <!-- 1-karta: Rasm parametrlari -->
        <div class="card">
            <div class="card-title">ℹ️ Rasm parametrlari</div>
            <div class="info-row">
                <span class="info-label">Fayl nomi:</span>
                <span class="info-val" id="valFileName">namuna.png</span>
            </div>
            <div class="info-row">
                <span class="info-label">O'lchami:</span>
                <span class="info-val" id="valResolution">480 × 360 px</span>
            </div>
            <div class="info-row">
                <span class="info-label">Maksimal Rank (min(m, n)):</span>
                <span class="info-val" id="valMaxRank">360</span>
            </div>
            <div class="info-row">
                <span class="info-label">Rangli rejim:</span>
                <span class="info-val" id="valColorMode">RGB (3-kanal)</span>
            </div>
        </div>

        <!-- 2-karta: SVD Rank Slayderi -->
        <div class="card">
            <div class="card-title">🎛️ Siqish darajasi (Rank k)</div>
            <div class="slider-container">
                <div class="slider-header">
                    <span style="font-size: 13px; color: var(--text-muted)">Singulyar sonlar (k):</span>
                    <span class="slider-val" id="valSliderK">30 (8.3%)</span>
                </div>
                <input type="range" id="kSlider" min="1" max="100" value="30" oninput="onSliderChange(this.value)">
            </div>
            <div style="font-size: 11px; color: var(--text-muted); margin-bottom: 4px;">Tezkor andozalar:</div>
            <div class="presets-grid">
                <button class="btn-preset" onclick="setPresetFraction(0.03)">3% Past</button>
                <button class="btn-preset" onclick="setPresetFraction(0.10)">10% Ekono</button>
                <button class="btn-preset" onclick="setPresetFraction(0.25)">25% O'rta</button>
                <button class="btn-preset" onclick="setPresetFraction(0.50)">50% Yuqori</button>
                <button class="btn-preset" onclick="setPresetFraction(0.80)">80% Ultra</button>
            </div>
        </div>

        <!-- 3-karta: Sifat va Tejamkorlik Ko'rsatkichlari -->
        <div class="card">
            <div class="card-title">📊 Matematik Metrikalar</div>
            <div class="metrics-badge">
                <h2 id="valSaving">82.5% Tejamkorlik</h2>
                <p id="valRatio">Xotiradan 5.7x marta kam joy</p>
            </div>
            <div class="info-row">
                <span class="info-label">PSNR (Sifat indeksi):</span>
                <span class="info-val" id="valPSNR" style="color: #34d399">34.8 dB</span>
            </div>
            <div class="info-row">
                <span class="info-label">MSE (O'rtacha xatolik):</span>
                <span class="info-val" id="valMSE">21.4</span>
            </div>
            <div class="info-row">
                <span class="info-label">Saqlangan energiya:</span>
                <span class="info-val" id="valEnergy">99.7%</span>
            </div>
            <div class="info-row">
                <span class="info-label">Sifat ta'rifi:</span>
                <span class="info-val" id="valQuality">A'lo (Originalga yaqin)</span>
            </div>
        </div>
    </div>

    <!-- O'ng tomon: Taqqoslash oynasi -->
    <div class="preview-area">
        <div class="preview-box">
            <div class="preview-header">
                <span>ASL TASVIR (ORIGINAL)</span>
                <span id="labelOrigDim">480 × 360</span>
            </div>
            <div class="preview-img-wrap">
                <img id="imgOriginal" src="" alt="Asl tasvir">
            </div>
        </div>
        <div class="preview-box">
            <div class="preview-header">
                <span>SIQILGAN TASVIR (SVD RANK-K)</span>
                <span id="labelCompRank" style="color: var(--primary)">Rank k = 30</span>
            </div>
            <div class="preview-img-wrap">
                <div class="loading-overlay" id="loadingComp">Hisoblanmoqda...</div>
                <img id="imgCompressed" src="" alt="Siqilgan tasvir">
            </div>
        </div>
    </div>
</main>

<!-- Spektr Modal -->
<div class="modal" id="spectrumModal">
    <div class="modal-content">
        <button class="modal-close" onclick="closeModal()">&times;</button>
        <h3 style="margin-bottom: 12px;">📈 Singulyar sonlarning eksponensial kamayishi va Jamlangan energiya</h3>
        <img id="spectrumImg" src="" alt="Spektr grafigi">
    </div>
</div>

<script>
    let maxRank = 100;
    let compressTimeout = null;

    window.onload = function() {
        loadSample();
    };

    function loadSample() {
        fetch('/api/sample')
            .then(res => res.json())
            .then(data => applyImageData(data));
    }

    function handleFileUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('image', file);

        document.getElementById('loadingComp').style.display = 'flex';
        fetch('/api/upload', { method: 'POST', body: formData })
            .then(res => res.json())
            .then(data => {
                applyImageData(data);
                document.getElementById('valFileName').innerText = file.name;
            });
    }

    function applyImageData(data) {
        maxRank = data.max_k;
        document.getElementById('imgOriginal').src = data.orig_data_url;
        document.getElementById('valResolution').innerText = `${data.width} × ${data.height} px`;
        document.getElementById('labelOrigDim').innerText = `${data.width} × ${data.height}`;
        document.getElementById('valMaxRank').innerText = maxRank;
        
        const slider = document.getElementById('kSlider');
        slider.max = maxRank;
        const initialK = Math.max(1, Math.floor(maxRank * 0.12));
        slider.value = initialK;
        
        compress(initialK);
    }

    function onSliderChange(kVal) {
        const k = parseInt(kVal);
        const pct = ((k / maxRank) * 100).toFixed(1);
        document.getElementById('valSliderK').innerText = `${k} (${pct}%)`;

        clearTimeout(compressTimeout);
        compressTimeout = setTimeout(() => {
            compress(k);
        }, 80);
    }

    function setPresetFraction(frac) {
        const targetK = Math.max(1, Math.floor(maxRank * frac));
        document.getElementById('kSlider').value = targetK;
        onSliderChange(targetK);
    }

    function compress(k) {
        document.getElementById('loadingComp').style.display = 'flex';
        fetch('/api/compress', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ k: k })
        })
        .then(res => res.json())
        .then(stats => {
            document.getElementById('loadingComp').style.display = 'none';
            document.getElementById('imgCompressed').src = stats.comp_data_url;
            document.getElementById('labelCompRank').innerText = `Rank k = ${stats.k}`;

            document.getElementById('valSaving').innerText = `${stats.space_saving_pct.toFixed(1)}% Tejamkorlik`;
            document.getElementById('valRatio').innerText = `Xotiradan ${stats.compression_ratio.toFixed(1)}x marta kam joy`;
            document.getElementById('valPSNR').innerText = `${stats.psnr.toFixed(2)} dB`;
            document.getElementById('valMSE').innerText = `${stats.mse.toFixed(2)}`;
            document.getElementById('valEnergy').innerText = `${stats.avg_energy.toFixed(2)}%`;
            document.getElementById('valQuality').innerText = stats.quality_desc;

            // Rangi
            const psnrEl = document.getElementById('valPSNR');
            if (stats.psnr >= 32) psnrEl.style.color = '#34d399';
            else if (stats.psnr >= 26) psnrEl.style.color = '#60a5fa';
            else if (stats.psnr >= 20) psnrEl.style.color = '#fbbf24';
            else psnrEl.style.color = '#f87171';
        });
    }

    function showSpectrum() {
        fetch('/api/spectrum')
            .then(res => res.json())
            .then(data => {
                document.getElementById('spectrumImg').src = data.plot_data_url;
                document.getElementById('spectrumModal').style.display = 'flex';
            });
    }

    function closeModal() {
        document.getElementById('spectrumModal').style.display = 'none';
    }

    function downloadImage() {
        window.location.href = '/api/download';
    }
</script>

</body>
</html>
"""

def image_to_base64_data_url(pil_img, format='JPEG', quality=95):
    buffered = io.BytesIO()
    if format == 'JPEG':
        pil_img.convert('RGB').save(buffered, format=format, quality=quality)
    else:
        pil_img.save(buffered, format=format)
    img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
    mime = 'image/jpeg' if format == 'JPEG' else 'image/png'
    return f"data:{mime};base64,{img_str}"

def create_sample_img():
    w, h = 480, 360
    img = Image.new('RGB', (w, h), color=(30, 41, 59))
    draw = ImageDraw.Draw(img)
    for i in range(0, w + h, 14):
        draw.line([(0, i), (i, 0)], fill=(int(255 * (i/(w+h))), 120, 210), width=3)
    draw.ellipse([60, 50, 200, 190], fill=(234, 88, 12), outline=(255, 255, 255), width=3)
    draw.rectangle([240, 90, 420, 270], fill=(16, 185, 129), outline=(255, 255, 255), width=3)
    draw.ellipse([180, 160, 320, 300], fill=(59, 130, 246), outline=(255, 255, 255), width=3)
    draw.text((80, 20), "TIU SVD Compression Demo", fill=(255, 255, 255))
    draw.text((80, 320), "Singular Value Decomposition (A = U * Sigma * V^T)", fill=(241, 245, 249))
    return img

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/sample')
def api_sample():
    global engine, current_k
    sample = create_sample_img()
    shape = engine.load_image(sample)
    h, w = shape[:2]
    orig_url = image_to_base64_data_url(engine.original_image)
    return jsonify({
        'width': w,
        'height': h,
        'max_k': engine.max_k,
        'orig_data_url': orig_url
    })

@app.route('/api/upload', methods=['POST'])
def api_upload():
    global engine
    if 'image' not in request.files:
        return jsonify({'error': 'Fayl topilmadi'}), 400
    file = request.files['image']
    img = Image.open(file.stream)
    shape = engine.load_image(img)
    h, w = shape[:2]
    orig_url = image_to_base64_data_url(engine.original_image)
    return jsonify({
        'width': w,
        'height': h,
        'max_k': engine.max_k,
        'orig_data_url': orig_url
    })

@app.route('/api/compress', methods=['POST'])
def api_compress():
    global engine, current_compressed_img, current_k
    data = request.get_json() or {}
    k = data.get('k', 30)
    current_k = k
    recon_img, stats = engine.compress_with_k(k)
    current_compressed_img = recon_img
    
    comp_url = image_to_base64_data_url(recon_img)
    stats['comp_data_url'] = comp_url
    return jsonify(stats)

@app.route('/api/spectrum')
def api_spectrum():
    global engine, current_k
    spec_data = engine.get_singular_values_data()
    if not spec_data:
        return jsonify({'error': 'Rasm yoq'}), 400
    S, cumulative_energy = spec_data

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4))
    fig.patch.set_facecolor('#1e293b')
    ax1.set_facecolor('#0f172a')
    ax2.set_facecolor('#0f172a')

    for ax in [ax1, ax2]:
        ax.tick_params(colors='#94a3b8')
        for spine in ax.spines.values():
            spine.set_color('#334155')

    ax1.plot(S, color='#38bdf8', lw=2)
    ax1.set_title(r"$\sigma_i$ Singulyar sonlarning kamayishi", color='#f8fafc', fontsize=11, fontweight='bold')
    ax1.set_xlabel("Indeks (i)", color='#94a3b8')
    ax1.set_ylabel(r"$\sigma_i$", color='#94a3b8')
    ax1.axvline(current_k, color='#ef4444', linestyle=':', label=f"Tanlangan k={current_k}")
    ax1.legend(facecolor='#1e293b', edgecolor='#334155', labelcolor='#f8fafc')
    ax1.grid(True, linestyle='--', alpha=0.3, color='#475569')

    ax2.plot(cumulative_energy, color='#4ade80', lw=2)
    ax2.set_title("Jamlangan energiya ulushi (%)", color='#f8fafc', fontsize=11, fontweight='bold')
    ax2.set_xlabel("Rank (k)", color='#94a3b8')
    ax2.set_ylabel("Energiya (%)", color='#94a3b8')
    ax2.axhline(90, color='#f59e0b', linestyle='--', label="90% chegara")
    ax2.axhline(99, color='#10b981', linestyle='--', label="99% chegara")
    ax2.axvline(current_k, color='#ef4444', linestyle=':', label=f"k={current_k}")
    ax2.legend(facecolor='#1e293b', edgecolor='#334155', labelcolor='#f8fafc')
    ax2.grid(True, linestyle='--', alpha=0.3, color='#475569')

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=120, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close(fig)
    buf.seek(0)
    plot_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    return jsonify({'plot_data_url': f"data:image/png;base64,{plot_b64}"})

@app.route('/api/download')
def api_download():
    global current_compressed_img, current_k
    if current_compressed_img is None:
        return "Siqilgan rasm mavjud emas", 400
    buf = io.BytesIO()
    current_compressed_img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png', as_attachment=True, download_name=f"svd_compressed_k{current_k}.png")

if __name__ == '__main__':
    print("=" * 60)
    print(" ImageBrake Web Server ishga tushdi!")
    print(" Brauzerda oching: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host='127.0.0.1', port=5000, debug=False)
