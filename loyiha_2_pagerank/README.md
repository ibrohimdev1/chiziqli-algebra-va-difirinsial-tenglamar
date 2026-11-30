# 🔍 Google PageRank Simulyatori — Chiziqli Algebra va Veb-qidiruv

> **Tashkent International University (TIU)**  
> **Fan:** Chiziqli algebra va differensial tenglamalar (MATH201)  
> **Loyiha turi:** Mustaqil ta'lim (PBL 2-Loyiha — Project-Based Learning)  
> **Mavzu:** Qidiruv tizimlari asosi (PageRank): Xos sonlar va xos vektorlar yordamida veb-saytlar tarmog'ining mantiqiy modelini tuzish va ularni reytinglash.

---

## 📌 Loyiha Haqida

Ushbu loyiha Google kompaniyasining poydevori bo'lgan **PageRank** algoritmini modellashtirishga bag'ishlangan. Algoritm internetdagi veb-sahifalarning muhimlik darajasini ularning bir-biriga bergan giperhavolalari (linklari) orqali hisoblab beradi.

Loyiha butunlay chiziqli algebraning **Xos sonlar (Eigenvalues)**, **Xos vektorlar (Eigenvectors)**, **Markov zanjirlari** va **Perron-Frobenius teoremasi** asosiga qurilgan.

---

## 🧮 Matematik Asos

### 1. Stoxastik o'tish matritsasi ($M$):
Agar $j$-saytdan chiquvchi $L(j)$ ta havola bo'lsa, tasodifiy foydalanuvchi ulardan birini tanlash ehtimoli:
$$M_{ij} = \frac{A_{ij}}{L(j)}$$

### 2. Damping factor va Google matritsasi ($G$):
Foydalanuvchi $d=0.85$ ehtimol bilan havolalar bo'ylab ketadi, $1-d = 0.15$ ehtimol bilan ixtiyoriy boshqa saytga teleportatsiya qiladi:
$$G = d \cdot M + \frac{1-d}{N} \cdot E$$

### 3. Xos vektor tenglamasi (Perron-Frobenius Teoremasi):
$$G \cdot r = \lambda \cdot r$$
Ustun-stoxastik matritsa uchun eng katta xos son aynan **$\lambda = 1$** ga teng bo'ladi. Unga mos keluvchi musbat xos vektor **$r$** har bir saytning **PageRank** ballini ifodalaydi!

### 4. Quvvat iteratsiyasi (Power Iteration):
$$r^{(t+1)} = d \cdot M \cdot r^{(t)} + \frac{1-d}{N} \cdot \mathbf{1}$$

---

## 👥 5 Talaba Uchun Rollar Taqsimoti (PBL Standarti)

1. **Team Lead / Math Modeler:** $G \cdot r = \lambda r$ tenglamasi, xos son $\lambda=1$ ekani va Perron-Frobenius teoremasi isboti.
2. **Backend Developer:** `pagerank_engine.py` da stoxastik matritsalar va quvvat iteratsiyasini kodlash.
3. **Data Engineer:** Veb-tarmoq topologiyasi, bog'liqlik matritsasi $A$, dangling nodes (tupik saytlar) bilan ishlash.
4. **UI/UX Designer:** HTML5 Canvas interaktiv veb tarmoq grafigi (`web_app_pagerank.py`) va Desktop interfeysi (`gui_pagerank.py`).
5. **QA & Documenter:** `test_pagerank.py` orqali turli tarmoqlarni testlash va to'liq Word hisoboti.

---

## 🚀 Ishga Tushirish

### 1-USUL: Web Simulyator (Brauzerda — Tavsiya etiladi)
```bash
python web_app_pagerank.py
```
Brauzerda oching: **http://127.0.0.1:5001**

### 2-USUL: Desktop Interfeysi (Windows Tkinter)
`ISHGA_TUSHIRISH_PAGERANK.bat` fayliga 2 marta bosing yoki:
```bash
python main_pagerank.py
```

### 3-USUL: Sinov va Natijalar Jadvalini Chiqarish
```bash
python test_pagerank.py
```

---
*Tashkent International University (TIU) — 2026*
