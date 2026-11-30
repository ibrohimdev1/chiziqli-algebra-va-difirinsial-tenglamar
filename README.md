# ⚡ ImageBrake — SVD Image Compression

> **Tashkent International University (TIU)**  
> **Fan:** Chiziqli algebra va differensial tenglamalar (MATH201)  
> **Loyiha turi:** Mustaqil ta'lim (PBL 1-Loyiha — Project-Based Learning)  
> **Mavzu:** Ma'lumotlarni qisish (Image Compression) va Matritsalar: SVD yoyilma orqali tasvir hajmini qisqartirish dasturiy ta'minoti

---

## 📌 Loyiha Haqida

Ushbu loyiha chiziqli algebraning eng qudratli algoritmlaridan biri bo'lgan **SVD (Singular Value Decomposition — Singulyar Qiymatlar Yoyilmasi)** yordamida raqamli tasvirlarning hajmini sifatini saqlagan holda keskin qisqartirishga bag'ishlangan.

Dastur mashhur **HandBrake** video kompressori falsafasi asosida yaratilgan bo'lib, fotosuratlarni matritsaviy tahlil orqali siqadi va natijani real vaqt rejimida ko'rsatadi.

---

## 🧮 Matematik Asos (SVD & Eckart-Young Teoremasi)

Ixtiyoriy $m \times n$ o'lchamli tasvir matritsasi $A$ quyidagi ko'rinishda 3 ta matritsaga ajratiladi:

$$A = U \Sigma V^T$$

* **$U$ ($m \times m$):** Chap singulyar vektorlar ortogonal matritsasi.
* **$\Sigma$ ($m \times n$):** Bosh diagonalida kamayuvchi singulyar qiymatlar joylashgan diagonal matritsa: $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0$.
* **$V^T$ ($n \times n$):** O'ng singulyar vektorlar transponirlangan ortogonal matritsasi.

### Rank-$k$ yaqinlashuvi:
Tasvirni siqish uchun faqat dastlabki eng katta $k$ ta singulyar qiymat saqlanadi ($k \ll \min(m, n)$):

$$A_k = \sum_{i=1}^k \sigma_i u_i v_i^T = U_k \Sigma_k V_k^T$$

### Xotira tejamkorligi hisobi:
* **Asl tasvir sonlari:** $m \times n$
* **SVD rank-$k$ sonlari:** $k \times (m + n + 1)$
* **Tejamkorlik:** $\left(1 - \frac{k(m + n + 1)}{m \cdot n}\right) \times 100\%$

---

## 📊 O'tkazilgan Sinov Natijalari ($400 \times 300$ px RGB tasvir)

| Rank ($k$) | Saqlangan sonlar | Xotira tejamkorligi | Saqlangan energiya | PSNR (dB) | Sifat darajasi |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **$k = 5$** | 10,515 | **97.1 %** | 98.18 % | 22.51 dB | Past (Eskiz) |
| **$k = 15$** | 31,545 | **91.2 %** | 99.20 % | 26.12 dB | O'rtacha |
| **$k = 30$** | 63,090 | **82.5 %** | 99.67 % | 29.97 dB | Yaxshi (Tavsiya) |
| **$k = 60$** | 126,180 | **65.0 %** | 99.90 % | **35.13 dB** | **A'lo (Farq deyarli sezilmaydi)** |
| **$k = 100$** | 210,300 | **41.6 %** | 99.97 % | 40.40 dB | Mukammal |

---

## 👥 Jamoa Rollari (5 Talaba — PBL Standarti)

1. **Team Lead / Math Modeler:** Matematik model, SVD yoyilmasi va Eckart-Young teoremasi isboti.
2. **Backend Developer:** `svd_engine.py` da kanallar bo'yicha SVD hisoblash va rank-$k$ tiklash kodi.
3. **Data Engineer:** Rasm piksellarini massivga o'tkazish, clipping ($[0, 255]$) va `.npz` arxivlash.
4. **UI/UX Designer:** HandBrake uslubidagi veb (`web_app.py`) va desktop (`gui_app.py`) interfeysi.
5. **QA & Documenter:** `test_compression.py` testlari, PSNR/MSE tahlili va to'liq Word hisoboti.

---

## 🚀 Ishga Tushirish Yo'riqnomasi

### Talab qilinadigan kutubxonalar:
```bash
pip install numpy pillow matplotlib flask python-docx
```

### 1-USUL: Web Dastur (Brauzer orqali — Tavsiya etiladi)
```bash
python web_app.py
```
Brauzerda oching: **http://127.0.0.1:5000**

### 2-USUL: Desktop Interfeysi (Windows Tkinter)
Windows'da `ISHGA_TUSHIRISH.bat` fayliga 2 marta bosing yoki terminalda:
```bash
python main.py
```

### 3-USUL: Benchmark Testlarini Ishga Tushirish
```bash
python test_compression.py
```

---

## 📁 Loyiha Strukturasi

```text
├── svd_engine.py                         # SVD hisoblash va siqish matematik backend moduli
├── web_app.py                            # Flask asosidagi zamonaviy Web interfeys
├── gui_app.py                            # Tkinter + Matplotlib Desktop ilovasi
├── main.py                               # Boshqaruv / kirish fayli
├── test_compression.py                   # Avtomatik sinov va metrikalar jadvali
├── ISHGA_TUSHIRISH.bat                   # Desktop ilovani bir bosishda ishga tushirish
├── PBL_1_Loyiha_SVD_Rasm_Siqish_Qollanma.docx  # To'liq izohlangan rasmiy Word hujjati
├── 2_1_ChA_va_DT(kunduzg)_uzb+.docx      # TIU fan sillabusi
├── hill_cipher_guide2.pdf                # PBL yo'riqnoma
└── test_outputs/                         # Sinov natijalari va siqilgan namunalar
```

---
*Tashkent International University (TIU) — 2026*
