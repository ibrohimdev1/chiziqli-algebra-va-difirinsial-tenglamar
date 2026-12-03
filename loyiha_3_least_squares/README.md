# 📈 Least Squares ML Studio — Eng Kichik Kvadratlar Usuli

> **Tashkent International University (TIU)**  
> **Fan:** Chiziqli algebra va differensial tenglamalar (MATH201)  
> **Loyiha turi:** Mustaqil ta'lim (PBL 3-Loyiha — Project-Based Learning)  
> **Mavzu:** Eng kichik kvadratlar usuli (Machine Learning): Berilgan ma'lumotlar bazasi ustida "Least Squares" yordamida trend chizig'ini (Linear Regression) tortuvchi va bashorat qiluvchi dastur.

---

## 📌 Loyiha Haqida

Chiziqli regressiya — Machine Learning va Data Science sohasining poydevoridir. Ushbu dastur berilgan ma'lumotlar bazasi ustida chiziqli algebraning **ortogonal proyeksiya** va **normal tenglamalar** usuli yordamida eng optimal trend chizig'ini quradi hamda yangi qiymatlar uchun aniq bashorat beradi.

---

## 🧮 Matematik Asos (Normal Tenglamalar)

Berilgan $(x_i, y_i)$ kuzatuvlar uchun dizayn matritsasi $X$ va maqsad vektori $y$ tuziladi:

$$\min_{\beta} \| y - X\beta \|_2^2$$

Xatolik vektori ustun fazosiga ortogonal bo'lishi shartidan **Normal tenglamalar sistemasi** kelib chiqadi:

$$(X^T X)\beta = X^T y \implies \beta = (X^T X)^{-1} X^T y$$

Model aniqligi **Determinatsiya koeffitsiyenti ($R^2$)**, **MSE**, **RMSE** va **MAE** metrikalari bilan baholanadi.

---

## 🚀 Ishga Tushirish

### 1-USUL: Web Dastur (Brauzerda — Tavsiya etiladi)
```bash
python loyiha_3_least_squares/web_app_regression.py
```
Brauzerda oching: **http://127.0.0.1:5002**

### 2-USUL: Desktop Ilova (Tkinter + Matplotlib)
`loyiha_3_least_squares/ISHGA_TUSHIRISH_REGRESSION.bat` fayliga 2 marta bosing yoki:
```bash
python loyiha_3_least_squares/main_regression.py
```

### 3-USUL: Avtomatik Sinov
```bash
python loyiha_3_least_squares/test_regression.py
```

---
*Tashkent International University (TIU) — 2026*
