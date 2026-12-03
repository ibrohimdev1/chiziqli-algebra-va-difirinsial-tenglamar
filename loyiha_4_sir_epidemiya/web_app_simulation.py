"""
web_app_simulation.py
=====================
TIU PBL 4-Loyiha: Kompyuter simulyatsiyasi (SIR Epidemiya & Logistik Populyatsiya).
Eyler va 4-tartibli Runge-Kutta (RK4) usullari bilan grafik veb-dastur.
Port: http://127.0.0.1:5003
"""

from flask import Flask, render_template_string, jsonify, request
from ode_engine import ODESimulationEngine

app = Flask(__name__)
engine = ODESimulationEngine()

HTML_PAGE = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ODE Simulyatsiya Lab (SIR & Populyatsiya) — TIU PBL 4-Loyiha</title>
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
            --accent-red: #ef4444;
            --accent-amber: #f59e0b;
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
            background: linear-gradient(135deg, #ef4444, #f59e0b);
            display: flex; align-items: center; justify-content: center;
            font-size: 20px; font-weight: 800;
        }
        .brand h1 { font-size: 18px; font-weight: 800; }
        .brand p { font-size: 11px; color: var(--text-muted); }

        .mode-tabs { display: flex; gap: 8px; }
        .tab-btn {
            background: #1c2740; border: 1px solid var(--border); color: #cbd5e1;
            padding: 8px 16px; border-radius: 8px; font-size: 12px; font-weight: 700;
            cursor: pointer; font-family: inherit; transition: all 0.2s;
        }
        .tab-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }

        main {
            flex: 1; display: grid; grid-template-columns: 380px 1fr;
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
        .slider-row { margin-bottom: 11px; }
        .slider-top {
            display: flex; justify-content: space-between; font-size: 12px;
            margin-bottom: 4px; color: var(--text-muted);
        }
        .slider-top b { font-family: var(--font-mono); color: #38bdf8; }
        input[type="range"] {
            width: 100%; height: 6px; border-radius: 3px; background: #22304d;
            outline: none; -webkit-appearance: none; cursor: pointer;
        }
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none; width: 17px; height: 17px; border-radius: 50%;
            background: #3b82f6; border: 2px solid #fff;
        }
        .badge {
            background: linear-gradient(135deg, rgba(239,68,68,0.14), rgba(245,158,11,0.12));
            border: 1px solid rgba(239,68,68,0.4);
            border-radius: 10px; padding: 12px; text-align: center; margin-bottom: 10px;
        }
        .badge h2 { font-family: var(--font-mono); font-size: 20px; font-weight: 800; color: #f87171; }
        .badge p { font-size: 11px; color: #cbd5e1; margin-top: 3px; }
        .info-row {
            display: flex; justify-content: space-between; padding: 6px 0;
            font-size: 12.5px; border-bottom: 1px solid rgba(255,255,255,0.04);
        }
        .info-row:last-child { border-bottom: none; }
        .info-row span:first-child { color: var(--text-muted); }
        .info-val { font-family: var(--font-mono); font-weight: 700; }

        .preset-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 6px; }
        .btn-mini {
            background: #1c2740; border: 1px solid var(--border); color: #e2e8f0;
            padding: 6px 4px; border-radius: 6px; font-size: 11px; font-weight: 700;
            cursor: pointer; font-family: inherit;
        }
        .btn-mini:hover { background: #2563eb; }

        .chart-card {
            background: #060a12; border: 1px solid var(--border);
            border-radius: 12px; display: flex; flex-direction: column;
            overflow: hidden; height: calc(100vh - 110px);
        }
        .chart-header {
            background: var(--card-bg); padding: 10px 18px;
            border-bottom: 1px solid var(--border);
            display: flex; justify-content: space-between; align-items: center;
            flex-wrap: wrap; gap: 8px;
        }
        .legend { display: flex; gap: 14px; font-size: 12px; font-weight: 600; flex-wrap: wrap; }
        .leg-item { display: flex; align-items: center; gap: 6px; }
        .dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
        .dash { width: 16px; height: 3px; border-top: 2px dashed; display: inline-block; }
        .chart-wrap { flex: 1; padding: 10px; }
        #simCanvas { width: 100%; height: 100%; }
        .formula-note {
            font-family: var(--font-mono); font-size: 11px; color: #93c5fd;
            background: #090d16; border: 1px solid var(--border);
            border-radius: 8px; padding: 9px; line-height: 1.5; margin-top: 8px;
        }
    </style>
</head>
<body>

<header>
    <div class="brand">
        <div class="logo">🦠</div>
        <div>
            <h1>ODE Simulyatsiya Lab (Eyler & RK4)</h1>
            <p>TIU PBL 4-Loyiha: Differensial tenglamalar orqali SIR epidemiya va Logistik populyatsiya</p>
        </div>
    </div>
    <div class="mode-tabs">
        <button class="tab-btn active" id="tabSIR" onclick="switchMode('sir')">🦠 SIR Epidemiya Modeli</button>
        <button class="tab-btn" id="tabLog" onclick="switchMode('logistic')">🌱 Logistik Populyatsiya</button>
    </div>
</header>

<main>
    <div class="sidebar">
        <!-- SIR Parametrlari -->
        <div class="card" id="panelSIR">
            <div class="card-title">🎛️ SIR Epidemiya Parametrlari</div>

            <div class="slider-row">
                <div class="slider-top"><span>Yuqtirish tezligi (β):</span><b id="vBeta">0.35</b></div>
                <input type="range" id="sBeta" min="0.05" max="1.00" step="0.01" value="0.35" oninput="updateSIR()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Tuzalish tezligi (γ):</span><b id="vGamma">0.10</b></div>
                <input type="range" id="sGamma" min="0.02" max="0.50" step="0.01" value="0.10" oninput="updateSIR()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Boshlang'ich kasallar (I₀):</span><b id="vI0">50</b></div>
                <input type="range" id="sI0" min="5" max="1000" step="5" value="50" oninput="updateSIR()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Vaqt qadami (h — kun):</span><b id="vH">2.0</b></div>
                <input type="range" id="sH" min="0.2" max="6.0" step="0.2" value="2.0" oninput="updateSIR()">
            </div>
            <label style="font-size:12px; color:#cbd5e1; display:flex; align-items:center; gap:6px; cursor:pointer; margin-top:4px;">
                <input type="checkbox" id="chkEulerSIR" checked onchange="drawChart()">
                Eyler usulini (punktir) RK4 bilan solishtirish
            </label>
            <div class="preset-row">
                <button class="btn-mini" onclick="setSIRPreset(0.35, 0.10)">Oddiy gripp</button>
                <button class="btn-mini" onclick="setSIRPreset(0.65, 0.10)">Tez tarqalish</button>
                <button class="btn-mini" onclick="setSIRPreset(0.12, 0.18)">Karantin (R₀&lt;1)</button>
            </div>
            <div class="formula-note">
                dS/dt = -β·S·I/N<br>
                dI/dt =  β·S·I/N - γ·I<br>
                dR/dt =  γ·I
            </div>
        </div>

        <!-- Logistik Parametrlar -->
        <div class="card" id="panelLog" style="display:none;">
            <div class="card-title">🌱 Logistik Populyatsiya Parametrlari</div>

            <div class="slider-row">
                <div class="slider-top"><span>O'sish sur'ati (r):</span><b id="vR">0.25</b></div>
                <input type="range" id="sR" min="0.05" max="0.80" step="0.01" value="0.25" oninput="updateLogistic()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Maksimal sig'im (K):</span><b id="vK">1000</b></div>
                <input type="range" id="sK" min="200" max="5000" step="100" value="1000" oninput="updateLogistic()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Boshlang'ich soni (P₀):</span><b id="vP0">50</b></div>
                <input type="range" id="sP0" min="10" max="500" step="10" value="50" oninput="updateLogistic()">
            </div>
            <div class="slider-row">
                <div class="slider-top"><span>Vaqt qadami (h):</span><b id="vHL">2.5</b></div>
                <input type="range" id="sHL" min="0.2" max="5.0" step="0.1" value="2.5" oninput="updateLogistic()">
            </div>
            <div class="formula-note">
                dP/dt = r · P · (1 - P / K)<br>
                RK4 xatolik ~ O(h⁴) | Eyler ~ O(h)
            </div>
        </div>

        <!-- Natijalar kartasi -->
        <div class="card">
            <div class="card-title">📊 Simulyatsiya Natijalari</div>
            <div class="badge" id="summaryBadge">
                <h2 id="badgeTitle">R₀ = 3.50</h2>
                <p id="badgeSub">Epidemiya avj oladi</p>
            </div>
            <div id="statsList"></div>
        </div>
    </div>

    <!-- Grafik -->
    <div class="chart-card">
        <div class="chart-header">
            <span id="chartTitle" style="font-size:13px; font-weight:700;">SIR Epidemiya Dinamikasi (10,000 aholi, 120 kun)</span>
            <div class="legend" id="chartLegend"></div>
        </div>
        <div class="chart-wrap">
            <canvas id="simCanvas"></canvas>
        </div>
    </div>
</main>

<script>
    let mode = 'sir';
    let simData = null;
    let canvas, ctx;

    window.onload = function() {
        canvas = document.getElementById('simCanvas');
        ctx = canvas.getContext('2d');
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        updateSIR();
    };

    function resizeCanvas() {
        canvas.width = canvas.parentElement.clientWidth - 20;
        canvas.height = canvas.parentElement.clientHeight - 20;
        drawChart();
    }

    function switchMode(newMode) {
        mode = newMode;
        document.getElementById('tabSIR').classList.toggle('active', mode === 'sir');
        document.getElementById('tabLog').classList.toggle('active', mode === 'logistic');
        document.getElementById('panelSIR').style.display = mode === 'sir' ? 'block' : 'none';
        document.getElementById('panelLog').style.display = mode === 'logistic' ? 'block' : 'none';
        if (mode === 'sir') updateSIR(); else updateLogistic();
    }

    function setSIRPreset(b, g) {
        document.getElementById('sBeta').value = b;
        document.getElementById('sGamma').value = g;
        updateSIR();
    }

    function updateSIR() {
        const beta = parseFloat(document.getElementById('sBeta').value);
        const gamma = parseFloat(document.getElementById('sGamma').value);
        const I0 = parseFloat(document.getElementById('sI0').value);
        const h = parseFloat(document.getElementById('sH').value);

        document.getElementById('vBeta').innerText = beta.toFixed(2);
        document.getElementById('vGamma').innerText = gamma.toFixed(2);
        document.getElementById('vI0').innerText = I0;
        document.getElementById('vH').innerText = h.toFixed(1);

        fetch('/api/simulate_sir', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ N: 10000, I0, beta, gamma, days: 120, h })
        }).then(r => r.json()).then(data => {
            simData = data;
            const s = data.summary;
            document.getElementById('badgeTitle').innerText = `R₀ = ${s.R0.toFixed(2)}`;
            document.getElementById('badgeTitle').style.color = s.R0 > 1 ? '#f87171' : '#34d399';
            document.getElementById('badgeSub').innerText = s.status;
            document.getElementById('chartTitle').innerText = `SIR Epidemiya Dinamikasi (N = 10,000 kishi, h = ${h} kun)`;
            document.getElementById('chartLegend').innerHTML = `
                <span class="leg-item"><span class="dot" style="background:#3b82f6"></span>S(t) Sog'lom (RK4)</span>
                <span class="leg-item"><span class="dot" style="background:#ef4444"></span>I(t) Kasal (RK4)</span>
                <span class="leg-item"><span class="dot" style="background:#10b981"></span>R(t) Tuzalgan (RK4)</span>
                <span class="leg-item"><span class="dash" style="border-color:#f59e0b"></span>I(t) Eyler usuli</span>
            `;
            document.getElementById('statsList').innerHTML = `
                <div class="info-row"><span>Pik kasallanish kuni:</span><span class="info-val">${s.peak_day.toFixed(1)}-kun</span></div>
                <div class="info-row"><span>Pik kasallar soni:</span><span class="info-val" style="color:#f87171">${Math.round(s.peak_infected)} (${s.peak_infected_pct.toFixed(1)}%)</span></div>
                <div class="info-row"><span>Jami tuzalganlar:</span><span class="info-val" style="color:#34d399">${Math.round(s.final_recovered)} (${s.final_recovered_pct.toFixed(1)}%)</span></div>
                <div class="info-row"><span>Sog'lom qolganlar:</span><span class="info-val">${Math.round(s.final_susceptible)}</span></div>
                <div class="info-row"><span>Eyler vs RK4 max farq:</span><span class="info-val" style="color:#fbbf24">${s.max_euler_rk4_diff.toFixed(1)} kishi</span></div>
            `;
            drawChart();
        });
    }

    function updateLogistic() {
        const r = parseFloat(document.getElementById('sR').value);
        const K = parseFloat(document.getElementById('sK').value);
        const P0 = parseFloat(document.getElementById('sP0').value);
        const h = parseFloat(document.getElementById('sHL').value);

        document.getElementById('vR').innerText = r.toFixed(2);
        document.getElementById('vK').innerText = K;
        document.getElementById('vP0').innerText = P0;
        document.getElementById('vHL').innerText = h.toFixed(1);

        fetch('/api/simulate_logistic', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ P0, r, K, t_end: 40, h })
        }).then(r => r.json()).then(data => {
            simData = data;
            const s = data.summary;
            document.getElementById('badgeTitle').innerText = `RK4 ${Math.round(s.accuracy_gain)}× aniqroq!`;
            document.getElementById('badgeTitle').style.color = '#34d399';
            document.getElementById('badgeSub').innerText = `Aniq analitik yechimga nisbatan (qadam h = ${h})`;
            document.getElementById('chartTitle').innerText = `Logistik Populyatsiya O'sishi: Eyler vs RK4 vs Aniq Yechim`;
            document.getElementById('chartLegend').innerHTML = `
                <span class="leg-item"><span class="dot" style="background:#ffffff"></span>Aniq Analitik Yechim</span>
                <span class="leg-item"><span class="dot" style="background:#10b981"></span>Runge-Kutta (RK4)</span>
                <span class="leg-item"><span class="dash" style="border-color:#f59e0b"></span>Eyler Usuli (O(h))</span>
            `;
            document.getElementById('statsList').innerHTML = `
                <div class="info-row"><span>Maksimal sig'im (K):</span><span class="info-val">${s.K}</span></div>
                <div class="info-row"><span>Yakuniy populyatsiya:</span><span class="info-val" style="color:#34d399">${s.final_P.toFixed(1)}</span></div>
                <div class="info-row"><span>Eng tez o'sish vaqti (K/2):</span><span class="info-val">${s.t_half.toFixed(2)}</span></div>
                <div class="info-row"><span>Eyler max xatoligi:</span><span class="info-val" style="color:#f87171">${s.euler_max_err.toFixed(3)}</span></div>
                <div class="info-row"><span>RK4 max xatoligi:</span><span class="info-val" style="color:#34d399">${s.rk4_max_err.toFixed(5)}</span></div>
            `;
            drawChart();
        });
    }

    function drawChart() {
        if (!ctx || !simData) return;
        const W = canvas.width, H = canvas.height;
        ctx.clearRect(0, 0, W, H);

        const padL = 70, padR = 26, padT = 26, padB = 46;
        const pW = W - padL - padR, pH = H - padT - padB;

        const ts = simData.t;
        const tMax = ts[ts.length - 1] || 1;
        const yMax = mode === 'sir' ? simData.params.N * 1.05 : simData.params.K * 1.12;

        const mx = v => padL + (v / tMax) * pW;
        const my = v => padT + pH - (Math.max(0, v) / yMax) * pH;

        // Grid
        ctx.strokeStyle = 'rgba(148,163,184,0.12)';
        ctx.fillStyle = '#94a3b8';
        ctx.font = '11px JetBrains Mono, monospace';
        for (let i = 0; i <= 5; i++) {
            const tv = (i / 5) * tMax;
            const px = mx(tv);
            ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
            ctx.textAlign = 'center';
            ctx.fillText(tv.toFixed(0), px, H - padB + 18);

            const yv = (i / 5) * yMax;
            const py = my(yv);
            ctx.beginPath(); ctx.moveTo(padL, py); ctx.lineTo(W - padR, py); ctx.stroke();
            ctx.textAlign = 'right';
            ctx.fillText(Math.round(yv), padL - 8, py + 4);
        }

        // O'q nomlari
        ctx.fillStyle = '#cbd5e1';
        ctx.font = 'bold 12px Plus Jakarta Sans, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(mode === 'sir' ? 'Vaqt (kunlar)' : 'Vaqt (t)', padL + pW / 2, H - 8);

        function drawLine(arr, color, width, dashed) {
            ctx.beginPath();
            ctx.setLineDash(dashed ? [6, 5] : []);
            ctx.strokeStyle = color;
            ctx.lineWidth = width;
            for (let i = 0; i < ts.length; i++) {
                const x = mx(ts[i]), y = my(arr[i]);
                if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }
            ctx.stroke();
            ctx.setLineDash([]);
        }

        if (mode === 'sir') {
            drawLine(simData.rk4.S, '#3b82f6', 3, false);
            drawLine(simData.rk4.I, '#ef4444', 3.2, false);
            drawLine(simData.rk4.R, '#10b981', 3, false);
            if (document.getElementById('chkEulerSIR').checked) {
                drawLine(simData.euler.I, '#f59e0b', 2.2, true);
            }
        } else {
            // Sig'im chizig'i K
            ctx.beginPath();
            ctx.setLineDash([4, 4]);
            ctx.strokeStyle = 'rgba(148,163,184,0.45)';
            ctx.moveTo(padL, my(simData.params.K));
            ctx.lineTo(W - padR, my(simData.params.K));
            ctx.stroke();
            ctx.setLineDash([]);

            drawLine(simData.exact, '#ffffff', 4, false);
            drawLine(simData.rk4, '#10b981', 2.4, false);
            drawLine(simData.euler, '#f59e0b', 2.5, true);
        }
    }
</script>

</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_PAGE)


@app.route('/api/simulate_sir', methods=['POST'])
def api_simulate_sir():
    d = request.get_json() or {}
    res = engine.simulate_sir(
        N=d.get('N', 10000),
        I0=d.get('I0', 50),
        beta=d.get('beta', 0.35),
        gamma=d.get('gamma', 0.10),
        days=d.get('days', 120),
        h=d.get('h', 2.0)
    )
    return jsonify(res)


@app.route('/api/simulate_logistic', methods=['POST'])
def api_simulate_logistic():
    d = request.get_json() or {}
    res = engine.simulate_logistic(
        P0=d.get('P0', 50),
        r=d.get('r', 0.25),
        K=d.get('K', 1000),
        t_end=d.get('t_end', 40),
        h=d.get('h', 2.5)
    )
    return jsonify(res)


if __name__ == '__main__':
    print("=" * 65)
    print(" ODE Simulyatsiya Lab (SIR & Populyatsiya) ishga tushdi!")
    print(" Brauzerda oching: http://127.0.0.1:5003")
    print("=" * 65)
    app.run(host='127.0.0.1', port=5003, debug=False)
