# 🎓 Tashkent International University (TIU)
## Chiziqli Algebra va Differensial Tenglamalar (MATH201)
### Mustaqil Ta'lim — PBL Loyihalar To'plami (Project-Based Learning)

Ushbu repository TIU axborot texnologiyalari yo'nalishlari talabalari uchun chiziqli algebraning amaliy tatbiqlariga bag'ishlangan **2 ta to'liq dasturiy loyiha**ni o'z ichiga oladi:

---

## 📚 Loyihalar Mundarijasi

| № | Loyiha Nomi | Asosiy Matematik Mavzu | Papkasi / Havolasi | Port |
|:---:|---|---|:---:|:---:|
| **1** | **ImageBrake: SVD orqali tasvirlarni siqish** | Singulyar Qiymatlar Yoyilmasi (SVD), Rank-$k$ yaqinlashuvi, Frobenius normasi | *Asosiy jildda* | `5000` |
| **2** | **Google PageRank: Veb-saytlarni reytinglash** | Xos sonlar va Xos vektorlar (Eigenvalues/vectors), Perron-Frobenius teoremasi, Markov zanjiri | [`loyiha_2_pagerank/`](loyiha_2_pagerank/) | `501` |

---

## 🌟 1-Loyiha: SVD Image Compression (ImageBrake)

Raqamli tasvirlarning hajmini sifatni saqlagan holda keskin qisqartirish dasturi (HandBrake falsafasi asosida).

* **Matematik formulasi:** $A = U \Sigma V^T \implies A_k = U_k \Sigma_k V_k^T$
* **Tejamkorlik:** $m \times n$ ta son o'rniga $k(m + n + 1)$ ta son saqlanadi (82.5% xotira tejaladi).
* **Sifat nazorati:** PSNR > 35 dB (inson ko'zi originaldan farqni ilg'amaydi).
* **Ishga tushirish (Web):** `python web_app.py` -> [http://127.0.0.1:5000](http://127.0.0.1:5000)
* **Desktop:** `ISHGA_TUSHIRISH.bat`
* **Word hisoboti:** `PBL_1_Loyiha_SVD_Rasm_Siqish_Qollanma.docx`

---

## 🔍 2-Loyiha: Google PageRank Simulyatori

Google qidiruv tizimining poydevori: veb-saytlar tarmog'idagi giperhavolalarni tahlil qilib, ularning nufuzini hisoblash.

* **Matematik formulasi:** $G \cdot r = \lambda \cdot r$
* **Perron-Frobenius teoremasi:** Dominant xos qiymat har doim $\lambda = 1.0$ bo'ladi va unga mos xos vektor $r$ — saytlarning PageRank ballini ifodalaydi.
* **Damping factor:** $d = 0.85$ (85% havola bo'yicha yurish, 15% tasodifiy sakrash).
* **Ishga tushirish (Web):** `python loyiha_2_pagerank/web_app_pagerank.py` -> [http://127.0.0.1:5001](http://127.0.0.1:5001)
* **Desktop:** `loyiha_2_pagerank/ISHGA_TUSHIRISH_PAGERANK.bat`
* **Word hisoboti:** `loyiha_2_pagerank/PBL_2_PageRank_Qollanma.docx`

---

## 👥 Har bir loyihada 5 ta talabaning roli (PBL Standarti)

1. **Talaba 1 (Team Lead / Math Modeler):** Formulalar, teoremalar va nazariy isbotlar.
2. **Talaba 2 (Backend Developer):** `numpy` yordamida matritsaviy hisoblashlar va algoritmlar.
3. **Talaba 3 (Data Engineer):** Ma'lumotlar bilan ishlash (rasmlar, tarmoq grafigi, arxivlash).
4. **Talaba 4 (UI/UX Designer):** Interaktiv zamonaviy Web va Desktop grafik interfeyslari.
5. **Talaba 5 (QA & Documenter):** Benchmark testlari va to'liq Word hisobotlari.

---
*Tashkent International University (TIU) — 2026*
