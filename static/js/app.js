/* ==========================================================================
   TIU MathLab — Unified Interactive Frontend Controller (All 4 PBL Projects)
   ========================================================================== */

let activeView = 'dashboard';
const initializedViews = { dashboard: true, svd: false, pagerank: false, ml: false, ode: false };

// ==================== NAVIGATION & THEME ====================
function switchView(viewName) {
    activeView = viewName;
    document.querySelectorAll('.view-panel').forEach(p => p.classList.remove('active'));
    document.getElementById('view-' + viewName).classList.add('active');

    document.querySelectorAll('.nav-item').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === viewName);
    });

    // Lazy initialize each module on first open, and resize canvases cleanly
    requestAnimationFrame(() => {
        if (viewName === 'svd') {
            if (!initializedViews.svd) { initializedViews.svd = true; svdInit(); }
            else { svdDrawSpectrum(); }
        } else if (viewName === 'pagerank') {
            if (!initializedViews.pagerank) { initializedViews.pagerank = true; prInit(); }
            else { prResize(); }
        } else if (viewName === 'ml') {
            if (!initializedViews.ml) { initializedViews.ml = true; mlInit(); }
            else { mlResize(); }
        } else if (viewName === 'ode') {
            if (!initializedViews.ode) { initializedViews.ode = true; odeInit(); }
            else { odeResize(); }
        }
    });
}

function toggleTheme() {
    const html = document.documentElement;
    const isDark = html.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('tiu_mathlab_theme', next);
    document.getElementById('themeLabel').innerText = next === 'dark' ? '☀️ Yorugʻ rejim' : '🌙 Tungi rejim';
}

window.addEventListener('DOMContentLoaded', () => {
    const saved = localStorage.getItem('tiu_mathlab_theme') || 'light';
    document.documentElement.setAttribute('data-theme', saved);
    document.getElementById('themeLabel').innerText = saved === 'dark' ? '☀️ Yorugʻ rejim' : '🌙 Tungi rejim';
});

window.addEventListener('resize', () => {
    if (activeView === 'svd') svdDrawSpectrum();
    if (activeView === 'pagerank') prResize();
    if (activeView === 'ml') mlResize();
    if (activeView === 'ode') odeResize();
});


/* ==========================================================================
   1-LOYIHA: SVD RASM SIQISH (SQUOOSH-STYLE COMPARE + SPECTRUM)
   ========================================================================== */
const svdState = { maxK: 200, k: 35, timer: null, spec: null, splitPct: 50, dragging: false };

function svdInit() {
    // Drag & Drop upload
    const dz = document.getElementById('svdDropZone');
    dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('dragover'); });
    dz.addEventListener('dragleave', () => dz.classList.remove('dragover'));
    dz.addEventListener('drop', e => {
        e.preventDefault();
        dz.classList.remove('dragover');
        if (e.dataTransfer.files && e.dataTransfer.files[0]) svdUpload(e.dataTransfer.files[0]);
    });

    // Interactive Before/After divider drag
    const stage = document.getElementById('svdCompareStage');
    const updateSplit = (clientX) => {
        const inner = document.getElementById('svdCompareInner');
        const rect = inner.getBoundingClientRect();
        if (rect.width <= 0) return;
        let pct = ((clientX - rect.left) / rect.width) * 100;
        pct = Math.max(2, Math.min(98, pct));
        svdState.splitPct = pct;
        document.getElementById('svdOverlay').style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
        document.getElementById('svdDivider').style.left = `${pct}%`;
    };
    stage.addEventListener('mousedown', e => { svdState.dragging = true; updateSplit(e.clientX); });
    window.addEventListener('mousemove', e => { if (svdState.dragging) updateSplit(e.clientX); });
    window.addEventListener('mouseup', () => { svdState.dragging = false; });
    stage.addEventListener('touchstart', e => { svdState.dragging = true; updateSplit(e.touches[0].clientX); }, { passive: true });
    window.addEventListener('touchmove', e => { if (svdState.dragging) updateSplit(e.touches[0].clientX); }, { passive: true });
    window.addEventListener('touchend', () => { svdState.dragging = false; });

    svdLoadSample();
}

function svdSetView(mode) {
    document.getElementById('svdModeSlider').classList.toggle('active', mode === 'slider');
    document.getElementById('svdModeSbs').classList.toggle('active', mode === 'sbs');
    document.getElementById('svdCompareStage').style.display = mode === 'slider' ? 'flex' : 'none';
    document.getElementById('svdSbsStage').style.display = mode === 'sbs' ? 'grid' : 'none';
}

function svdLoadSample() {
    fetch('/api/svd/sample').then(r => r.json()).then(svdApplyLoaded);
}

function svdUpload(file) {
    if (!file) return;
    const fd = new FormData();
    fd.append('image', file);
    document.getElementById('svdFileLabel').innerText = 'Yuklanmoqda va SVD hisoblanmoqda...';
    fetch('/api/svd/upload', { method: 'POST', body: fd })
        .then(r => r.json())
        .then(d => {
            if (d.error) { alert(d.error); return; }
            svdApplyLoaded(d);
        });
}

function svdApplyLoaded(d) {
    svdState.maxK = d.max_k;
    document.getElementById('svdFileLabel').innerText = `${d.filename} (${d.width}×${d.height} px)`;
    document.getElementById('svdKpiOrig').innerText = `${d.bitmap_kb} KB`;
    document.getElementById('svdKpiRes').innerText = `${d.width}×${d.height} px (JPG: ${d.orig_file_kb} KB)`;
    document.getElementById('svdImgOrig').src = d.orig_data_url;
    document.getElementById('svdSbsOrig').src = d.orig_data_url;

    const slider = document.getElementById('svdKSlider');
    slider.max = d.max_k;
    const initK = Math.max(5, Math.floor(d.max_k * 0.12));
    slider.value = initK;
    svdState.k = initK;

    fetch('/api/svd/spectrum').then(r => r.json()).then(sp => {
        svdState.spec = sp;
        svdCompress(initK);
    });
}

function svdSetFrac(frac) {
    const k = Math.max(1, Math.floor(svdState.maxK * frac));
    document.getElementById('svdKSlider').value = k;
    svdOnSlide(k);
}

function svdOnSlide(val) {
    const k = parseInt(val);
    svdState.k = k;
    const pct = ((k / svdState.maxK) * 100).toFixed(1);
    document.getElementById('svdKLabel').innerText = `k = ${k} (${pct}%)`;
    clearTimeout(svdState.timer);
    svdState.timer = setTimeout(() => svdCompress(k), 70);
}

function svdCompress(k) {
    fetch('/api/svd/compress', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ k })
    }).then(r => r.json()).then(st => {
        document.getElementById('svdKLabel').innerText = `k = ${st.k} (${st.k_percent.toFixed(1)}%)`;
        document.getElementById('svdImgComp').src = st.comp_data_url;
        document.getElementById('svdSbsComp').src = st.comp_data_url;
        document.getElementById('svdRightTag').innerText = `SIQILGAN (k=${st.k})`;
        document.getElementById('svdSbsCap').innerText = `Siqilgan tasvir (Rank k=${st.k}, ${st.real_jpg_kb} KB)`;

        document.getElementById('svdKpiReal').innerText = `${st.real_jpg_kb} KB`;
        document.getElementById('svdKpiSvdKb').innerText = `Sof SVD: ${st.svd_raw_kb} KB`;
        document.getElementById('svdKpiSave').innerText = st.space_saving_pct >= 0
            ? `${st.space_saving_pct.toFixed(1)}%` : `+${Math.abs(st.space_saving_pct).toFixed(1)}%`;
        document.getElementById('svdKpiEnergy').innerText = `Saqlangan energiya: ${st.avg_energy.toFixed(2)}%`;

        const psnrEl = document.getElementById('svdKpiPsnr');
        psnrEl.innerText = `${st.psnr.toFixed(1)} dB`;
        psnrEl.style.color = st.psnr >= 32 ? 'var(--green)' : st.psnr >= 24 ? 'var(--amber)' : 'var(--red)';
        document.getElementById('svdKpiVerdict').innerText = st.quality_desc;

        if (svdState.spec) svdState.spec.current_k = st.k;
        svdDrawSpectrum();
    });
}

function svdDrawSpectrum() {
    const canvas = document.getElementById('svdSpecCanvas');
    if (!canvas || !svdState.spec) return;
    const rect = canvas.parentElement.getBoundingClientRect();
    if (rect.width <= 0) return;
    canvas.width = rect.width;
    canvas.height = rect.height;
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    const S = svdState.spec.singular_values;
    const E = svdState.spec.cumulative_energy;
    const curK = svdState.spec.current_k;
    const padL = 34, padR = 12, padT = 14, padB = 22;
    const pW = W - padL - padR, pH = H - padT - padB;
    const maxS = Math.max(...S, 1);

    // Cumulative energy curve (green)
    ctx.beginPath();
    for (let i = 0; i < E.length; i++) {
        const x = padL + (i / (E.length - 1)) * pW;
        const y = padT + pH - (E[i] / 100) * pH;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = '#10b981';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Singular values decay curve (blue)
    ctx.beginPath();
    for (let i = 0; i < S.length; i++) {
        const x = padL + (i / (S.length - 1)) * pW;
        const y = padT + pH - (S[i] / maxS) * pH;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Current k marker
    const kx = padL + (Math.min(curK, S.length - 1) / (S.length - 1)) * pW;
    ctx.beginPath();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = '#f43f5e';
    ctx.moveTo(kx, padT); ctx.lineTo(kx, H - padB);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px JetBrains Mono, monospace';
    ctx.fillText('100%', 4, padT + 6);
    ctx.fillText('0%', 12, H - padB);
    ctx.fillStyle = '#f43f5e';
    ctx.fillText(`k=${curK}`, Math.min(W - 36, kx + 4), padT + 12);
}


/* ==========================================================================
   2-LOYIHA: GOOGLE PAGERANK (SEARCH ENGINE + DRAGGABLE GRAPH)
   ========================================================================== */
const prState = { nodes: [], links: [], scores: {}, damping: 0.85, pos: {}, draggingId: null };

function prInit() {
    const canvas = document.getElementById('prCanvas');
    canvas.addEventListener('mousedown', e => {
        const rect = canvas.getBoundingClientRect();
        const mx = e.clientX - rect.left, my = e.clientY - rect.top;
        for (const n of prState.nodes) {
            const p = prState.pos[n.id];
            if (!p) continue;
            const sc = prState.scores[n.id] ? prState.scores[n.id].percent : 10;
            const r = Math.max(18, Math.min(40, 14 + sc * 0.95));
            if (Math.hypot(mx - p.x, my - p.y) <= r + 4) {
                prState.draggingId = n.id;
                canvas.style.cursor = 'grabbing';
                break;
            }
        }
    });
    window.addEventListener('mousemove', e => {
        if (prState.draggingId === null) return;
        const rect = canvas.getBoundingClientRect();
        prState.pos[prState.draggingId] = {
            x: Math.max(30, Math.min(canvas.width - 30, e.clientX - rect.left)),
            y: Math.max(30, Math.min(canvas.height - 30, e.clientY - rect.top))
        };
        prDraw();
    });
    window.addEventListener('mouseup', () => {
        prState.draggingId = null;
        const c = document.getElementById('prCanvas');
        if (c) c.style.cursor = 'grab';
    });

    prResize();
    prLoadPreset('uz_web');
}

function prResize() {
    const c = document.getElementById('prCanvas');
    if (!c) return;
    const rect = c.parentElement.getBoundingClientRect();
    if (rect.width <= 0) return;
    c.width = rect.width;
    c.height = rect.height;
    prLayout();
    prDraw();
}

function prLayout() {
    const c = document.getElementById('prCanvas');
    if (!c || !prState.nodes.length) return;
    const cx = c.width / 2, cy = c.height / 2;
    const rad = Math.min(cx, cy) * 0.72;
    const N = prState.nodes.length;
    prState.nodes.forEach((n, idx) => {
        const ang = (2 * Math.PI * idx) / N - Math.PI / 2;
        prState.pos[n.id] = { x: cx + rad * Math.cos(ang), y: cy + rad * Math.sin(ang) };
    });
}

function prLoadPreset(name) {
    fetch(`/api/pagerank/preset?name=${name}`).then(r => r.json()).then(d => {
        prState.nodes = d.nodes;
        prState.links = d.links;
        prPopulateSelects();
        prLayout();
        prCalculate();
    });
}

function prPopulateSelects() {
    const fromSel = document.getElementById('prLinkFrom');
    const toSel = document.getElementById('prLinkTo');
    fromSel.innerHTML = ''; toSel.innerHTML = '';
    prState.nodes.forEach(n => {
        fromSel.innerHTML += `<option value="${n.id}">${n.name} dan</option>`;
        toSel.innerHTML += `<option value="${n.id}">${n.name} ga</option>`;
    });
    if (prState.nodes.length > 1) toSel.selectedIndex = 1;
}

function prChangeDamp(val) {
    prState.damping = parseFloat(val);
    document.getElementById('prDampVal').innerText = prState.damping.toFixed(2);
    prCalculate();
}

function prAddLink() {
    const src = parseInt(document.getElementById('prLinkFrom').value);
    const dst = parseInt(document.getElementById('prLinkTo').value);
    if (src === dst) return;
    prState.links.push({ source: src, target: dst });
    prCalculate();
}

function prAddNode() {
    const inp = document.getElementById('prNewSiteName');
    const name = inp.value.trim();
    if (!name) return;
    const newId = prState.nodes.length ? Math.max(...prState.nodes.map(n => n.id)) + 1 : 0;
    const palette = ['#2563eb', '#059669', '#7c3aed', '#d97706', '#dc2626', '#0284c7'];
    prState.nodes.push({
        id: newId, name, url: `https://${name.toLowerCase().replace(/\s+/g, '')}.uz`,
        category: 'Yangi sayt', color: palette[newId % palette.length],
        desc: `${name} — foydalanuvchi tomonidan qoʻshilgan veb-sayt.`,
        keywords: name.toLowerCase()
    });
    inp.value = '';
    prPopulateSelects();
    prLayout();
    prCalculate();
}

function prCalculate() {
    fetch('/api/pagerank/calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nodes: prState.nodes, links: prState.links, damping: prState.damping })
    }).then(r => r.json()).then(res => {
        prState.scores = res.scores;
        const sorted = Object.values(res.scores).sort((a, b) => b.score - a.score);
        if (sorted.length) {
            document.getElementById('prKpiTop').innerText = `🥇 ${sorted[0].name}`;
            document.getElementById('prKpiTopPct').innerText = `PageRank: ${sorted[0].percent.toFixed(1)}% (${sorted[0].in_links} ta kiruvchi link)`;
        }
        document.getElementById('prKpiEig').innerText = res.eigenvalue.toFixed(4);
        document.getElementById('prKpiIter').innerText = `${res.iterations} qadam`;
        document.getElementById('prKpiSize').innerText = `${prState.nodes.length} / ${prState.links.length}`;
        document.getElementById('prMatM').innerText = res.M_text;
        document.getElementById('prMatG').innerText = res.G_text;

        prRenderSearch();
        prDraw();
    });
}

function prRenderSearch() {
    const q = (document.getElementById('prSearchInput').value || '').trim().toLowerCase();
    const list = document.getElementById('prSearchResults');
    const sorted = Object.values(prState.scores).sort((a, b) => b.score - a.score);

    const filtered = q ? sorted.filter(s =>
        (s.name + ' ' + s.url + ' ' + s.category + ' ' + s.desc + ' ' + s.keywords).toLowerCase().includes(q)
    ) : sorted;

    if (!filtered.length) {
        list.innerHTML = `<div style="padding:18px; text-align:center; color:var(--text-muted); font-size:13px;">“${q}” boʻyicha sayt topilmadi. Boshqa soʻz yozing yoki qidiruvni tozalang.</div>`;
        return;
    }

    list.innerHTML = filtered.map((s, idx) => `
        <div class="sr-item">
            <div class="sr-top">
                <span class="sr-url">${s.url}</span>
                <span class="sr-rank-pill">#${idx + 1} • ${s.percent.toFixed(1)}%</span>
            </div>
            <div class="sr-title">${s.name}</div>
            <div class="sr-desc">${s.desc || s.category}</div>
            <div class="sr-meta">
                <span>⬇️ Kiruvchi: <b>${s.in_links}</b></span>
                <span>⬆️ Chiquvchi: <b>${s.out_links}</b></span>
                <span>📁 ${s.category}</span>
            </div>
        </div>
    `).join('');
}

function prDraw() {
    const c = document.getElementById('prCanvas');
    if (!c) return;
    const ctx = c.getContext('2d');
    ctx.clearRect(0, 0, c.width, c.height);

    // Links
    prState.links.forEach(l => {
        const p1 = prState.pos[l.source], p2 = prState.pos[l.target];
        if (!p1 || !p2) return;
        const sc2 = prState.scores[l.target] ? prState.scores[l.target].percent : 10;
        const r2 = Math.max(18, Math.min(40, 14 + sc2 * 0.95));

        if (l.source === l.target) {
            ctx.beginPath();
            ctx.arc(p1.x + r2, p1.y - r2 * 0.5, 16, 0, Math.PI * 2);
            ctx.strokeStyle = 'rgba(239, 68, 68, 0.75)';
            ctx.lineWidth = 2;
            ctx.stroke();
            return;
        }
        const ang = Math.atan2(p2.y - p1.y, p2.x - p1.x);
        const tx = p2.x - (r2 + 5) * Math.cos(ang);
        const ty = p2.y - (r2 + 5) * Math.sin(ang);

        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(tx, ty);
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
        ctx.lineWidth = 1.8;
        ctx.stroke();

        // Arrow head
        const hl = 9;
        ctx.beginPath();
        ctx.moveTo(tx, ty);
        ctx.lineTo(tx - hl * Math.cos(ang - Math.PI / 6), ty - hl * Math.sin(ang - Math.PI / 6));
        ctx.lineTo(tx - hl * Math.cos(ang + Math.PI / 6), ty - hl * Math.sin(ang + Math.PI / 6));
        ctx.closePath();
        ctx.fillStyle = '#60a5fa';
        ctx.fill();
    });

    // Nodes
    prState.nodes.forEach(n => {
        const p = prState.pos[n.id];
        if (!p) return;
        const sc = prState.scores[n.id] ? prState.scores[n.id].percent : 10;
        const r = Math.max(18, Math.min(40, 14 + sc * 0.95));

        ctx.beginPath();
        ctx.arc(p.x, p.y, r + 5, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(59, 130, 246, 0.16)';
        ctx.fill();

        ctx.beginPath();
        ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
        ctx.fillStyle = n.color || '#2563eb';
        ctx.fill();
        ctx.lineWidth = 2.5;
        ctx.strokeStyle = '#ffffff';
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 11px JetBrains Mono, monospace';
        ctx.textAlign = 'center';
        ctx.fillText(`${sc.toFixed(1)}%`, p.x, p.y + 4);

        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 11.5px Plus Jakarta Sans, sans-serif';
        ctx.fillText(n.name, p.x, p.y + r + 16);
    });
}


/* ==========================================================================
   3-LOYIHA: LEAST SQUARES ML STUDIO (CONFIDENCE BAND + TABLE + CLICK)
   ========================================================================== */
const mlState = { x: [], y: [], meta: {}, degree: 1, metrics: null, cx: [], cy: [], pred: null, bounds: null };

function mlInit() {
    const c = document.getElementById('mlCanvas');
    c.addEventListener('click', e => {
        if (!mlState.bounds) return;
        const rect = c.getBoundingClientRect();
        const px = e.clientX - rect.left, py = e.clientY - rect.top;
        const b = mlState.bounds;
        if (px < b.padL || px > c.width - b.padR || py < b.padT || py > c.height - b.padB) return;
        const dx = b.xMin + ((px - b.padL) / b.pW) * (b.xMax - b.xMin);
        const dy = b.yMax - ((py - b.padT) / b.pH) * (b.yMax - b.yMin);
        mlState.x.push(parseFloat(dx.toFixed(2)));
        mlState.y.push(parseFloat(dy.toFixed(2)));
        mlRefit();
    });
    mlResize();
    mlLoadPreset('housing');
}

function mlResize() {
    const c = document.getElementById('mlCanvas');
    if (!c) return;
    const rect = c.parentElement.getBoundingClientRect();
    if (rect.width <= 0) return;
    c.width = rect.width;
    c.height = rect.height;
    mlDraw();
}

function mlLoadPreset(name) {
    fetch(`/api/ml/preset?name=${name}&degree=${mlState.degree}`).then(r => r.json()).then(mlApply);
}

function mlSetDegree(d) {
    mlState.degree = d;
    [1, 2, 3].forEach(i => document.getElementById('mlDeg' + i).classList.toggle('active', i === d));
    mlRefit();
}

function mlRefit() {
    fetch('/api/ml/fit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ x: mlState.x, y: mlState.y, degree: mlState.degree, meta: mlState.meta })
    }).then(r => r.json()).then(d => { if (!d.error) mlApply(d); });
}

function mlDeleteRow(idx) {
    if (mlState.x.length <= 2) { alert('Kamida 2 ta nuqta qolishi shart!'); return; }
    mlState.x.splice(idx, 1);
    mlState.y.splice(idx, 1);
    mlRefit();
}

function mlUploadCsv(file) {
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('degree', mlState.degree);
    fetch('/api/ml/upload_csv', { method: 'POST', body: fd }).then(r => r.json()).then(d => {
        if (d.error) { alert(d.error); return; }
        mlApply(d);
    });
}

function mlApply(d) {
    mlState.x = d.x; mlState.y = d.y; mlState.meta = d.meta;
    mlState.metrics = d.metrics; mlState.cx = d.curve_x; mlState.cy = d.curve_y;

    document.getElementById('mlChartTitle').innerText = d.meta.title || 'Trend grafigi';
    document.getElementById('mlPredLabel').innerText = `Bashorat uchun ${d.meta.x_label || 'X'} qiymati:`;
    document.getElementById('mlThX').innerText = d.meta.x_unit ? `X (${d.meta.x_unit})` : 'X';
    document.getElementById('mlThY').innerText = d.meta.y_unit ? `Y (${d.meta.y_unit})` : 'Y';

    const m = d.metrics;
    document.getElementById('mlKpiR2').innerText = `${m.r2_percent.toFixed(1)}%`;
    document.getElementById('mlKpiQual').innerText = `R² = ${m.r2.toFixed(4)} • ${m.quality}`;
    document.getElementById('mlKpiRmse').innerText = `±${m.rmse.toFixed(2)} ${d.meta.y_unit || ''}`;
    document.getElementById('mlKpiMae').innerText = `MAE: ${m.mae.toFixed(2)} • MSE: ${m.mse.toFixed(2)}`;
    document.getElementById('mlKpiCorr').innerText = m.correlation.toFixed(4);
    document.getElementById('mlKpiEq').innerText = m.equation;
    document.getElementById('mlKpiN').innerText = `${m.n} ta kuzatuv asosida`;

    if (d.matrices) {
        document.getElementById('mlMatXtX').innerText = d.matrices.XtX;
        document.getElementById('mlMatBeta').innerText = `X^T * y =\n${d.matrices.Xty}\n\nbeta =\n${d.matrices.beta}`;
    }

    // Jadvalni to'ldirish
    const tb = document.getElementById('mlTableBody');
    tb.innerHTML = mlState.x.map((xv, i) => `
        <tr>
            <td>${i + 1}</td>
            <td>${xv}</td>
            <td>${mlState.y[i]}</td>
            <td><button class="del-row-btn" onclick="mlDeleteRow(${i})">×</button></td>
        </tr>
    `).join('');

    const mid = ((Math.min(...mlState.x) + Math.max(...mlState.x)) / 2).toFixed(1);
    document.getElementById('mlPredInput').value = mid;
    mlPredict();
}

function mlPredict() {
    const xv = parseFloat(document.getElementById('mlPredInput').value);
    if (isNaN(xv)) return;
    fetch('/api/ml/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ x: xv })
    }).then(r => r.json()).then(res => {
        mlState.pred = { x: xv, y: res.y_pred };
        const u = mlState.meta.y_unit ? ' ' + mlState.meta.y_unit : '';
        document.getElementById('mlPredMain').innerText = `${res.y_pred.toFixed(2)}${u}`;
        document.getElementById('mlPredRange').innerText = `Real oraliq (±RMSE): ${res.low.toFixed(1)} .. ${res.high.toFixed(1)}${u}`;
        mlDraw();
    });
}

function mlDraw() {
    const c = document.getElementById('mlCanvas');
    if (!c || !mlState.x.length) return;
    const ctx = c.getContext('2d');
    const W = c.width, H = c.height;
    ctx.clearRect(0, 0, W, H);

    const rmse = mlState.metrics ? mlState.metrics.rmse : 0;
    const allX = [...mlState.x, ...mlState.cx, ...(mlState.pred ? [mlState.pred.x] : [])];
    const allY = [...mlState.y, ...mlState.cy, ...(mlState.pred ? [mlState.pred.y] : [])];
    let xMin = Math.min(...allX), xMax = Math.max(...allX);
    let yMin = Math.min(...allY) - rmse, yMax = Math.max(...allY) + rmse;
    const dx = (xMax - xMin) || 1, dy = (yMax - yMin) || 1;
    xMin -= dx * 0.08; xMax += dx * 0.08;
    yMin -= dy * 0.1; yMax += dy * 0.1;

    const padL = 68, padR = 26, padT = 26, padB = 46;
    const pW = W - padL - padR, pH = H - padT - padB;
    mlState.bounds = { padL, padR, padT, padB, pW, pH, xMin, xMax, yMin, yMax };

    const mx = v => padL + ((v - xMin) / (xMax - xMin)) * pW;
    const my = v => padT + pH - ((v - yMin) / (yMax - yMin)) * pH;

    // Grid
    ctx.strokeStyle = 'rgba(148,163,184,0.14)';
    ctx.fillStyle = '#94a3b8';
    ctx.font = '11px JetBrains Mono, monospace';
    for (let i = 0; i <= 5; i++) {
        const gx = xMin + (i / 5) * (xMax - xMin), px = mx(gx);
        ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
        ctx.textAlign = 'center'; ctx.fillText(gx.toFixed(1), px, H - padB + 18);

        const gy = yMin + (i / 5) * (yMax - yMin), py = my(gy);
        ctx.beginPath(); ctx.moveTo(padL, py); ctx.lineTo(W - padR, py); ctx.stroke();
        ctx.textAlign = 'right'; ctx.fillText(gy.toFixed(1), padL - 8, py + 4);
    }

    // ±RMSE confidence band
    if (mlState.cx.length > 1 && rmse > 0) {
        ctx.beginPath();
        mlState.cx.forEach((xv, i) => {
            const x = mx(xv), y = my(mlState.cy[i] + rmse);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        for (let i = mlState.cx.length - 1; i >= 0; i--) {
            ctx.lineTo(mx(mlState.cx[i]), my(mlState.cy[i] - rmse));
        }
        ctx.closePath();
        ctx.fillStyle = 'rgba(16, 185, 129, 0.14)';
        ctx.fill();
    }

    // Residuals
    if (document.getElementById('mlChkRes').checked && mlState.metrics) {
        ctx.strokeStyle = 'rgba(244, 63, 94, 0.65)';
        ctx.setLineDash([4, 3]);
        ctx.lineWidth = 1.5;
        for (let i = 0; i < mlState.x.length; i++) {
            ctx.beginPath();
            ctx.moveTo(mx(mlState.x[i]), my(mlState.y[i]));
            ctx.lineTo(mx(mlState.x[i]), my(mlState.metrics.y_pred[i]));
            ctx.stroke();
        }
        ctx.setLineDash([]);
    }

    // Trend curve
    if (mlState.cx.length > 1) {
        ctx.beginPath();
        mlState.cx.forEach((xv, i) => {
            if (i === 0) ctx.moveTo(mx(xv), my(mlState.cy[i]));
            else ctx.lineTo(mx(xv), my(mlState.cy[i]));
        });
        ctx.strokeStyle = '#10b981';
        ctx.lineWidth = 3;
        ctx.stroke();
    }

    // Points
    for (let i = 0; i < mlState.x.length; i++) {
        ctx.beginPath();
        ctx.arc(mx(mlState.x[i]), my(mlState.y[i]), 5.5, 0, Math.PI * 2);
        ctx.fillStyle = '#3b82f6';
        ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = '#fff'; ctx.stroke();
    }

    // Prediction highlight
    if (mlState.pred) {
        const px = mx(mlState.pred.x), py = my(mlState.pred.y);
        ctx.beginPath(); ctx.arc(px, py, 10, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(245, 158, 11, 0.28)'; ctx.fill();
        ctx.beginPath(); ctx.arc(px, py, 6.5, 0, Math.PI * 2);
        ctx.fillStyle = '#f59e0b'; ctx.fill();
        ctx.lineWidth = 2.5; ctx.strokeStyle = '#fff'; ctx.stroke();
    }
}


/* ==========================================================================
   4-LOYIHA: ODE SIMULYATSIYA LAB (SIR + VACCINATION + HOSPITAL CAP + HOVER)
   ========================================================================== */
const odeState = { mode: 'sir', data: null, hoverIdx: -1, geom: null };

function odeInit() {
    const c = document.getElementById('odeCanvas');
    c.addEventListener('mousemove', e => {
        if (!odeState.data || !odeState.geom) return;
        const rect = c.getBoundingClientRect();
        const px = e.clientX - rect.left, py = e.clientY - rect.top;
        const g = odeState.geom;
        if (px < g.padL || px > c.width - g.padR) {
            odeState.hoverIdx = -1;
            document.getElementById('odeTooltip').style.display = 'none';
            odeDraw();
            return;
        }
        const frac = (px - g.padL) / g.pW;
        const ts = odeState.data.t;
        const idx = Math.max(0, Math.min(ts.length - 1, Math.round(frac * (ts.length - 1))));
        odeState.hoverIdx = idx;

        const tip = document.getElementById('odeTooltip');
        if (odeState.mode === 'sir') {
            tip.innerHTML =
                `<b>${ts[idx].toFixed(1)}-kun</b><br>` +
                `<span style="color:#60a5fa">Sogʻlom (S):</span> ${Math.round(odeState.data.rk4.S[idx])}<br>` +
                `<span style="color:#f87171">Kasal (I):</span>   ${Math.round(odeState.data.rk4.I[idx])}<br>` +
                `<span style="color:#34d399">Tuzalgan(R):</span> ${Math.round(odeState.data.rk4.R[idx])}<br>` +
                `<span style="color:#fbbf24">Eyler I(t):</span>  ${Math.round(odeState.data.euler.I[idx])}`;
        } else {
            tip.innerHTML =
                `<b>Vaqt t = ${ts[idx].toFixed(1)}</b><br>` +
                `<span style="color:#ffffff">Aniq yechim:</span> ${odeState.data.exact[idx].toFixed(2)}<br>` +
                `<span style="color:#34d399">RK4 usuli:</span>   ${odeState.data.rk4[idx].toFixed(2)}<br>` +
                `<span style="color:#fbbf24">Eyler usuli:</span> ${odeState.data.euler[idx].toFixed(2)}`;
        }
        tip.style.display = 'block';
        tip.style.left = Math.min(c.width - 175, px + 14) + 'px';
        tip.style.top = Math.max(12, py - 40) + 'px';
        odeDraw();
    });
    c.addEventListener('mouseleave', () => {
        odeState.hoverIdx = -1;
        document.getElementById('odeTooltip').style.display = 'none';
        odeDraw();
    });

    odeResize();
    odeRunSir();
}

function odeResize() {
    const c = document.getElementById('odeCanvas');
    if (!c) return;
    const rect = c.parentElement.getBoundingClientRect();
    if (rect.width <= 0) return;
    c.width = rect.width;
    c.height = rect.height;
    odeDraw();
}

function odeSwitch(newMode) {
    odeState.mode = newMode;
    odeState.hoverIdx = -1;
    document.getElementById('odeTooltip').style.display = 'none';
    document.getElementById('odeTabSir').classList.toggle('active', newMode === 'sir');
    document.getElementById('odeTabLog').classList.toggle('active', newMode === 'logistic');
    document.getElementById('odePanelSir').style.display = newMode === 'sir' ? 'block' : 'none';
    document.getElementById('odePanelLog').style.display = newMode === 'logistic' ? 'block' : 'none';
    if (newMode === 'sir') {
        document.getElementById('odeContextText').innerHTML =
            '<strong>Real vaziyat:</strong> 10,000 aholilik shaharda virus tarqalishini boshqaring. <strong>Vaksinatsiya (%)</strong> yoki <strong>karantin</strong>ni oʻzgartirib, kasallar pikini qizil <strong>shifoxona oʻrinlari limiti</strong>dan pastda ushlab qolishga harakat qiling!';
        odeRunSir();
    } else {
        document.getElementById('odeContextText').innerHTML =
            '<strong>Real vaziyat:</strong> Cheklangan resursli muhitda (sigʻim <strong>K</strong>) populyatsiya yoki startap mijozlari S-shaklida oʻsadi. Aniq formula bilan solishtirib, <strong>RK4</strong> usuli <strong>Eyler</strong>dan minglab marta aniqroq ekanini koʻring!';
        odeRunLog();
    }
}

function odeSirPreset(b, g, vacc) {
    document.getElementById('odeBeta').value = b;
    document.getElementById('odeGamma').value = g;
    document.getElementById('odeVacc').value = vacc;
    odeRunSir();
}

function odeLogPreset(p0, r, k) {
    document.getElementById('odeP0').value = p0;
    document.getElementById('odeR').value = r;
    document.getElementById('odeK').value = k;
    odeRunLog();
}

function odeRunSir() {
    const beta = parseFloat(document.getElementById('odeBeta').value);
    const gamma = parseFloat(document.getElementById('odeGamma').value);
    const vacc_pct = parseFloat(document.getElementById('odeVacc').value);
    const hospital_cap_pct = parseFloat(document.getElementById('odeCap').value);
    const h = parseFloat(document.getElementById('odeH').value);

    document.getElementById('odeValBeta').innerText = beta.toFixed(2);
    document.getElementById('odeValGamma').innerText = gamma.toFixed(2);
    document.getElementById('odeValVacc').innerText = `${vacc_pct}%`;
    document.getElementById('odeValCap').innerText = `${hospital_cap_pct}%`;
    document.getElementById('odeValH').innerText = `${h.toFixed(1)} kun`;

    fetch('/api/ode/sir', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ N: 10000, I0: 50, vacc_pct, hospital_cap_pct, beta, gamma, days: 120, h })
    }).then(r => r.json()).then(d => {
        odeState.data = d;
        const s = d.summary;
        document.getElementById('odeChartTitle').innerText = `SIR Epidemiya Simulyatsiyasi (10,000 aholi, Vaksinatsiya: ${vacc_pct}%, h=${h} kun)`;
        document.getElementById('odeLegend').innerHTML = `
            <span class="leg-dot"><i style="background:#3b82f6"></i>Sogʻlom S(t)</span>
            <span class="leg-dot"><i style="background:#ef4444"></i>Kasal I(t) — RK4</span>
            <span class="leg-dot"><i style="background:#10b981"></i>Tuzalgan/Immunitet R(t)</span>
            <span class="leg-dash"><i style="border-color:#f59e0b"></i>Eyler I(t)</span>
            <span class="leg-dash"><i style="border-color:#ec4899"></i>Shifoxona limiti (${Math.round(s.hospital_cap_beds)})</span>
        `;
        document.getElementById('odeKpiStrip').innerHTML = `
            <div class="kpi-card">
                <div class="kpi-label">Samarali koʻrsatkich (R_eff)</div>
                <div class="kpi-value" style="color:${s.R_eff > 1 ? 'var(--red)' : 'var(--green)'}">${s.R_eff.toFixed(2)}</div>
                <div class="kpi-sub">Bazaviy R₀ = ${s.R0.toFixed(2)}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Pik kasallar (eng ogʻir kun)</div>
                <div class="kpi-value" style="color:var(--red)">${Math.round(s.peak_infected)}</div>
                <div class="kpi-sub">${s.peak_day.toFixed(0)}-kunda (${s.peak_infected_pct.toFixed(1)}%)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Shifoxona holati</div>
                <div class="kpi-value" style="font-size:15px; color:${s.overloaded ? 'var(--red)' : 'var(--green)'}">
                    ${s.overloaded ? '⚠️ OʻRIN YETMAYDI' : '✅ XAVFSIZ'}
                </div>
                <div class="kpi-sub">Limit: ${Math.round(s.hospital_cap_beds)} oʻrin</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Eyler vs RK4 xatolik farqi</div>
                <div class="kpi-value" style="color:var(--amber)">${s.max_euler_rk4_diff.toFixed(0)}</div>
                <div class="kpi-sub">kishiga farq (h=${h} kun)</div>
            </div>
        `;
        document.getElementById('odeVerdictBody').innerHTML = s.overloaded
            ? `<div class="status-pill status-danger" style="margin-bottom:8px;">🚨 Shifoxonalar toʻlib ketadi (+${Math.round(s.overload_amount)} kishi)</div><br>Kasallar soni <b>${s.peak_day.toFixed(0)}-kunda</b> shifoxona imkoniyatidan oshib ketadi. Buni oldini olish uchun <b>Vaksinatsiyani oshiring</b> yoki <b>β (yuqtirish)ni pasaytiring</b>!`
            : `<div class="status-pill status-ok" style="margin-bottom:8px;">✅ Tizim nazorat ostida!</div><br>Eng yuqori kasallanish (${Math.round(s.peak_infected)} kishi) shifoxona oʻrinlari (${Math.round(s.hospital_cap_beds)}) chegarasidan oshmaydi.`;
        odeDraw();
    });
}

function odeRunLog() {
    const r = parseFloat(document.getElementById('odeR').value);
    const K = parseFloat(document.getElementById('odeK').value);
    const P0 = parseFloat(document.getElementById('odeP0').value);
    const h = parseFloat(document.getElementById('odeHL').value);

    document.getElementById('odeValR').innerText = r.toFixed(2);
    document.getElementById('odeValK').innerText = K;
    document.getElementById('odeValP0').innerText = P0;
    document.getElementById('odeValHL').innerText = h.toFixed(1);

    fetch('/api/ode/logistic', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ P0, r, K, t_end: 40, h })
    }).then(r => r.json()).then(d => {
        odeState.data = d;
        const s = d.summary;
        document.getElementById('odeChartTitle').innerText = `Logistik Populyatsiya: Aniq Yechim vs RK4 vs Eyler (h=${h})`;
        document.getElementById('odeLegend').innerHTML = `
            <span class="leg-dot"><i style="background:#ffffff"></i>Aniq Analitik Yechim</span>
            <span class="leg-dot"><i style="background:#10b981"></i>Runge-Kutta (RK4) — O(h⁴)</span>
            <span class="leg-dash"><i style="border-color:#f59e0b"></i>Eyler Usuli — O(h)</span>
        `;
        document.getElementById('odeKpiStrip').innerHTML = `
            <div class="kpi-card">
                <div class="kpi-label">RK4 aniqlik ustunligi</div>
                <div class="kpi-value" style="color:var(--green)">${Math.round(s.accuracy_gain).toLocaleString()}×</div>
                <div class="kpi-sub">Eyler usulidan aniqroq</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Eyler max xatoligi</div>
                <div class="kpi-value" style="color:var(--red)">${s.euler_max_err.toFixed(2)}</div>
                <div class="kpi-sub">1-tartibli O(h)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">RK4 max xatoligi</div>
                <div class="kpi-value" style="color:var(--green)">${s.rk4_max_err.toFixed(5)}</div>
                <div class="kpi-sub">4-tartibli O(h⁴)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Eng tez oʻsish nuqtasi (K/2)</div>
                <div class="kpi-value" style="color:var(--brand)">t = ${s.t_half.toFixed(1)}</div>
                <div class="kpi-sub">Sigʻim K = ${s.K}</div>
            </div>
        `;
        document.getElementById('odeVerdictBody').innerHTML =
            `<div class="status-pill status-ok" style="margin-bottom:8px;">🎯 RK4 aniq yechim ustiga 100% tushdi</div><br>Qadam <b>h=${h}</b> boʻlganda Eyler usuli <b>${s.euler_max_err.toFixed(2)}</b> birlikka adashdi, RK4 esa bor-yoʻgʻi <b>${s.rk4_max_err.toFixed(5)}</b> xatolik berdi.`;
        odeDraw();
    });
}

function odeDraw() {
    const c = document.getElementById('odeCanvas');
    if (!c || !odeState.data) return;
    const ctx = c.getContext('2d');
    const W = c.width, H = c.height;
    ctx.clearRect(0, 0, W, H);

    const padL = 68, padR = 24, padT = 24, padB = 42;
    const pW = W - padL - padR, pH = H - padT - padB;
    const ts = odeState.data.t;
    const tMax = ts[ts.length - 1] || 1;
    const yMax = odeState.mode === 'sir' ? odeState.data.params.N * 1.05 : odeState.data.params.K * 1.12;
    odeState.geom = { padL, padR, padT, padB, pW, pH };

    const mx = v => padL + (v / tMax) * pW;
    const my = v => padT + pH - (Math.max(0, v) / yMax) * pH;

    // Grid
    ctx.strokeStyle = 'rgba(148,163,184,0.14)';
    ctx.fillStyle = '#94a3b8';
    ctx.font = '11px JetBrains Mono, monospace';
    for (let i = 0; i <= 5; i++) {
        const tv = (i / 5) * tMax, px = mx(tv);
        ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, H - padB); ctx.stroke();
        ctx.textAlign = 'center'; ctx.fillText(tv.toFixed(0), px, H - padB + 18);

        const yv = (i / 5) * yMax, py = my(yv);
        ctx.beginPath(); ctx.moveTo(padL, py); ctx.lineTo(W - padR, py); ctx.stroke();
        ctx.textAlign = 'right'; ctx.fillText(Math.round(yv), padL - 8, py + 4);
    }

    const line = (arr, color, w, dash) => {
        ctx.beginPath();
        ctx.setLineDash(dash ? [6, 5] : []);
        ctx.strokeStyle = color; ctx.lineWidth = w;
        for (let i = 0; i < ts.length; i++) {
            const x = mx(ts[i]), y = my(arr[i]);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.setLineDash([]);
    };

    if (odeState.mode === 'sir') {
        // Hospital capacity dashed line
        const capY = my(odeState.data.summary.hospital_cap_beds);
        ctx.beginPath();
        ctx.setLineDash([6, 4]);
        ctx.strokeStyle = '#ec4899';
        ctx.lineWidth = 2;
        ctx.moveTo(padL, capY); ctx.lineTo(W - padR, capY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = '#f472b6';
        ctx.textAlign = 'left';
        ctx.fillText(`Shifoxona limiti (${Math.round(odeState.data.summary.hospital_cap_beds)})`, padL + 8, capY - 6);

        line(odeState.data.rk4.S, '#3b82f6', 2.8, false);
        line(odeState.data.rk4.I, '#ef4444', 3.2, false);
        line(odeState.data.rk4.R, '#10b981', 2.8, false);
        if (document.getElementById('odeChkEuler').checked) {
            line(odeState.data.euler.I, '#f59e0b', 2.2, true);
        }
    } else {
        const capY = my(odeState.data.params.K);
        ctx.beginPath(); ctx.setLineDash([4, 4]); ctx.strokeStyle = 'rgba(148,163,184,0.45)';
        ctx.moveTo(padL, capY); ctx.lineTo(W - padR, capY); ctx.stroke(); ctx.setLineDash([]);

        line(odeState.data.exact, '#ffffff', 4, false);
        line(odeState.data.rk4, '#10b981', 2.5, false);
        line(odeState.data.euler, '#f59e0b', 2.5, true);
    }

    // Hover crosshair
    if (odeState.hoverIdx >= 0 && odeState.hoverIdx < ts.length) {
        const hx = mx(ts[odeState.hoverIdx]);
        ctx.beginPath();
        ctx.strokeStyle = 'rgba(255,255,255,0.4)';
        ctx.lineWidth = 1.2;
        ctx.moveTo(hx, padT); ctx.lineTo(hx, H - padB);
        ctx.stroke();
    }
}
