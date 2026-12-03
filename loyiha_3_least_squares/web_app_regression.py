"""
web_app_regression.py
=====================
TIU PBL 3-Loyiha: Eng kichik kvadratlar usuli (Least Squares / Linear Regression).
Machine Learning trend chizig'i va bashorat tizimi (Flask Web App).
Port: http://127.0.0.1:5002
"""

import csv
import io
from flask import Flask, render_template_string, jsonify, request
from regression_engine import LeastSquaresEngine

app = Flask(__name__)

engine = LeastSquaresEngine()
init_x, init_y, init_meta = LeastSquaresEngine.get_preset_dataset("housing")
engine.set_data(init_x, init_y, init_meta)
engine.fit(degree=1)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Least Squares ML Studio — TIU PBL 3-Loyiha</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #090d16;
            --card-bg: #121a2b;
            --border: #22304d;
            --primary: #3b82f6;
            --accent-green: #10b981;
            --accent-amber: #f59e0b;
            --accent-rose: #f43f5e;
            --text-light: #f8fafc;
            --text-muted: #94a3b8;
            --font-main: 'Plus Jakarta Sans', sans-serif;
            --font-mono: 'JetBrains Mono', monospace;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: var(--font-main);
            background: var(--bg-dark);
            color: var(--text-light);
            min-height: 100vh;
            display: flex; flex-direction: column;
        }
        header {
            background: rgba(18, 26, 43, 0.92);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid var(--border);
            padding: 13px 24px;
            display: flex; align-items: center; justify-content: space-between;
            flex-wrap: wrap; gap: 12px;
        }
        .brand { display: flex; align-items: center; gap: 12px; }
        .logo {
            width: 40px; height: 40px; border-radius: 10px;
            background: linear-gradient(135deg, #10b981, #3b82f6);
            display: flex; align-items: center; justify-content: center;
            font-size: 20px; font-weight: 800;
        }
        .brand h1 { font-size: 18px; font-weight: 800; }
        .brand p { font-size: 11px; color: var(--text-muted); }

        .toolbar { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
        .btn {
            background: var(--primary); color: #fff; border: none;
            padding: 8px 14px; border-radius: 8px; font-size: 12px;
            font-weight: 700; cursor: pointer; transition: all 0.2s;
            font-family: inherit;
        }
        .btn:hover { opacity: 0.9; transform: translateY(-1px); }
        .btn-sec { background: #1c2740; border: 1px solid var(--border); color: #e2e8f0; }
        .btn-green { background: var(--accent-green); }

        main {
            flex: 1; display: grid; grid-template-columns: 375px 1fr;
            gap: 16px; padding: 16px 24px;
        }
        .sidebar { display: flex; flex-direction: column; gap: 14px; }
        .card {
            background: var(--card-bg); border: 1px solid var(--border);
            border-radius: 12px; padding: 16px;
        }
        .card-title {
            font-size: 12px; font-weight: 800; text-transform: uppercase;
            letter-spacing: 0.6px; color: #60a5fa; margin-bottom: 12px;
        }
        label { font-size: 12px; color: var(--text-muted); display: block; margin-bottom: 5px; }
        select, input[type="number"] {
            width: 100%; padding: 8px 10px; background: #090d16;
            border: 1px solid var(--border); color: #fff; border-radius: 7px;
            font-family: inherit; font-size: 13px; outline: none; margin-bottom: 10px;
        }
        .deg-group {
            display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-bottom: 10px;
        }
        .deg-btn {
            background: #1c2740; border: 1px solid var(--border); color: #cbd5e1;
            padding: 7px; border-radius: 7px; font-size: 12px; font-weight: 700;
            cursor: pointer; font-family: inherit;
        }
        .deg-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }

        .eq-box {
            background: linear-gradient(135deg, rgba(16,185,129,0.14), rgba(59,130,246,0.1));
            border: 1px solid rgba(16,185,129,0.4); border-radius: 10px;
            padding: 12px; text-align: center; margin-bottom: 12px;
        }
        .eq-box .eq { font-family: var(--font-mono); font-size: 15px; font-weight: 700; color: #34d399; word-break: break-word; }
        .eq-box .sub { font-size: 11px; color: var(--text-muted); margin-top: 4px; }

        .info-row {
            display: flex; justify-content: space-between; align-items: center;
            padding: 6px 0; font-size: 13px; border-bottom: 1px solid rgba(255,255,255,0.04);
        }
        .info-row:last-child { border-bottom: none; }
        .info-row span:first-child { color: var(--text-muted); }
        .info-val { font-family: var(--font-mono); font-weight: 700; }

        .predict-row { display: flex; gap: 8px; align-items: center; }
        .predict-row input { margin-bottom: 0; flex: 1; }
        .predict-result {
            margin-top: 10px; background: #090d16; border: 1px solid #334155;
            border-radius: 8px; padding: 10px; font-family: var(--font-mono);
            font-size: 14px; text-align: center; color: #fbbf24; font-weight: 700;
        }

        .plot-card {
            background: #060a12; border: 1px solid var(--border);
            border-radius: 12px; display: flex; flex-direction: column;
            overflow: hidden; height: calc(100vh - 110px);
        }
        .plot-header {
            background: var(--card-bg); padding: 10px 18px;
            border-bottom: 1px solid var(--border);
            display: flex; justify-content: space-between; align-items: center;
            font-size: 13px; font-weight: 700;
        }
        .plot-wrap { flex: 1; position: relative; padding: 10px; }
        #regCanvas { width: 100%; height: 100%; cursor: crosshair; }

        .checkbox-line {
            display: flex; align-items: center; gap: 8px; font-size: 12px;
            color: #cbd5e1; cursor: pointer; margin-top: 4px;
        }
        .modal {
            display: none; position: fixed; z-index: 100; inset: 0;
            background: rgba(0,0,0,0.82); backdrop-filter: blur(5px);
            align-items: center; justify-content: center;
        }
        .modal-content {
            background: var(--card-bg); border: 1px solid var(--border);
            border-radius: 12px; width: 90%; max-width: 640px; padding: 20px;
            max-height: 85vh; overflow-y: auto;
        }
        .modal-close { float: right; background: none; border: none; color: #fff; font-size: 22px; cursor: pointer; }
        pre {
            background: #060a12; padding: 12px; border-radius: 8px;
            font-family: var(--font-mono); font-size: 12px; color: #93c5fd;
            overflow-x: auto; margin: 8px 0 14px 0;
        }
    </style>
</head>
<body>

<header>
    <div class="brand">
        <div class="logo">📈</div>
        <div>
            <h1>Least Squares ML Studio</h1>
            <p>TIU PBL 3-Loyiha: Eng kichik kvadratlar usuli (Linear & Polynomial Regression)</p>
        </div>
    </div>
    <div class="toolbar">
        <input type="file" id="csvInput" accept=".csv" style="display:none" onchange="uploadCSV(event)">
        <button class="btn btn-sec" onclick="document.getElementById('csvInput').click()">📂 CSV yuklash</button>
        <button class="btn btn-sec" onclick="showMatrices()">📐 Normal Tenglama (XᵀX)</button>
        <button class="btn btn-sec" onclick="resetPreset()">🔄 Qayta tiklash</button>
    </div>
</header>

<main>
    <div class="sidebar">
        <!-- 1-karta: Dataset va Model -->
        <div class="card">
            <div class="card-title">🗂️ Ma'lumotlar bazasi va Model</div>
            <label>Tayyor dataset tanlang:</label>
            <select id="datasetSelect" onchange="loadPreset(this.value)">
                <option value="housing" selected>🏠 Ko'chmas mulk (Maydon vs Narx)</option>
                <option value="study">🎓 Talaba bali (Soat vs Imtihon)</option>
                <option value="salary">💻 IT Maosh (Tajriba vs Maosh $)</option>
                <option value="braking">🚗 Tormoz masofasi (Kvadratik)</option>
            </select>

            <label>Regressiya darajasi (Polinom):</label>
            <div class="deg-group">
                <button class="deg-btn active" id="deg1" onclick="setDegree(1)">Chiziqli (1)</button>
                <button class="deg-btn" id="deg2" onclick="setDegree(2)">Kvadrat (2)</button>
                <button class="deg-btn" id="deg3" onclick="setDegree(3)">Kubik (3)</button>
            </div>

            <label class="checkbox-line">
                <input type="checkbox" id="chkResiduals" checked onchange="drawPlot()">
                Xatolik kesmalarini (Residuals) ko'rsatish
            </label>
        </div>

        <!-- 2-karta: Bashorat (Prediction) -->
        <div class="card">
            <div class="card-title">🔮 Machine Learning Bashorat</div>
            <label id="lblPredInput">Yangi X qiymatini kiriting:</label>
            <div class="predict-row">
                <input type="number" id="predX" step="any" value="75" oninput="runPredict()">
                <button class="btn btn-green" onclick="runPredict()">Hisoblash</button>
            </div>
            <div class="predict-result" id="predOut">Bashorat: —</div>
        </div>

        <!-- 3-karta: Metrikalar -->
        <div class="card">
            <div class="card-title">📊 Model Aniqligi va Formulalar</div>
            <div class="eq-box">
                <div class="eq" id="valEq">y = ...</div>
                <div class="sub" id="valQuality">Holati: ...</div>
            </div>
            <div class="info-row"><span>R² (Aniqlik darajasi):</span><span class="info-val" id="valR2" style="color:#34d399">—</span></div>
            <div class="info-row"><span>RMSE (O'rtacha og'ish):</span><span class="info-val" id="valRMSE">—</span></div>
            <div class="info-row"><span>MSE (Kvadratik xatolik):</span><span class="info-val" id="valMSE">—</span></div>
            <div class="info-row"><span>MAE (Absolyut xatolik):</span><span class="info-val" id="valMAE">—</span></div>
            <div class="info-row"><span>Korrelyatsiya (r):</span><span class="info-val" id="valCorr" style="color:#60a5fa">—</span></div>
            <div class="info-row"><span>Nuqtalar soni (n):</span><span class="info-val" id="valN">—</span></div>
        </div>
    </div>

    <!-- O'ng tomon: Grafik -->
    <div class="plot-card">
        <div class="plot-header">
            <span id="plotTitle">Trend chizig'i va Ma'lumot nuqtalari</span>
            <span style="font-size:11px; color: var(--text-muted)">💡 Grafik ichiga sichqoncha bilan bosing — yangi nuqta qo'shiladi!</span>
        </div>
        <div class="plot-wrap">
            <canvas id="regCanvas"></canvas>
        </div>
    </div>
</main>

<!-- Normal Tenglama Modali -->
<div class="modal" id="matModal">
    <div class="modal-content">
        <button class="modal-close" onclick="document.getElementById('matModal').style.display='none'">&times;</button>
        <h3>📐 Chiziqli Algebra: Normal Tenglamalar</h3>
        <p style="font-size:12px; color:var(--text-muted); margin-top:4px;">Formula: <b>(Xᵀ · X) · β = Xᵀ · y</b>  ⇒  <b>β = (Xᵀ · X)⁻¹ · Xᵀ · y</b></p>
        <h4 style="margin-top:12px; color:#38bdf8; font-size:13px;">1. Gram matritsasi (Xᵀ · X):</h4>
        <pre id="preXtX"></pre>
        <h4 style="color:#34d399; font-size:13px;">2. O'ng tomon vektori (Xᵀ · y):</h4>
        <pre id="preXty"></pre>
        <h4 style="color:#fbbf24; font-size:13px;">3. Topilgan koeffitsiyentlar vektori β:</h4>
        <pre id="preBeta"></pre>
    </div>
</div>

<script>
    let state = { x: [], y: [], meta: {}, degree: 1, metrics: null, curve_x: [], curve_y: [], predPoint: null };
    let canvas, ctx;
    let plotBounds = { padL: 65, padR: 30, padT: 30, padB: 55, xMin: 0, xMax: 100, yMin: 0, yMax: 100 };

    window.onload = function() {
        canvas = document.getElementById('regCanvas');
        ctx = canvas.getContext('2d');
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        canvas.addEventListener('click', onCanvasClick);
        loadPreset('housing');
    };

    function resizeCanvas() {
        canvas.width = canvas.parentElement.clientWidth - 20;
        canvas.height = canvas.parentElement.clientHeight - 20;
        drawPlot();
    }

    function loadPreset(name) {
        fetch(`/api/preset?name=${name}&degree=${state.degree}`)
            .then(r => r.json())
            .then(applyResponse);
    }

    function resetPreset() {
        loadPreset(document.getElementById('datasetSelect').value);
    }

    function setDegree(d) {
        state.degree = d;
        [1,2,3].forEach(i => document.getElementById('deg'+i).classList.toggle('active', i === d));
        refit();
    }

    function refit() {
        fetch('/api/fit', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ x: state.x, y: state.y, degree: state.degree, meta: state.meta })
        }).then(r => r.json()).then(applyResponse);
    }

    function applyResponse(data) {
        state.x = data.x;
        state.y = data.y;
        state.meta = data.meta;
        state.metrics = data.metrics;
        state.curve_x = data.curve_x;
        state.curve_y = data.curve_y;

        document.getElementById('plotTitle').innerText = data.meta.title || 'Regressiya grafigi';
        document.getElementById('lblPredInput').innerText = `Yangi ${data.meta.x_label || 'X'} qiymati:`;
        document.getElementById('valEq').innerText = data.metrics.equation;
        document.getElementById('valQuality').innerText = data.metrics.quality;
        document.getElementById('valR2').innerText = `${data.metrics.r2.toFixed(4)} (${data.metrics.r2_percent.toFixed(1)}%)`;
        document.getElementById('valRMSE').innerText = `${data.metrics.rmse.toFixed(3)} ${data.meta.y_unit || ''}`;
        document.getElementById('valMSE').innerText = data.metrics.mse.toFixed(3);
        document.getElementById('valMAE').innerText = data.metrics.mae.toFixed(3);
        document.getElementById('valCorr').innerText = data.metrics.correlation.toFixed(4);
        document.getElementById('valN').innerText = data.metrics.n;

        // O'rtacha X ni bashorat maydoniga qo'yish
        const midX = ((Math.min(...state.x) + Math.max(...state.x)) / 2).toFixed(1);
        document.getElementById('predX').value = midX;
        runPredict();
    }

    function runPredict() {
        const xVal = parseFloat(document.getElementById('predX').value);
        if (isNaN(xVal)) return;
        fetch('/api/predict', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ x: xVal })
        }).then(r => r.json()).then(res => {
            state.predPoint = { x: xVal, y: res.y_pred };
            const unit = state.meta.y_unit ? ' ' + state.meta.y_unit : '';
            document.getElementById('predOut').innerText = `Bashorat: ${res.y_pred.toFixed(2)}${unit}`;
            drawPlot();
        });
    }

    function uploadCSV(ev) {
        const file = ev.target.files[0];
        if (!file) return;
        const fd = new FormData();
        fd.append('file', file);
        fd.append('degree', state.degree);
        fetch('/api/upload_csv', { method: 'POST', body: fd })
            .then(r => r.json())
            .then(data => {
                if (data.error) { alert(data.error); return; }
                applyResponse(data);
            });
    }

    function showMatrices() {
        fetch('/api/matrices').then(r => r.json()).then(m => {
            document.getElementById('preXtX').innerText = m.XtX;
            document.getElementById('preXty').innerText = m.Xty;
            document.getElementById('preBeta').innerText = m.beta;
            document.getElementById('matModal').style.display = 'flex';
        });
    }

    function onCanvasClick(ev) {
        if (!state.x.length) return;
        const rect = canvas.getBoundingClientRect();
        const px = ev.clientX - rect.left;
        const py = ev.clientY - rect.top;
        const b = plotBounds;
        const plotW = canvas.width - b.padL - b.padR;
        const plotH = canvas.height - b.padT - b.padB;
        if (px < b.padL || px > canvas.width - b.padR || py < b.padT || py > canvas.height - b.padB) return;

        const dataX = b.xMin + ((px - b.padL) / plotW) * (b.xMax - b.xMin);
        const dataY = b.yMax - ((py - b.padT) / plotH) * (b.yMax - b.yMin);
        state.x.push(parseFloat(dataX.toFixed(2)));
        state.y.push(parseFloat(dataY.toFixed(2)));
        refit();
    }

    function drawPlot() {
        if (!ctx || !state.x.length) return;
        const W = canvas.width, H = canvas.height;
        ctx.clearRect(0, 0, W, H);

        const allX = [...state.x, ...state.curve_x, ...(state.predPoint ? [state.predPoint.x] : [])];
        const allY = [...state.y, ...state.curve_y, ...(state.predPoint ? [state.predPoint.y] : [])];
        let xMin = Math.min(...allX), xMax = Math.max(...allX);
        let yMin = Math.min(...allY), yMax = Math.max(...allY);
        const dx = (xMax - xMin) || 1, dy = (yMax - yMin) || 1;
        xMin -= dx * 0.08; xMax += dx * 0.08;
        yMin -= dy * 0.1; yMax += dy * 0.1;

        plotBounds = { padL: 65, padR: 30, padT: 28, padB: 50, xMin, xMax, yMin, yMax };
        const plotW = W - plotBounds.padL - plotBounds.padR;
        const plotH = H - plotBounds.padT - plotBounds.padB;

        const mapX = v => plotBounds.padL + ((v - xMin) / (xMax - xMin)) * plotW;
        const mapY = v => plotBounds.padT + plotH - ((v - yMin) / (yMax - yMin)) * plotH;

        // Grid chiziqlar
        ctx.strokeStyle = 'rgba(148,163,184,0.12)';
        ctx.lineWidth = 1;
        ctx.fillStyle = '#94a3b8';
        ctx.font = '11px JetBrains Mono, monospace';
        for (let i = 0; i <= 5; i++) {
            const gx = xMin + (i / 5) * (xMax - xMin);
            const px = mapX(gx);
            ctx.beginPath(); ctx.moveTo(px, plotBounds.padT); ctx.lineTo(px, H - plotBounds.padB); ctx.stroke();
            ctx.textAlign = 'center';
            ctx.fillText(gx.toFixed(1), px, H - plotBounds.padB + 18);

            const gy = yMin + (i / 5) * (yMax - yMin);
            const py = mapY(gy);
            ctx.beginPath(); ctx.moveTo(plotBounds.padL, py); ctx.lineTo(W - plotBounds.padR, py); ctx.stroke();
            ctx.textAlign = 'right';
            ctx.fillText(gy.toFixed(1), plotBounds.padL - 8, py + 4);
        }

        // O'q nomlari
        ctx.fillStyle = '#cbd5e1';
        ctx.font = 'bold 12px Plus Jakarta Sans, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(state.meta.x_label || 'X', plotBounds.padL + plotW / 2, H - 10);
        ctx.save();
        ctx.translate(18, plotBounds.padT + plotH / 2);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText(state.meta.y_label || 'Y', 0, 0);
        ctx.restore();

        // Qoldiqlar (Residuals) kesmalari
        if (document.getElementById('chkResiduals').checked && state.metrics && state.metrics.y_pred) {
            ctx.strokeStyle = 'rgba(244, 63, 94, 0.55)';
            ctx.setLineDash([4, 4]);
            ctx.lineWidth = 1.5;
            for (let i = 0; i < state.x.length; i++) {
                ctx.beginPath();
                ctx.moveTo(mapX(state.x[i]), mapY(state.y[i]));
                ctx.lineTo(mapX(state.x[i]), mapY(state.metrics.y_pred[i]));
                ctx.stroke();
            }
            ctx.setLineDash([]);
        }

        // Trend chizig'i (Regression line)
        if (state.curve_x.length > 1) {
            ctx.beginPath();
            ctx.moveTo(mapX(state.curve_x[0]), mapY(state.curve_y[0]));
            for (let i = 1; i < state.curve_x.length; i++) {
                ctx.lineTo(mapX(state.curve_x[i]), mapY(state.curve_y[i]));
            }
            ctx.strokeStyle = '#10b981';
            ctx.lineWidth = 3;
            ctx.stroke();
        }

        // Haqiqiy ma'lumot nuqtalari
        for (let i = 0; i < state.x.length; i++) {
            const px = mapX(state.x[i]), py = mapY(state.y[i]);
            ctx.beginPath();
            ctx.arc(px, py, 5.5, 0, 2 * Math.PI);
            ctx.fillStyle = '#3b82f6';
            ctx.fill();
            ctx.lineWidth = 2;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();
        }

        // Bashorat nuqtasi (sariq yulduz/doira)
        if (state.predPoint) {
            const px = mapX(state.predPoint.x), py = mapY(state.predPoint.y);
            ctx.beginPath();
            ctx.arc(px, py, 9, 0, 2 * Math.PI);
            ctx.fillStyle = 'rgba(245, 158, 11, 0.28)';
            ctx.fill();
            ctx.beginPath();
            ctx.arc(px, py, 6.5, 0, 2 * Math.PI);
            ctx.fillStyle = '#f59e0b';
            ctx.fill();
            ctx.lineWidth = 2.5;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();
        }
    }
</script>

</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_PAGE)


@app.route('/api/preset')
def api_preset():
    name = request.args.get('name', 'housing')
    degree = int(request.args.get('degree', 1))
    x, y, meta = LeastSquaresEngine.get_preset_dataset(name)
    engine.set_data(x, y, meta)
    metrics = engine.fit(degree=degree)
    cx, cy = engine.get_curve_points()
    return jsonify({'x': x, 'y': y, 'meta': meta, 'metrics': metrics, 'curve_x': cx, 'curve_y': cy})


@app.route('/api/fit', methods=['POST'])
def api_fit():
    data = request.get_json() or {}
    x = data.get('x', [])
    y = data.get('y', [])
    degree = int(data.get('degree', 1))
    meta = data.get('meta', engine.meta)
    engine.set_data(x, y, meta)
    metrics = engine.fit(degree=degree)
    cx, cy = engine.get_curve_points()
    return jsonify({'x': list(engine.x), 'y': list(engine.y), 'meta': engine.meta, 'metrics': metrics, 'curve_x': cx, 'curve_y': cy})


@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json() or {}
    x_val = float(data.get('x', 0.0))
    y_pred = engine.predict(x_val)
    return jsonify({'x': x_val, 'y_pred': y_pred})


@app.route('/api/matrices')
def api_matrices():
    return jsonify(engine.get_matrices_text())


@app.route('/api/upload_csv', methods=['POST'])
def api_upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'CSV fayl topilmadi'}), 400
    f = request.files['file']
    degree = int(request.form.get('degree', 1))
    try:
        content = f.read().decode('utf-8', errors='ignore')
        reader = csv.reader(io.StringIO(content))
        rows = list(reader)
        x_vals, y_vals = [], []
        x_lbl, y_lbl = 'X', 'Y'
        for idx, row in enumerate(rows):
            if len(row) < 2:
                continue
            try:
                xv = float(row[0].strip())
                yv = float(row[1].strip())
                x_vals.append(xv)
                y_vals.append(yv)
            except ValueError:
                if idx == 0:
                    x_lbl, y_lbl = row[0].strip(), row[1].strip()
        if len(x_vals) < 2:
            return jsonify({'error': 'CSV faylda kamida 2 ta raqamli qator (X, Y) bo\'lishi kerak!'}), 400
        meta = {'title': f"CSV Dataset: {f.filename}", 'x_label': x_lbl, 'y_label': y_lbl, 'x_unit': '', 'y_unit': ''}
        engine.set_data(x_vals, y_vals, meta)
        metrics = engine.fit(degree=degree)
        cx, cy = engine.get_curve_points()
        return jsonify({'x': x_vals, 'y': y_vals, 'meta': meta, 'metrics': metrics, 'curve_x': cx, 'curve_y': cy})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    print("=" * 65)
    print(" Least Squares ML Studio Web Server ishga tushdi!")
    print(" Brauzerda oching: http://127.0.0.1:5002")
    print("=" * 65)
    app.run(host='127.0.0.1', port=5002, debug=False)
