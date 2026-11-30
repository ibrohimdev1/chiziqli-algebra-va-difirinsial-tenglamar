"""
web_app_pagerank.py
===================
TIU PBL 2-Loyiha: Google PageRank Algoritmi & Veb-tarmoq Simulyatori.
Chiziqli algebra (Xos sonlar va xos vektorlar) asosida ishlaydi.
Port: http://127.0.0.1:5001
"""

from flask import Flask, render_template_string, jsonify, request
import numpy as np
import json
from pagerank_engine import PageRankEngine

app = Flask(__name__)

engine = PageRankEngine(damping_factor=0.85)
current_nodes, current_links = PageRankEngine.get_preset_network("google_mini")
engine.set_network(current_nodes, current_links)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Google PageRank Simulyatori — TIU PBL 2-Loyiha</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0a0e17;
            --card-bg: #121826;
            --border: #1e293b;
            --primary: #3b82f6;
            --accent-green: #10b981;
            --accent-purple: #8b5cf6;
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
            background: rgba(18, 24, 38, 0.9);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid var(--border);
            padding: 14px 24px;
            display: flex; align-items: center; justify-content: space-between;
        }
        .brand { display: flex; align-items: center; gap: 12px; }
        .logo {
            width: 40px; height: 40px; border-radius: 10px;
            background: linear-gradient(135deg, #3b82f6, #ec4899);
            display: flex; align-items: center; justify-content: center;
            font-size: 22px; font-weight: 800;
        }
        .brand-text h1 { font-size: 18px; font-weight: 800; }
        .brand-text p { font-size: 11px; color: var(--text-muted); }

        .toolbar { display: flex; gap: 10px; align-items: center; }
        .btn {
            background: var(--primary); color: white; border: none;
            padding: 8px 14px; border-radius: 8px; font-size: 12px;
            font-weight: 700; cursor: pointer; transition: all 0.2s;
            display: inline-flex; align-items: center; gap: 6px;
        }
        .btn:hover { opacity: 0.9; transform: translateY(-1px); }
        .btn-sec { background: #1e293b; border: 1px solid #334155; }
        .btn-sec:hover { background: #283548; }

        main {
            flex: 1; display: grid; grid-template-columns: 360px 1fr;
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

        .slider-wrap { margin-bottom: 12px; }
        .slider-label {
            display: flex; justify-content: space-between; font-size: 12px;
            margin-bottom: 6px; color: var(--text-muted);
        }
        .slider-val { font-family: var(--font-mono); font-weight: 700; color: #38bdf8; }
        input[type="range"] {
            width: 100%; height: 6px; background: #1e293b; border-radius: 3px;
            outline: none; -webkit-appearance: none;
        }
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%;
            background: #3b82f6; cursor: pointer; border: 2px solid #fff;
        }

        .preset-select {
            width: 100%; padding: 8px; background: #1e293b; border: 1px solid #334155;
            color: #fff; border-radius: 6px; font-size: 12px; font-weight: 600;
            outline: none; margin-bottom: 12px;
        }

        .math-badge {
            background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.3);
            border-radius: 8px; padding: 10px; font-family: var(--font-mono); font-size: 11px;
            color: #93c5fd; margin-top: 8px; line-height: 1.5;
        }

        /* O'ng tomon: Graf va Jadval */
        .content-area {
            display: grid; grid-template-rows: 1fr 340px; gap: 16px;
            height: calc(100vh - 110px);
        }
        .graph-card {
            background: #060a12; border: 1px solid var(--border);
            border-radius: 12px; position: relative; overflow: hidden;
            display: flex; flex-direction: column;
        }
        .graph-header {
            position: absolute; top: 12px; left: 16px; z-index: 10;
            background: rgba(18, 24, 38, 0.85); backdrop-filter: blur(6px);
            border: 1px solid var(--border); padding: 6px 12px; border-radius: 8px;
            font-size: 12px; font-weight: 700;
        }
        #networkCanvas { width: 100%; height: 100%; cursor: grab; }

        .table-card {
            background: var(--card-bg); border: 1px solid var(--border);
            border-radius: 12px; padding: 14px; overflow-y: auto;
        }
        table {
            width: 100%; border-collapse: collapse; font-size: 12px;
        }
        th {
            text-align: left; padding: 8px; color: var(--text-muted);
            border-bottom: 1px solid var(--border); font-size: 11px; text-transform: uppercase;
        }
        td {
            padding: 8px; border-bottom: 1px solid rgba(255,255,255,0.04);
            font-family: var(--font-mono);
        }
        .site-name-td { font-family: var(--font-main); font-weight: 700; color: #fff; }
        .score-bar {
            height: 6px; border-radius: 3px; background: linear-gradient(90deg, #3b82f6, #10b981);
            margin-top: 4px;
        }

        /* Modal */
        .modal {
            display: none; position: fixed; z-index: 100;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.8); backdrop-filter: blur(4px);
            align-items: center; justify-content: center;
        }
        .modal-content {
            background: var(--card-bg); border: 1px solid var(--border);
            border-radius: 12px; max-width: 650px; width: 90%;
            padding: 20px; max-height: 85vh; overflow-y: auto;
        }
        .modal-close {
            float: right; background: none; border: none; color: #fff;
            font-size: 20px; cursor: pointer;
        }
        pre {
            background: #060a12; padding: 12px; border-radius: 8px;
            font-family: var(--font-mono); font-size: 11px; overflow-x: auto;
            color: #93c5fd; margin-top: 8px;
        }
    </style>
</head>
<body>

<header>
    <div class="brand">
        <div class="logo">🔍</div>
        <div class="brand-text">
            <h1>Google PageRank Simulyatori</h1>
            <p>TIU PBL 2-Loyiha: Xos Sonlar va Xos Vektorlar (Eigenvalues & Eigenvectors)</p>
        </div>
    </div>
    <div class="toolbar">
        <button class="btn btn-sec" onclick="showMatrixModal()">📐 Matritsalar (A, M, G)</button>
        <button class="btn btn-sec" onclick="showAddNodeModal()">➕ Sayt qo'shish</button>
        <button class="btn btn-sec" onclick="showAddLinkModal()">🔗 Havola ulash</button>
        <button class="btn" onclick="runCalculation()">⚡ Hisoblash (Iteratsiya)</button>
    </div>
</header>

<main>
    <div class="sidebar">
        <!-- 1-karta: Sozlamalar -->
        <div class="card">
            <div class="card-title">⚙️ Tarmoq va Damping Factor</div>
            
            <label style="font-size: 11px; color: var(--text-muted); display: block; margin-bottom: 4px;">Tayyor tarmoq modeli:</label>
            <select id="presetSelect" class="preset-select" onchange="loadPreset(this.value)">
                <option value="google_mini" selected>🌐 Google Mini Web (8 ta sayt)</option>
                <option value="spider_trap">🕸️ Spider Trap (Tuzoqli tarmoq)</option>
                <option value="simple">🔄 Tsiklli Tarmoq (4 ta sayt)</option>
            </select>

            <div class="slider-wrap">
                <div class="slider-label">
                    <span>Damping Factor (d):</span>
                    <span class="slider-val" id="valDamping">0.85</span>
                </div>
                <input type="range" id="dampingSlider" min="0.50" max="0.99" step="0.01" value="0.85" oninput="changeDamping(this.value)">
            </div>

            <div style="font-size: 11px; color: var(--text-muted); line-height: 1.4;">
                • <b>d = 0.85</b>: Foydalanuvchi 85% ehtimol bilan havolalar orqali yuradi, 15% ehtimol bilan tasodifiy boshqa saytga sakraydi.
            </div>
        </div>

        <!-- 2-karta: Matematik Model -->
        <div class="card">
            <div class="card-title">🧮 Matematik Xulosa</div>
            <div style="font-size: 12px; color: #cbd5e1; line-height: 1.5;">
                Perron-Frobenius teoremasiga ko'ra, Google matritsasi $G$ ning eng katta xos qiymati:
            </div>
            <div class="math-badge" id="eigenValBox">
                Dominant xos son: λ = 1.000000<br>
                Iteratsiyalar soni: 17 ta qadam<br>
                Matritsa: 8 × 8 (Ustun-stoxastik)
            </div>
            <div style="font-size: 11px; color: var(--text-muted); margin-top: 8px;">
                Tugunlar (doiralar) hajmi ularning <b>PageRank balliga</b> to'g'ridan-to'g'ri mutanosibdir.
            </div>
        </div>
    </div>

    <!-- O'ng tomon: Graf va Natijalar Jadvali -->
    <div class="content-area">
        <!-- Tarmoq Grafigi -->
        <div class="graph-card">
            <div class="graph-header">
                🕸️ Veb-tarmoq topologiyasi (Kattaroq doira = Yuqoriroq PageRank)
            </div>
            <canvas id="networkCanvas"></canvas>
        </div>

        <!-- Reyting Jadvali -->
        <div class="table-card">
            <div class="card-title" style="margin-bottom: 8px;">🏆 Saytlar PageRank Reytingi (Leaderboard)</div>
            <table id="rankTable">
                <thead>
                    <tr>
                        <th style="width: 50px;">O'rni</th>
                        <th>Veb-sayt nomi</th>
                        <th>Kategoriya</th>
                        <th>Kiruvchi</th>
                        <th>Chiquvchi</th>
                        <th>PageRank Ball</th>
                        <th style="width: 150px;">Ulush (%)</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                    <!-- Dinamik to'ldiriladi -->
                </tbody>
            </table>
        </div>
    </div>
</main>

<!-- Matritsalar Modali -->
<div class="modal" id="matrixModal">
    <div class="modal-content">
        <button class="modal-close" onclick="closeModal('matrixModal')">&times;</button>
        <h3 style="margin-bottom: 8px;">📐 Chiziqli Algebra Matritsalari</h3>
        <p style="font-size: 12px; color: var(--text-muted);">Ushbu matritsalar algoritmni hisoblash uchun avtomatik qurildi:</p>
        
        <h4 style="margin-top: 12px; font-size: 13px; color: #38bdf8;">1. Stoxastik O'tish Matritsasi M (Ustun yig'indisi = 1):</h4>
        <pre id="preM"></pre>

        <h4 style="margin-top: 12px; font-size: 13px; color: #34d399;">2. Google Matritsasi G = d*M + ((1-d)/N)*E:</h4>
        <pre id="preG"></pre>
    </div>
</div>

<!-- Yangi sayt qo'shish Modali -->
<div class="modal" id="addNodeModal">
    <div class="modal-content" style="max-width: 400px;">
        <button class="modal-close" onclick="closeModal('addNodeModal')">&times;</button>
        <h3 style="margin-bottom: 12px;">➕ Yangi Sayt Qo'shish</h3>
        <label style="font-size: 12px; color: var(--text-muted);">Sayt nomi:</label>
        <input type="text" id="newNodeName" placeholder="Masalan: Kun.uz" style="width: 100%; padding: 8px; margin: 4px 0 12px 0; background: #060a12; border: 1px solid var(--border); color: #fff; border-radius: 6px;">
        <label style="font-size: 12px; color: var(--text-muted);">Kategoriya:</label>
        <input type="text" id="newNodeCat" placeholder="Masalan: Yangiliklar" style="width: 100%; padding: 8px; margin: 4px 0 16px 0; background: #060a12; border: 1px solid var(--border); color: #fff; border-radius: 6px;">
        <button class="btn" style="width: 100%; justify-content: center;" onclick="addNode()">Qo'shish</button>
    </div>
</div>

<!-- Havola ulash Modali -->
<div class="modal" id="addLinkModal">
    <div class="modal-content" style="max-width: 400px;">
        <button class="modal-close" onclick="closeModal('addLinkModal')">&times;</button>
        <h3 style="margin-bottom: 12px;">🔗 Saytlar o'rtasida Havola (Link) Qo'shish</h3>
        <label style="font-size: 12px; color: var(--text-muted);">Qaysi saytdan (Chiquvchi):</label>
        <select id="linkSource" class="preset-select" style="margin-top: 4px;"></select>
        <label style="font-size: 12px; color: var(--text-muted);">Qaysi saytga (Kiruvchi):</label>
        <select id="linkTarget" class="preset-select" style="margin-top: 4px;"></select>
        <button class="btn" style="width: 100%; justify-content: center; margin-top: 12px;" onclick="addLink()">Havolani ulash</button>
    </div>
</div>

<script>
    let networkData = { nodes: [], links: [] };
    let scoresData = {};
    let canvas, ctx;
    let nodePositions = {};

    window.onload = function() {
        canvas = document.getElementById('networkCanvas');
        ctx = canvas.getContext('2d');
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        loadPreset('google_mini');
    };

    function resizeCanvas() {
        canvas.width = canvas.parentElement.clientWidth;
        canvas.height = canvas.parentElement.clientHeight;
        layoutNodes();
        drawNetwork();
    }

    function loadPreset(presetName) {
        fetch(`/api/preset?name=${presetName}`)
            .then(res => res.json())
            .then(data => {
                networkData = data;
                layoutNodes();
                runCalculation();
            });
    }

    function changeDamping(val) {
        document.getElementById('valDamping').innerText = val;
        fetch('/api/damping', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ damping: parseFloat(val) })
        }).then(() => runCalculation());
    }

    function runCalculation() {
        fetch('/api/calculate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(networkData)
        })
        .then(res => res.json())
        .then(res => {
            scoresData = res.scores;
            document.getElementById('eigenValBox').innerHTML = `
                Dominant xos son: λ = ${res.eigenvalue.toFixed(6)}<br>
                Iteratsiyalar: ${res.iterations} ta qadam<br>
                Matritsa: ${networkData.nodes.length} × ${networkData.nodes.length} (Stoxastik)
            `;
            updateTable(res.scores);
            drawNetwork();
        });
    }

    function layoutNodes() {
        const N = networkData.nodes.length;
        const cx = canvas.width / 2;
        const cy = canvas.height / 2;
        const r = Math.min(cx, cy) * 0.72;

        networkData.nodes.forEach((node, idx) => {
            const angle = (2 * Math.PI * idx) / N - Math.PI / 2;
            nodePositions[node.id] = {
                x: cx + r * Math.cos(angle),
                y: cy + r * Math.sin(angle)
            };
        });
    }

    function drawNetwork() {
        if (!ctx) return;
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // 1. Chiziqlar va Yo'nalish strelkalari (Links)
        networkData.links.forEach(link => {
            const p1 = nodePositions[link.source];
            const p2 = nodePositions[link.target];
            if (!p1 || !p2) return;

            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = 'rgba(59, 130, 246, 0.25)';
            ctx.lineWidth = 1.8;
            ctx.stroke();

            // Strelka uchi
            drawArrow(ctx, p1.x, p1.y, p2.x, p2.y, 24);
        });

        // 2. Tugunlar (Nodes - Doiralar)
        networkData.nodes.forEach(node => {
            const pos = nodePositions[node.id];
            if (!pos) return;

            const score = scoresData[node.id] ? scoresData[node.id].percent : 10;
            // Radius PageRank ga mutanosib
            const radius = Math.max(16, Math.min(42, 14 + score * 1.1));

            // Doira soyasi
            ctx.beginPath();
            ctx.arc(pos.x, pos.y, radius + 4, 0, 2 * Math.PI);
            ctx.fillStyle = 'rgba(59, 130, 246, 0.2)';
            ctx.fill();

            // Asosiy doira
            ctx.beginPath();
            ctx.arc(pos.x, pos.y, radius, 0, 2 * Math.PI);
            ctx.fillStyle = node.color || '#3b82f6';
            ctx.fill();
            ctx.lineWidth = 2.5;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();

            // Sayt nomi
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 11px Plus Jakarta Sans, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(node.name, pos.x, pos.y + radius + 16);

            // Ichidagi PageRank %
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 10px JetBrains Mono, monospace';
            ctx.fillText(`${score.toFixed(1)}%`, pos.x, pos.y + 3);
        });
    }

    function drawArrow(ctx, fromx, fromy, tox, toy, offsetRadius) {
        const angle = Math.atan2(toy - fromy, tox - fromx);
        const headlen = 9;
        const targetX = tox - offsetRadius * Math.cos(angle);
        const targetY = toy - offsetRadius * Math.sin(angle);

        ctx.beginPath();
        ctx.moveTo(targetX, targetY);
        ctx.lineTo(targetX - headlen * Math.cos(angle - Math.PI / 6), targetY - headlen * Math.sin(angle - Math.PI / 6));
        ctx.lineTo(targetX - headlen * Math.cos(angle + Math.PI / 6), targetY - headlen * Math.sin(angle + Math.PI / 6));
        ctx.closePath();
        ctx.fillStyle = '#60a5fa';
        ctx.fill();
    }

    function updateTable(scores) {
        const tbody = document.getElementById('tableBody');
        tbody.innerHTML = '';

        const sorted = Object.values(scores).sort((a, b) => b.score - a.score);
        const maxScore = sorted.length > 0 ? sorted[0].percent : 1;

        sorted.forEach((site, index) => {
            const medal = index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index + 1}`;
            const barWidth = (site.percent / maxScore) * 100;

            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td style="font-weight: 700;">${medal}</td>
                <td class="site-name-td">${site.name}</td>
                <td style="color: var(--text-muted);">${site.category}</td>
                <td style="color: #38bdf8;">${site.in_links}</td>
                <td style="color: #94a3b8;">${site.out_links}</td>
                <td style="font-weight: 700; color: #34d399;">${site.score.toFixed(4)}</td>
                <td>
                    ${site.percent.toFixed(2)}%
                    <div class="score-bar" style="width: ${barWidth}%;"></div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    function showMatrixModal() {
        fetch('/api/matrices')
            .then(res => res.json())
            .then(data => {
                document.getElementById('preM').innerText = data.M;
                document.getElementById('preG').innerText = data.G;
                document.getElementById('matrixModal').style.display = 'flex';
            });
    }

    function showAddNodeModal() {
        document.getElementById('addNodeModal').style.display = 'flex';
    }

    function addNode() {
        const name = document.getElementById('newNodeName').value.trim();
        const cat = document.getElementById('newNodeCat').value.trim() || 'Umumiy';
        if (!name) return;

        const newId = networkData.nodes.length;
        networkData.nodes.push({ id: newId, name: name, category: cat });
        closeModal('addNodeModal');
        layoutNodes();
        runCalculation();
    }

    function showAddLinkModal() {
        const sSel = document.getElementById('linkSource');
        const tSel = document.getElementById('linkTarget');
        sSel.innerHTML = ''; tSel.innerHTML = '';

        networkData.nodes.forEach(n => {
            sSel.innerHTML += `<option value="${n.id}">${n.name}</option>`;
            tSel.innerHTML += `<option value="${n.id}">${n.name}</option>`;
        });
        document.getElementById('addLinkModal').style.display = 'flex';
    }

    function addLink() {
        const src = parseInt(document.getElementById('linkSource').value);
        const tgt = parseInt(document.getElementById('linkTarget').value);
        if (src !== tgt) {
            networkData.links.push({ source: src, target: tgt });
            closeModal('addLinkModal');
            runCalculation();
        }
    }

    function closeModal(id) {
        document.getElementById(id).style.display = 'none';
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
    preset_name = request.args.get('name', 'google_mini')
    nodes, links = PageRankEngine.get_preset_network(preset_name)
    engine.set_network(nodes, links)
    return jsonify({'nodes': nodes, 'links': links})

@app.route('/api/damping', methods=['POST'])
def api_damping():
    data = request.get_json() or {}
    engine.damping_factor = float(data.get('damping', 0.85))
    return jsonify({'status': 'ok', 'damping': engine.damping_factor})

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    data = request.get_json() or {}
    nodes = data.get('nodes', [])
    links = data.get('links', [])
    engine.set_network(nodes, links)

    scores, history = engine.compute_pagerank_power_iteration()
    engine.compute_pagerank_eigenvectors()

    return jsonify({
        'scores': scores,
        'iterations': len(history),
        'eigenvalue': engine.eigenvalue
    })

@app.route('/api/matrices')
def api_matrices():
    A, M, G = engine.build_matrices()
    return jsonify({
        'M': np.array2string(M, precision=3, suppress_small=True),
        'G': np.array2string(G, precision=3, suppress_small=True)
    })

if __name__ == '__main__':
    print("=" * 65)
    print(" Google PageRank Simulyatori Web Server ishga tushdi!")
    print(" Brauzerda oching: http://127.0.0.1:5001")
    print("=" * 65)
    app.run(host='127.0.0.1', port=5001, debug=False)
