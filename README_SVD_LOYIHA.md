# TIU Chiziqli Algebra va Differensial Tenglamalar
## Mustaqil Ta'lim (PBL 1-Loyiha): SVD yordamida tasvirlarni siqish (ImageBrake)

> **Loyiha nomi:** Ma'lumotlarni qisish (Image Compression) va Matritsalar: SVD yoyilma orqali tasvir hajmini qisqartirish dasturi  
> **Universitet:** Tashkent International University (TIU)  
> **Fan:** Chiziqli algebra va differensial tenglamalar (MATH201)  
> **Dastur nomi:** **ImageBrake** (HandBrake dasturi falsafasi asosida yaratilgan tasvir kompressori)

---

## 1. HandBrake bilan o'xshashlik va Farqi

| Xususiyat | Video kompressor (HandBrake) | Bizning dastur (ImageBrake) |
|---|---|---|
| **Vazifasi** | Video o'lchamini sifatni saqlagan holda kichraytirish | Rasm o'lchamini sifatni saqlagan holda kichraytirish |
| **Asosiy algoritmi** | DCT (Discrete Cosine Transform), H.264/H.265/AV1 | **SVD (Singular Value Decomposition)** chiziqli algebra |
| **Interfeysi** | Fayl yuklash, sifat slayderi, ikki tomonlama solishtirish, eksport | Fayl yuklash, Rank-$k$ slayderi, Asl va Siqilgan rasm yonma-yon, eksport |
| **Sifat nazorati** | Bitrate / CRF | **PSNR (dB)**, **MSE**, Saqlangan energiya (%) |

---

## 2. Matematik Nazariya (Team Lead & Math Modeler uchun)

### 2.1. SVD (Singular Value Decomposition)
Ixtiyoriy $m \times n$ o'lchamli $A$ matritsasi (tasvirning rangli kanali yoki oq-qora matritsasi) quyidagicha yoyiladi:
$$A = U \Sigma V^T$$

Bu yerda:
* $U$ — $m \times m$ o'lchamli ortogonal matritsa ($U^T U = I$, chap singulyar vektorlar);
* $\Sigma$ — $m \times n$ o'lchamli diagonal matritsa, bosh diagonalida kamayib boruvchi singulyar qiymatlar joylashgan: $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0$;
* $V^T$ — $n \times n$ o'lchamli ortogonal matritsa ($V^T V = I$, o'ng singulyar vektorlar).

### 2.2. Rank-$k$ yaqinlashuvi (Eckart-Young-Mirsky Teoremasi)
Tasvirni siqish uchun barcha singulyar qiymatlarni saqlash shart emas. Biz faqat eng katta $k$ ta singulyar qiymatni olamiz ($k \ll \min(m, n)$):
$$A_k = \sum_{i=1}^k \sigma_i u_i v_i^T = U_k \Sigma_k V_k^T$$

### 2.3. Xotira tejamkorligi (Compression Ratio)
* **Asl tasvir talab qiladigan sonlar:** $m \times n$
* **Rank-$k$ SVD talab qiladigan sonlar:** $k \times (m + n + 1)$
* **Tejamkorlik formulasi:**
$$\text{Tejamkorlik (\%)} = \left(1 - \frac{k(m + n + 1)}{m \cdot n}\right) \times 100\%$$

*Masalan:* $300 \times 400$ rasmni $k=30$ bilan siqsak:
* Aslida: $120,000$ ta son;
* SVD da: $30 \times (300 + 400 + 1) = 21,030$ ta son;
* **Tejamkorlik:** $82.5\%$ xotira tejaladi ($5.7\times$ kamroq son saqlanadi)!

### 2.4. Sifat o'lchovlari: MSE va PSNR
* **MSE (Mean Squared Error):**
$$MSE = \frac{1}{m \cdot n} \sum_{i=1}^m \sum_{j=1}^n (A(i, j) - A_k(i, j))^2$$
* **PSNR (Peak Signal-to-Noise Ratio):**
$$PSNR = 20 \cdot \log_{10}\left(\frac{255}{\sqrt{MSE}}\right)$$
*PSNR > 30 dB bo'lsa, inson ko'zi original bilan siqilgan rasm o'rtasidagi farqni deyarli ilg'ay olmaydi.*

---

## 3. Dasturiy ta'minot tuzilishi (Arxitektura)

Loyiha quyidagi modullardan iborat:
1. [svd_engine.py](file:///c:/Users/HP/OneDrive/Рабочий%20стол/chiziqli%20algebra%20va%20difirinsial%20tenglamalar/svd_engine.py): SVD hisoblash, kanallarni ajratish, rank-$k$ tiklash, MSE/PSNR va maxsus arxivlash dvigateli.
2. [gui_app.py](file:///c:/Users/HP/OneDrive/Рабочий%20стол/chiziqli%20algebra%20va%20difirinsial%20tenglamalar/gui_app.py): HandBrake uslubidagi zamonaviy interfeys (Tkinter + ttk + Matplotlib).
3. [main.py](file:///c:/Users/HP/OneDrive/Рабочий%20стоil/chiziqli%20algebra%20va%20difirinsial%20tenglamalar/main.py): Dasturni bir bosishda ishga tushiruvchi kirish nuqtasi.
4. [test_compression.py](file:///c:/Users/HP/OneDrive/Рабочий%20стол/chiziqli%20algebra%20va%20difirinsial%20tenglamalar/test_compression.py): Avtomatik sinov va hisobot jadvalini chiqaruvchi benchmark moduli.

---

## 4. Jamoa a'zolari vazifalari taqsimoti (PBL 5 ta talaba)

Sillabus talabiga muvofiq, loyihada 5 ta talabaning roli:
* **1-talaba (Team Lead / Math Modeler):** SVD formulasini, Frobenius normasini, Eckart-Young teoremasini va xotira tejamkorligi hisobini tushuntirib beradi.
* **2-talaba (Backend Developer):** `svd_engine.py` dagi `np.linalg.svd`, matritsalar ko'paytmasi va rank-$k$ matritsasini qayta yig'ish kodini tushuntiradi.
* **3-talaba (Data Engineer):** R, G, B kanallarini matritsaga o'tkazish, normalizatsiya, clipping ($[0, 255]$) va `.npz` sof SVD arxiviga yozishni tushuntiradi.
* **4-talaba (UI/UX & Visualizer):** `gui_app.py` da HandBrake uslubidagi yonma-yon tasvir namoyishi, slayder va Matplotlib singulyar spektr grafigini namoyish qiladi.
* **5-talaba (QA & Documenter):** `test_compression.py` orqali turli $k$ qiymatlarida o'tkazilgan testlar va ushbu taqdimot hujjatlarini taqdim etadi.

---

## 5. Dasturni ishga tushirish yo'riqnomasi

1. Buyruqlar satrida (Terminal / PowerShell):
   ```bash
   python main.py
   ```
2. Dastur ochilganda:
   * **🎨 Namuna rasm:** Tugmasini bossangiz, darhol demo rasm yuklanadi.
   * **📂 Rasm ochish:** O'zingizning kompyuteringizdagi istalgan fotosuratni (PNG, JPG, BMP) yuklaysiz.
   * **🎛️ Slayder:** Slayderni surib $k$ qiymatini o'zgartiring va o'ng tarafdagi siqilgan tasvir sifatini real vaqt rejimida kuzating.
   * **📈 Singulyar spektr grafigi:** Singulyar sonlarning qanchalik tez kamayishini ilmiy grafikda ko'ring.
   * **💾 Siqilgan rasmni saqlash:** Natijani kompyuteringizga saqlab oling.
