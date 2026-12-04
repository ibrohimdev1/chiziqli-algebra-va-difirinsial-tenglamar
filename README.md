# 🎓 Tashkent International University (TIU)
## Chiziqli Algebra va Differensial Tenglamalar (MATH201)
### Mustaqil Ta'lim — Barcha 4 ta PBL Loyihalar To'plami (Project-Based Learning)

Ushbu repository TIU axborot texnologiyalari yo'nalishlari talabalari uchun sillabusda belgilangan **barcha 4 ta mustaqil ta'lim (PBL) loyihasini** bitta zamonaviy yagona veb-platformada (**TIU MathLab**) jamlaydi.

### 🚀 Barcha 4 ta loyihani bir marta ochish (Tavsiya etiladi!)
```bash
python platform_app.py
```
Yoki Windowsʼda **`ISHGA_TUSHIRISH_HAMMASI.bat`** fayliga 2 marta bosing va brauzerda oching:  
👉 **http://127.0.0.1:5000**

Bitta sahifada barcha 4 ta loyiha, Yorugʻ/Tungi rejim, real hayotiy boshqaruvlar va tayyor Word (`.docx`) qoʻllanmalarni yuklab olish tugmalari mavjud!

---

## 📚 Loyihalar Mundarijasi

| № | Loyiha Nomi | Asosiy Matematik Mavzu | Papkasi / Havolasi | Port |
|:---:|---|---|:---:|:---:|
| **1** | **ImageBrake: SVD orqali tasvirlarni siqish** | Singulyar Qiymatlar Yoyilmasi (SVD), Rank-$k$ yaqinlashuvi, Frobenius normasi | *Asosiy jildda* | `5000` |
| **2** | **Google PageRank: Veb-saytlarni reytinglash** | Xos sonlar va Xos vektorlar (Eigenvalues/vectors), Perron-Frobenius teoremasi, Markov zanjiri | [`loyiha_2_pagerank/`](loyiha_2_pagerank/) | `5001` |
| **3** | **Least Squares ML Studio: Linear Regression** | Eng kichik kvadratlar usuli, Normal tenglamalar $(X^T X)\beta = X^T y$, $R^2$ / RMSE | [`loyiha_3_least_squares/`](loyiha_3_least_squares/) | `5002` |
| **4** | **ODE Simulyatsiya Lab: SIR & Populyatsiya** | Oddiy differensial tenglamalar, Eyler $O(h)$ va 4-tartibli Runge-Kutta (RK4) $O(h^4)$ usullari | [`loyiha_4_sir_epidemiya/`](loyiha_4_sir_epidemiya/) | `5003` |

---

## 🌟 1-Loyiha: SVD Image Compression (ImageBrake)

Raqamli tasvirlarning hajmini sifatni saqlagan holda keskin qisqartirish dasturi (HandBrake falsafasi asosida).

* **Matematik formulasi:** $A = U \Sigma V^T \implies A_k = U_k \Sigma_k V_k^T$
* **Tejamkorlik:** $m \times n$ ta son o'rniga $k(m + n + 1)$ ta son saqlanadi (82.5% xotira tejaladi).
* **Sifat nazorati:** PSNR > 35 dB (inson ko'zi originaldan farqni ilg'amaydi).
* **Ishga tushirish (Web):** `python web_app.py` -> http://127.0.0.1:5000
* **Desktop:** `ISHGA_TUSHIRISH.bat`
* **Word hisoboti:** `PBL_1_Loyiha_SVD_Rasm_Siqish_Qollanma.docx`

---

## 🔍 2-Loyiha: Google PageRank Simulyatori

Google qidiruv tizimining poydevori: veb-saytlar tarmog'idagi giperhavolalarni tahlil qilib, ularning nufuzini hisoblash.

* **Matematik formulasi:** $G \cdot r = \lambda \cdot r$
* **Perron-Frobenius teoremasi:** Dominant xos qiymat har doim $\lambda = 1.0$ bo'ladi va unga mos xos vektor $r$ — saytlarning PageRank ballini ifodalaydi.
* **Damping factor:** $d = 0.85$ (85% havola bo'yicha yurish, 15% tasodifiy sakrash).
* **Ishga tushirish (Web):** `python loyiha_2_pagerank/web_app_pagerank.py` -> http://127.0.0.1:5001
* **Desktop:** `loyiha_2_pagerank/ISHGA_TUSHIRISH_PAGERANK.bat`
* **Word hisoboti:** `loyiha_2_pagerank/PBL_2_PageRank_Qollanma.docx`

---

## 📈 3-Loyiha: Eng Kichik Kvadratlar Usuli (Machine Learning — Least Squares)

Berilgan ma'lumotlar bazasi ustida chiziqli va polinomial trend chizig'ini tortuvchi hamda yangi qiymatlarni bashorat qiluvchi dastur.

* **Matematik formulasi:** $(X^T X)\beta = X^T y \implies \beta = (X^T X)^{-1} X^T y$
* **Imkoniyatlar:** 4 ta tayyor dataset (uy narxlari, talaba ballari, IT maoshlar, tormoz masofasi), CSV yuklash, grafikda sichqoncha bilan yangi nuqta qo'shish, Normal tenglama matritsalarini ko'rish.
* **Ishga tushirish (Web):** `python loyiha_3_least_squares/web_app_regression.py` -> http://127.0.0.1:5002
* **Desktop:** `loyiha_3_least_squares/ISHGA_TUSHIRISH_REGRESSION.bat`
* **Word hisoboti:** `loyiha_3_least_squares/PBL_3_Least_Squares_Qollanma.docx`

---

## 🦠 4-Loyiha: Kompyuter Simulyatsiyasi (SIR Epidemiya & Logistik Populyatsiya)

Eyler va 4-tartibli Runge-Kutta (RK4) sonli usullari yordamida kasallik tarqalishi (SIR) va logistik populyatsiyani vaqt bo'yicha modellashtiruvchi grafik dastur.

* **SIR sistemasi:** $\frac{dS}{dt} = -\beta \frac{SI}{N}$, $\frac{dI}{dt} = \beta \frac{SI}{N} - \gamma I$, $\frac{dR}{dt} = \gamma I$, $R_0 = \frac{\beta}{\gamma}$
* **Logistik model:** $\frac{dP}{dt} = rP(1 - P/K)$ — aniq analitik yechimga nisbatan Eyler $O(h)$ va RK4 $O(h^4)$ xatoliklari taqqoslanadi.
* **Ishga tushirish (Web):** `python loyiha_4_sir_epidemiya/web_app_simulation.py` -> http://127.0.0.1:5003
* **Desktop:** `loyiha_4_sir_epidemiya/ISHGA_TUSHIRISH_SIMULATION.bat`
* **Word hisoboti:** `loyiha_4_sir_epidemiya/PBL_4_SIR_Simulyatsiya_Qollanma.docx`

---

## 👥 Har bir loyihada 5 ta talabaning roli (PBL Standarti)

1. **Talaba 1 (Team Lead / Math Modeler):** Formulalar, teoremalar va nazariy isbotlar.
2. **Talaba 2 (Backend Developer):** `numpy` yordamida matritsaviy va sonli hisoblash algoritmlari.
3. **Talaba 3 (Data Engineer):** Ma'lumotlar bilan ishlash (rasmlar, tarmoq grafigi, CSV datasetlar, simulyatsiya parametrlari).
4. **Talaba 4 (UI/UX Designer):** Interaktiv zamonaviy Web va Desktop grafik interfeyslari.
5. **Talaba 5 (QA & Documenter):** Benchmark testlari va to'liq Word hisobotlari.

---
*Tashkent International University (TIU) — 2026*
