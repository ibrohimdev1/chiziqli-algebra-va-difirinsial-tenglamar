# 🦠 ODE Simulyatsiya Lab — SIR Epidemiya & Logistik Populyatsiya

> **Tashkent International University (TIU)**  
> **Fan:** Chiziqli algebra va differensial tenglamalar (MATH201)  
> **Loyiha turi:** Mustaqil ta'lim (PBL 4-Loyiha — Project-Based Learning)  
> **Mavzu:** Kompyuter simulyatsiyasi (Epidemiya/Populyatsiya): Eyler va Runge-Kutta usullari yordamida kasallik tarqalishi (SIR) yoki logistik populyatsiyani vaqt bo'yicha modellashtiruvchi grafik dastur.

---

## 📌 Loyiha Haqida

Ushbu dastur oddiy differensial tenglamalar (ODE) sistemalarini kompyuterda **Eyler (Euler)** va **4-tartibli Runge-Kutta (RK4)** sonli usullari orqali yechadi va natijalarni real vaqt rejimida grafiklarda taqqoslaydi.

---

## 🧮 Matematik Modellar

### 1. SIR Epidemiya Sistemasi:
$$\frac{dS}{dt} = -\beta \frac{SI}{N}, \qquad \frac{dI}{dt} = \beta \frac{SI}{N} - \gamma I, \qquad \frac{dR}{dt} = \gamma I$$

* $R_0 = \frac{\beta}{\gamma}$ — bazaviy reproduksiya soni ($R_0 > 1$ bo'lsa epidemiya avj oladi, $R_0 < 1$ bo'lsa so'nadi).

### 2. Logistik Populyatsiya Tenglamasi:
$$\frac{dP}{dt} = r P \left(1 - \frac{P}{K}\right)$$

### 3. Sonli Usullar Taqqoslanishi:
* **Eyler usuli:** $y_{n+1} = y_n + h f(t_n, y_n)$ — 1-tartibli aniqlik, xatolik $O(h)$.
* **Runge-Kutta (RK4):** $y_{n+1} = y_n + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$ — 4-tartibli aniqlik, xatolik $O(h^4)$.

---

## 🚀 Ishga Tushirish

### 1-USUL: Web Simulyator (Brauzerda — Tavsiya etiladi)
```bash
python loyiha_4_sir_epidemiya/web_app_simulation.py
```
Brauzerda oching: **http://127.0.0.1:5003**

### 2-USUL: Desktop Ilova (Tkinter + Matplotlib)
`loyiha_4_sir_epidemiya/ISHGA_TUSHIRISH_SIMULATION.bat` fayliga 2 marta bosing yoki:
```bash
python loyiha_4_sir_epidemiya/main_simulation.py
```

### 3-USUL: Avtomatik Test va Xatoliklar Jadvali
```bash
python loyiha_4_sir_epidemiya/test_simulation.py
```

---
*Tashkent International University (TIU) — 2026*
