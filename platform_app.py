"""
platform_app.py
===============
TIU MathLab — Yagona Interaktiv Platforma (Barcha 4 ta PBL loyiha bitta dasturda).
Tashkent International University (TIU) — Chiziqli algebra va differensial tenglamalar (MATH201).

Ishga tushirish:
    python platform_app.py
Manzil:
    http://127.0.0.1:5000
"""

import os
import sys
import io
import csv
import math
import base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from flask import Flask, render_template, jsonify, request, send_file

# Barcha 4 ta loyihaning matematik dvigatellarini ulaymiz
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "loyiha_2_pagerank"))
sys.path.insert(0, os.path.join(BASE_DIR, "loyiha_3_least_squares"))
sys.path.insert(0, os.path.join(BASE_DIR, "loyiha_4_sir_epidemiya"))

from svd_engine import SVDEngine
from pagerank_engine import PageRankEngine
from regression_engine import LeastSquaresEngine
from ode_engine import ODESimulationEngine

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # 32 MB

# Global dvigatellar holati
svd_engine = SVDEngine()
svd_state = {
    "filename": "tog_manzarasi_namuna.jpg",
    "orig_file_kb": 0.0,
    "bitmap_kb": 0.0,
    "current_k": 30,
    "current_img": None,
}

pr_engine = PageRankEngine(damping_factor=0.85)
ml_engine = LeastSquaresEngine()
ode_engine = ODESimulationEngine()


# =============================================================================
# YORDAMCHI FUNKSIYALAR
# =============================================================================
def create_realistic_sample_photo(w=640, h=420):
    """
    SVD siqishning haqiqiy kuchini ko'rsatish uchun boy rangli, yorug'lik va
    gradientlarga ega realistik tog' quyosh botishi manzarasini yaratadi.
    """
    y_grid = np.linspace(0, 1, h)[:, None]
    x_grid = np.linspace(0, 1, w)[None, :]

    # Osmon: quyosh botishi gradienti (to'q ko'k -> binafsha -> olovrang)
    sky_r = np.clip(28 + 215 * (y_grid ** 1.45), 0, 255)
    sky_g = np.clip(40 + 115 * (y_grid ** 1.25) - 35 * (y_grid ** 3), 0, 255)
    sky_b = np.clip(95 + 65 * np.sin(y_grid * math.pi) - 55 * (y_grid ** 2), 0, 255)

    # Quyosh nuri (radial glow)
    sun_x, sun_y = 0.68, 0.42
    dist_sun = np.sqrt(((x_grid - sun_x) * (w / h)) ** 2 + (y_grid - sun_y) ** 2)
    glow = np.exp(-dist_sun * 4.5)
    sun_disc = (dist_sun < 0.085).astype(np.float64)

    R = np.clip(sky_r + 140 * glow + 120 * sun_disc, 0, 255)
    G = np.clip(sky_g + 125 * glow + 110 * sun_disc, 0, 255)
    B = np.clip(sky_b + 65 * glow + 70 * sun_disc, 0, 255)

    # Bulut qatlamlari
    cloud = (
        0.5 * np.sin(x_grid * 11.0 + y_grid * 4.0)
        + 0.3 * np.cos(x_grid * 23.0 - y_grid * 8.0)
        + 0.2 * np.sin(x_grid * 37.0)
    )
    cloud_mask = np.clip((cloud - 0.15) * 1.4, 0, 1) * np.exp(-((y_grid - 0.28) / 0.14) ** 2)
    R = np.clip(R + 48 * cloud_mask, 0, 255)
    G = np.clip(G + 36 * cloud_mask, 0, 255)
    B = np.clip(B + 32 * cloud_mask, 0, 255)

    # 3 qatlamli tog' tizmalari
    xs = np.linspace(0, 1, w)
    horizon = int(h * 0.68)

    layers = [
        (0.50 + 0.10 * np.sin(xs * 6.5 + 0.4) + 0.04 * np.sin(xs * 19.0), (62, 54, 96)),
        (0.56 + 0.08 * np.cos(xs * 8.2 - 1.1) + 0.03 * np.sin(xs * 25.0), (40, 42, 74)),
        (0.62 + 0.05 * np.sin(xs * 11.5 + 2.0) + 0.02 * np.cos(xs * 31.0), (22, 28, 48)),
    ]
    for ridge, (cr, cg, cb) in layers:
        ridge_y = (ridge * h).astype(np.int32)
        for xi in range(w):
            y0 = max(0, min(horizon, ridge_y[xi]))
            shade = np.linspace(1.12, 0.72, max(1, horizon - y0))
            R[y0:horizon, xi] = np.clip(cr * shade, 0, 255)
            G[y0:horizon, xi] = np.clip(cg * shade, 0, 255)
            B[y0:horizon, xi] = np.clip(cb * shade, 0, 255)

    # Ko'l yuzasidagi aks (suv to'lqinlari bilan)
    lake_h = h - horizon
    ref_R = R[horizon - lake_h : horizon, :][::-1] * 0.72
    ref_G = G[horizon - lake_h : horizon, :][::-1] * 0.74
    ref_B = B[horizon - lake_h : horizon, :][::-1] * 0.85

    ripple = 8.0 * np.sin(np.linspace(0, 38, lake_h)[:, None] + 10.0 * x_grid)
    R[horizon:, :] = np.clip(ref_R + ripple, 0, 255)
    G[horizon:, :] = np.clip(ref_G + ripple * 0.8, 0, 255)
    B[horizon:, :] = np.clip(ref_B + ripple * 0.6 + 15, 0, 255)

    arr = np.stack([R, G, B], axis=2).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB")

    # Oldingi planda nozik daraxtlar silueti (aniq detallar uchun)
    draw = ImageDraw.Draw(img)
    for tx, th in [(45, 90), (88, 115), (125, 78), (545, 95), (590, 125)]:
        base_y = h - 10
        draw.polygon([(tx, base_y - th), (tx - th // 4, base_y), (tx + th // 4, base_y)], fill=(12, 18, 30))
        draw.polygon([(tx, base_y - int(th * 1.15)), (tx - th // 5, base_y - th // 3), (tx + th // 5, base_y - th // 3)], fill=(15, 22, 36))

    return img


def pil_to_data_url(pil_img, fmt="JPEG", quality=92):
    buf = io.BytesIO()
    if fmt.upper() == "JPEG":
        pil_img.convert("RGB").save(buf, format="JPEG", quality=quality)
        mime = "image/jpeg"
    else:
        pil_img.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    size_kb = len(buf.getvalue()) / 1024.0
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:{mime};base64,{b64}", size_kb


def get_rich_pagerank_preset(name="uz_web"):
    """Realistik o'zbek va xalqaro veb-tarmoq modellari (qidiruv natijalari bilan)."""
    if name == "uz_web":
        nodes = [
            {
                "id": 0, "name": "Google Qidiruv", "url": "https://google.com",
                "category": "Qidiruv tizimi", "color": "#2563eb",
                "desc": "Dunyodagi eng yirik qidiruv tizimi. Barcha saytlar va ma'lumotlarni indekslaydi.",
                "keywords": "google qidiruv internet search web texnologiya"
            },
            {
                "id": 1, "name": "Wikipedia", "url": "https://uz.wikipedia.org",
                "category": "Entsiklopediya", "color": "#7c3aed",
                "desc": "Erkin ochiq ensiklopediya — matematika, chiziqli algebra, fan va tarix maqolalari.",
                "keywords": "wikipedia fan matematika algebra entsiklopediya maqola bilim"
            },
            {
                "id": 2, "name": "YouTube", "url": "https://youtube.com",
                "category": "Video / Ta'lim", "color": "#dc2626",
                "desc": "Video darsliklar, Python dasturlash kurslari va ma'ruzalar platformasi.",
                "keywords": "youtube video dars dasturlash python kurs media"
            },
            {
                "id": 3, "name": "TIU Universiteti", "url": "https://tiu.edu.uz",
                "category": "Oliy ta'lim", "color": "#059669",
                "desc": "Tashkent International University — IT, Dasturiy injiniring va Kiberxavfsizlik fakultetlari.",
                "keywords": "tiu universitet talaba ta'lim toshkent injiniring kiberxavfsizlik dasturlash"
            },
            {
                "id": 4, "name": "GitHub", "url": "https://github.com",
                "category": "Dasturlash", "color": "#0f172a",
                "desc": "Dasturchilar uchun kodlar ombori, ochiq manbali loyihalar va hamkorlik platformasi.",
                "keywords": "github kod python dasturlash dasturchi loyiha git"
            },
            {
                "id": 5, "name": "Kun.uz", "url": "https://kun.uz",
                "category": "Yangiliklar", "color": "#0284c7",
                "desc": "O'zbekiston va jahonning eng tezkor yangiliklari, iqtisodiyot va texnologiya xabarlari.",
                "keywords": "kun.uz yangiliklar uzbekiston xabar iqtisodiyot jamiyat"
            },
            {
                "id": 6, "name": "Uzum Market", "url": "https://uzum.uz",
                "category": "E-tijorat", "color": "#9333ea",
                "desc": "O'zbekistondagi milliy marketpleys — elektronika, kitoblar va 1 kunda yetkazib berish.",
                "keywords": "uzum market do'kon savdo telefon noutbuk kitob"
            },
            {
                "id": 7, "name": "Shaxsiy IT Blog", "url": "https://ibrohim.dev",
                "category": "Blog", "color": "#d97706",
                "desc": "Talaba dasturchining Python, AI va Chiziqli algebra bo'yicha shaxsiy eslatmalari.",
                "keywords": "blog dasturchi python ai algebra loyiha talaba"
            },
        ]
        links = [
            {"source": 0, "target": 1}, {"source": 0, "target": 2}, {"source": 0, "target": 5}, {"source": 0, "target": 6},
            {"source": 1, "target": 0}, {"source": 1, "target": 3}, {"source": 1, "target": 4},
            {"source": 2, "target": 0}, {"source": 2, "target": 4},
            {"source": 3, "target": 0}, {"source": 3, "target": 1}, {"source": 3, "target": 4}, {"source": 3, "target": 5},
            {"source": 4, "target": 1}, {"source": 4, "target": 2}, {"source": 4, "target": 3},
            {"source": 5, "target": 0}, {"source": 5, "target": 3}, {"source": 5, "target": 6},
            {"source": 6, "target": 0}, {"source": 6, "target": 2},
            {"source": 7, "target": 3}, {"source": 7, "target": 4}, {"source": 7, "target": 1},
        ]
        return nodes, links

    elif name == "science":
        nodes = [
            {"id": 0, "name": "Strang: Linear Algebra", "url": "mit.edu/strang", "category": "Darslik", "color": "#2563eb",
             "desc": "Gilbert Strang — Chiziqli algebraning fundamental darsligi.", "keywords": "algebra matritsa svd strang"},
            {"id": 1, "name": "Page & Brin (1998)", "url": "stanford.edu/pagerank", "category": "Maqola", "color": "#059669",
             "desc": "Google qidiruv tizimi va PageRank algoritmi haqidagi asl ilmiy maqola.", "keywords": "google pagerank xos vektor"},
            {"id": 2, "name": "Deep Learning (Goodfellow)", "url": "deeplearningbook.org", "category": "AI Kitob", "color": "#7c3aed",
             "desc": "Neyron tarmoqlar, Least Squares va SVD tatbiqlari.", "keywords": "ai machine learning regression"},
            {"id": 3, "name": "Kermack-McKendrick SIR", "url": "royalsociety.org/sir", "category": "Epidemiologiya", "color": "#dc2626",
             "desc": "Yuqumli kasalliklarning matematik SIR modeli (1927).", "keywords": "sir epidemiya differensial"},
            {"id": 4, "name": "TIU Talaba Maqolasi", "url": "tiu.edu.uz/paper", "category": "PBL Ish", "color": "#d97706",
             "desc": "Chiziqli algebra va DT fanidan amaliy PBL tadqiqot ishi.", "keywords": "tiu pbl loyiha python"},
            {"id": 5, "name": "Runge-Kutta (RK4)", "url": "math.org/rk4", "category": "Sonli usullar", "color": "#0284c7",
             "desc": "Differensial tenglamalarni yuqori aniqlikda sonli yechish usuli.", "keywords": "rk4 eyler ode sonli"},
        ]
        links = [
            {"source": 1, "target": 0}, {"source": 2, "target": 0}, {"source": 2, "target": 1},
            {"source": 4, "target": 0}, {"source": 4, "target": 1}, {"source": 4, "target": 2},
            {"source": 4, "target": 3}, {"source": 4, "target": 5},
            {"source": 3, "target": 5}, {"source": 5, "target": 0}, {"source": 0, "target": 1},
        ]
        return nodes, links

    else:  # spider_trap
        nodes = [
            {"id": 0, "name": "Asosiy Portal", "url": "portal.uz", "category": "Portal", "color": "#2563eb",
             "desc": "Barcha foydalanuvchilar kiradigan asosiy axborot portali.", "keywords": "portal asosiy"},
            {"id": 1, "name": "Yangiliklar Sayti", "url": "news.uz", "category": "Yangilik", "color": "#059669",
             "desc": "Kundalik yangiliklar va maqolalar.", "keywords": "yangilik"},
            {"id": 2, "name": "Spam Tuzoq (Trap)", "url": "spam-trap.xyz", "category": "Tuzoq", "color": "#dc2626",
             "desc": "Faqat o'ziga-o'zi havola beruvchi sayt! Damping factor d=0.85 bo'lmasa butun reytingni yutib yuboradi.",
             "keywords": "spam tuzoq trap"},
            {"id": 3, "name": "Foydali Kutubxona", "url": "lib.uz", "category": "Kutubxona", "color": "#7c3aed",
             "desc": "Elektron kitoblar bazasi.", "keywords": "kitob kutubxona"},
            {"id": 4, "name": "Forum", "url": "forum.uz", "category": "Hamjamiyat", "color": "#d97706",
             "desc": "Muhokamalar maydoni.", "keywords": "forum"},
        ]
        links = [
            {"source": 0, "target": 1}, {"source": 0, "target": 3},
            {"source": 1, "target": 2}, {"source": 3, "target": 2},
            {"source": 4, "target": 0}, {"source": 4, "target": 3},
            {"source": 2, "target": 2},  # O'ziga havola — Spider Trap
        ]
        return nodes, links


# Boshlang'ich holatlarni tayyorlaymiz
def _init_defaults():
    sample_img = create_realistic_sample_photo()
    svd_engine.load_image(sample_img)
    _, jpg_kb = pil_to_data_url(sample_img, "JPEG", 92)
    h, w, c = svd_engine.image_shape
    svd_state["orig_file_kb"] = jpg_kb
    svd_state["bitmap_kb"] = (h * w * c) / 1024.0
    svd_state["current_k"] = 35

    nodes, links = get_rich_pagerank_preset("uz_web")
    pr_engine.set_network(nodes, links)

    x, y, meta = LeastSquaresEngine.get_preset_dataset("housing")
    ml_engine.set_data(x, y, meta)
    ml_engine.fit(degree=1)


_init_defaults()


# =============================================================================
# ASOSIY SAHIFA VA HUJJATLAR
# =============================================================================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/docs/<int:proj_id>")
def download_word_doc(proj_id):
    doc_map = {
        1: os.path.join(BASE_DIR, "PBL_1_Loyiha_SVD_Rasm_Siqish_Qollanma.docx"),
        2: os.path.join(BASE_DIR, "loyiha_2_pagerank", "PBL_2_PageRank_Qollanma.docx"),
        3: os.path.join(BASE_DIR, "loyiha_3_least_squares", "PBL_3_Least_Squares_Qollanma.docx"),
        4: os.path.join(BASE_DIR, "loyiha_4_sir_epidemiya", "PBL_4_SIR_Simulyatsiya_Qollanma.docx"),
    }
    path = doc_map.get(proj_id)
    if not path or not os.path.exists(path):
        return "Qo'llanma fayli topilmadi", 404
    return send_file(path, as_attachment=True, download_name=os.path.basename(path))


# =============================================================================
# 1-LOYIHA API: SVD IMAGE COMPRESSION
# =============================================================================
@app.route("/api/svd/sample")
def api_svd_sample():
    img = create_realistic_sample_photo()
    shape = svd_engine.load_image(img)
    orig_url, jpg_kb = pil_to_data_url(svd_engine.original_image, "JPEG", 92)
    h, w, c = shape
    svd_state["filename"] = "tog_manzarasi_namuna.jpg"
    svd_state["orig_file_kb"] = jpg_kb
    svd_state["bitmap_kb"] = (h * w * c) / 1024.0
    return jsonify({
        "filename": svd_state["filename"],
        "width": w, "height": h, "channels": c,
        "max_k": svd_engine.max_k,
        "orig_file_kb": round(jpg_kb, 1),
        "bitmap_kb": round(svd_state["bitmap_kb"], 1),
        "orig_data_url": orig_url,
    })


@app.route("/api/svd/upload", methods=["POST"])
def api_svd_upload():
    if "image" not in request.files:
        return jsonify({"error": "Rasm fayli tanlanmadi"}), 400
    f = request.files["image"]
    raw_bytes = f.read()
    orig_file_kb = len(raw_bytes) / 1024.0
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        # Tezkor real-vaqt SVD uchun juda katta rasmlarni (max 960px) ehtiyotkorlik bilan moslaymiz
        if max(img.size) > 960:
            img.thumbnail((960, 960), Image.Resampling.LANCZOS)
        shape = svd_engine.load_image(img)
        h, w, c = shape
        orig_url, _ = pil_to_data_url(svd_engine.original_image, "JPEG", 92)
        svd_state["filename"] = f.filename or "yuklangan_rasm.jpg"
        svd_state["orig_file_kb"] = orig_file_kb
        svd_state["bitmap_kb"] = (h * w * c) / 1024.0
        return jsonify({
            "filename": svd_state["filename"],
            "width": w, "height": h, "channels": c,
            "max_k": svd_engine.max_k,
            "orig_file_kb": round(orig_file_kb, 1),
            "bitmap_kb": round(svd_state["bitmap_kb"], 1),
            "orig_data_url": orig_url,
        })
    except Exception as e:
        return jsonify({"error": f"Rasmni o'qishda xatolik: {e}"}), 400


@app.route("/api/svd/compress", methods=["POST"])
def api_svd_compress():
    data = request.get_json() or {}
    k = int(data.get("k", 35))
    recon_img, stats = svd_engine.compress_with_k(k)
    svd_state["current_k"] = stats["k"]
    svd_state["current_img"] = recon_img

    comp_url, real_jpg_kb = pil_to_data_url(recon_img, "JPEG", 88)
    # float16 SVD nazariy bayt hajmi (har bir son 2 bayt, 8-bit bitmap esa 1 bayt)
    svd_raw_kb = (stats["svd_elements"] * 2) / 1024.0
    bitmap_kb = svd_state["bitmap_kb"]

    stats["comp_data_url"] = comp_url
    stats["real_jpg_kb"] = round(real_jpg_kb, 1)
    stats["orig_file_kb"] = round(svd_state["orig_file_kb"], 1)
    stats["bitmap_kb"] = round(bitmap_kb, 1)
    stats["svd_raw_kb"] = round(svd_raw_kb, 1)
    return jsonify(stats)


@app.route("/api/svd/spectrum")
def api_svd_spectrum():
    spec = svd_engine.get_singular_values_data()
    if spec is None:
        return jsonify({"error": "Rasm yuklanmagan"}), 400
    S, cum_energy = spec
    # Grafik tez chizilishi uchun 150 tagacha nuqtani yuboramiz
    limit = min(len(S), 160)
    return jsonify({
        "singular_values": [float(v) for v in S[:limit]],
        "cumulative_energy": [float(v) for v in cum_energy[:limit]],
        "current_k": svd_state["current_k"],
        "max_k": svd_engine.max_k,
    })


@app.route("/api/svd/download")
def api_svd_download():
    fmt = request.args.get("format", "png").lower()
    k = svd_state["current_k"]
    img = svd_state["current_img"]
    if img is None:
        img, _ = svd_engine.compress_with_k(k)

    buf = io.BytesIO()
    if fmt == "npz":
        save_dict = {
            "shape": np.array(svd_engine.image_shape, dtype=np.int32),
            "k": np.array(k, dtype=np.int32),
            "is_rgb": np.array(svd_engine.is_rgb, dtype=bool),
        }
        for ch, (U, S, Vt) in enumerate(svd_engine.svd_cache):
            save_dict[f"U_{ch}"] = U[:, :k].astype(np.float16)
            save_dict[f"S_{ch}"] = S[:k].astype(np.float16)
            save_dict[f"Vt_{ch}"] = Vt[:k, :].astype(np.float16)
        np.savez_compressed(buf, **save_dict)
        buf.seek(0)
        return send_file(buf, mimetype="application/octet-stream", as_attachment=True, download_name=f"svd_rank_{k}.npz")
    elif fmt == "jpg":
        img.convert("RGB").save(buf, format="JPEG", quality=88)
        buf.seek(0)
        return send_file(buf, mimetype="image/jpeg", as_attachment=True, download_name=f"imagebrake_rank_{k}.jpg")
    elif fmt == "webp":
        img.convert("RGB").save(buf, format="WEBP", quality=85)
        buf.seek(0)
        return send_file(buf, mimetype="image/webp", as_attachment=True, download_name=f"imagebrake_rank_{k}.webp")
    else:
        img.save(buf, format="PNG", optimize=True)
        buf.seek(0)
        return send_file(buf, mimetype="image/png", as_attachment=True, download_name=f"imagebrake_rank_{k}.png")


# =============================================================================
# 2-LOYIHA API: GOOGLE PAGERANK
# =============================================================================
@app.route("/api/pagerank/preset")
def api_pr_preset():
    name = request.args.get("name", "uz_web")
    nodes, links = get_rich_pagerank_preset(name)
    pr_engine.set_network(nodes, links)
    return jsonify({"nodes": nodes, "links": links})


@app.route("/api/pagerank/calculate", methods=["POST"])
def api_pr_calculate():
    data = request.get_json() or {}
    nodes = data.get("nodes", [])
    links = data.get("links", [])
    damping = float(data.get("damping", 0.85))
    pr_engine.damping_factor = damping
    pr_engine.set_network(nodes, links)

    scores, history = pr_engine.compute_pagerank_power_iteration()
    pr_engine.compute_pagerank_eigenvectors()

    # Meta ma'lumotlarni (url, desc, keywords, color) ham saqlab qaytaramiz
    node_lookup = {n["id"]: n for n in nodes}
    for sid, sdata in scores.items():
        src_node = node_lookup.get(sid, {})
        sdata["desc"] = src_node.get("desc", "")
        sdata["keywords"] = src_node.get("keywords", "")
        sdata["color"] = src_node.get("color", "#2563eb")
        sdata["url"] = src_node.get("url", sdata.get("url", ""))

    _, M, G = pr_engine.build_matrices()
    return jsonify({
        "scores": scores,
        "iterations": len(history),
        "eigenvalue": pr_engine.eigenvalue,
        "M_text": np.array2string(M, precision=3, suppress_small=True) if M is not None else "",
        "G_text": np.array2string(G, precision=3, suppress_small=True) if G is not None else "",
    })


# =============================================================================
# 3-LOYIHA API: LEAST SQUARES MACHINE LEARNING
# =============================================================================
@app.route("/api/ml/preset")
def api_ml_preset():
    name = request.args.get("name", "housing")
    degree = int(request.args.get("degree", 1))
    x, y, meta = LeastSquaresEngine.get_preset_dataset(name)
    ml_engine.set_data(x, y, meta)
    metrics = ml_engine.fit(degree=degree)
    cx, cy = ml_engine.get_curve_points()
    return jsonify({
        "x": x, "y": y, "meta": meta, "metrics": metrics,
        "curve_x": cx, "curve_y": cy, "matrices": ml_engine.get_matrices_text()
    })


@app.route("/api/ml/fit", methods=["POST"])
def api_ml_fit():
    data = request.get_json() or {}
    x = data.get("x", [])
    y = data.get("y", [])
    degree = int(data.get("degree", 1))
    meta = data.get("meta", ml_engine.meta)
    try:
        ml_engine.set_data(x, y, meta)
        metrics = ml_engine.fit(degree=degree)
        cx, cy = ml_engine.get_curve_points()
        return jsonify({
            "x": list(ml_engine.x), "y": list(ml_engine.y),
            "meta": ml_engine.meta, "metrics": metrics,
            "curve_x": cx, "curve_y": cy, "matrices": ml_engine.get_matrices_text()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/ml/predict", methods=["POST"])
def api_ml_predict():
    data = request.get_json() or {}
    x_val = float(data.get("x", 0.0))
    y_pred = ml_engine.predict(x_val)
    rmse = ml_engine.metrics.get("rmse", 0.0)
    return jsonify({"x": x_val, "y_pred": y_pred, "low": y_pred - rmse, "high": y_pred + rmse})


@app.route("/api/ml/upload_csv", methods=["POST"])
def api_ml_upload_csv():
    if "file" not in request.files:
        return jsonify({"error": "CSV fayl topilmadi"}), 400
    f = request.files["file"]
    degree = int(request.form.get("degree", 1))
    try:
        content = f.read().decode("utf-8", errors="ignore")
        rows = list(csv.reader(io.StringIO(content)))
        x_vals, y_vals = [], []
        x_lbl, y_lbl = "X", "Y"
        for idx, row in enumerate(rows):
            if len(row) < 2:
                continue
            try:
                x_vals.append(float(row[0].strip()))
                y_vals.append(float(row[1].strip()))
            except ValueError:
                if idx == 0:
                    x_lbl, y_lbl = row[0].strip(), row[1].strip()
        if len(x_vals) < 2:
            return jsonify({"error": "CSV faylda kamida 2 ta raqamli (X, Y) qator bo'lishi kerak!"}), 400
        meta = {"title": f"Yuklangan CSV: {f.filename}", "x_label": x_lbl, "y_label": y_lbl, "x_unit": "", "y_unit": ""}
        ml_engine.set_data(x_vals, y_vals, meta)
        metrics = ml_engine.fit(degree=degree)
        cx, cy = ml_engine.get_curve_points()
        return jsonify({
            "x": x_vals, "y": y_vals, "meta": meta, "metrics": metrics,
            "curve_x": cx, "curve_y": cy, "matrices": ml_engine.get_matrices_text()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# =============================================================================
# 4-LOYIHA API: SIR EPIDEMIYA & LOGISTIK POPULYATSIYA (ODE)
# =============================================================================
@app.route("/api/ode/sir", methods=["POST"])
def api_ode_sir():
    d = request.get_json() or {}
    N = float(d.get("N", 10000))
    I0 = float(d.get("I0", 50))
    vacc_pct = float(d.get("vacc_pct", 0.0))
    hospital_cap_pct = float(d.get("hospital_cap_pct", 20.0))
    R0_init = N * (vacc_pct / 100.0)
    # Agar I0 + R0_init > N bo'lsa, moslaymiz
    if I0 + R0_init > N:
        R0_init = max(0.0, N - I0)

    res = ode_engine.simulate_sir(
        N=N, I0=I0, R0_init=R0_init,
        beta=float(d.get("beta", 0.35)),
        gamma=float(d.get("gamma", 0.10)),
        days=float(d.get("days", 120)),
        h=float(d.get("h", 1.5)),
    )
    cap_beds = N * (hospital_cap_pct / 100.0)
    peak_i = res["summary"]["peak_infected"]
    res["summary"]["hospital_cap_beds"] = cap_beds
    res["summary"]["hospital_cap_pct"] = hospital_cap_pct
    res["summary"]["vacc_pct"] = vacc_pct
    res["summary"]["overloaded"] = peak_i > cap_beds
    res["summary"]["overload_amount"] = max(0.0, peak_i - cap_beds)
    # Samarali reproduksiya soni R_eff = R0 * (S0 / N)
    res["summary"]["R_eff"] = res["summary"]["R0"] * (res["params"]["S0"] / N)
    return jsonify(res)


@app.route("/api/ode/logistic", methods=["POST"])
def api_ode_logistic():
    d = request.get_json() or {}
    res = ode_engine.simulate_logistic(
        P0=float(d.get("P0", 50)),
        r=float(d.get("r", 0.25)),
        K=float(d.get("K", 1000)),
        t_end=float(d.get("t_end", 40)),
        h=float(d.get("h", 2.0)),
    )
    return jsonify(res)


if __name__ == "__main__":
    print("=" * 68)
    print("  TIU MathLab — Barcha 4 ta PBL Loyiha Yagona Platformasi")
    print("  Brauzerda oching: http://127.0.0.1:5000")
    print("=" * 68)
    app.run(host="127.0.0.1", port=5000, debug=False)
