"""
regression_engine.py
====================
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani (MATH201)
PBL 3-Loyiha: Eng kichik kvadratlar usuli (Machine Learning — Linear Regression).

Mavzu: Berilgan ma'lumotlar bazasi ustida "Least Squares" yordamida
       trend chizig'ini (Linear/Polynomial Regression) tortuvchi va bashorat qiluvchi dastur.

MUHIM MATEMATIK NAZARIYA:
--------------------------
1. Masalaning qo'yilishi:
   Bizga n ta kuzatuv nuqtalari berilgan: (x_1, y_1), (x_2, y_2), ..., (x_n, y_n).
   Chiziqli bog'liqlik modeli:
       y_hat = beta_0 + beta_1 * x
   Matritsa ko'rinishida (Dizayn matritsasi X):
       X = [[1, x_1],
            [1, x_2],
            ...
            [1, x_n]],    beta = [[beta_0], [beta_1]],    y = [[y_1], ..., [y_n]]

   Umuman d-darajali polinom uchun Vandermonde matritsasi:
       X[i, j] = (x_i)^j,   j = 0, 1, ..., d

2. Eng kichik kvadratlar mezoni (Ordinary Least Squares — OLS):
   Xatolik vektorining Evklid normasi kvadratini minimallashtiramiz:
       min || y - X * beta ||_2^2 = min sum_{i=1}^n (y_i - y_hat_i)^2

3. Normal tenglamalar sistemasi (Ortogonal proyeksiya):
   Xatolik vektori (y - X*beta) ustun fazosiga ortogonal bo'lishi shart:
       X^T * (y - X * beta) = 0
       (X^T * X) * beta = X^T * y
   Yechim (agar X^T * X teskarilanuvchi bo'lsa):
       beta = (X^T * X)^(-1) * X^T * y

4. Model sifatini baholash metrikalari:
   - MSE (O'rtacha kvadratik xatolik): (1/n) * sum (y_i - y_hat_i)^2
   - RMSE (Ildiz o'rtacha kvadratik xatolik): sqrt(MSE)
   - MAE (O'rtacha absolyut xatolik): (1/n) * sum |y_i - y_hat_i|
   - R^2 (Determinatsiya koeffitsiyenti): 1 - SS_res / SS_tot (1.0 ga yaqin bo'lsa a'lo!)
"""

import numpy as np
import math


class LeastSquaresEngine:
    """
    Chiziqli algebraning Normal Tenglamalari (X^T X beta = X^T y) orqali
    chiziqli va polinomial regressiya modelini quruvchi dvigatel.
    """

    def __init__(self):
        self.x = np.array([], dtype=np.float64)
        self.y = np.array([], dtype=np.float64)
        self.degree = 1
        self.meta = {
            'title': "Ma'lumotlar to'plami",
            'x_label': 'X',
            'y_label': 'Y',
            'x_unit': '',
            'y_unit': ''
        }

        # Hisoblangan matritsalar va koeffitsiyentlar
        self.X_design = None
        self.XtX = None
        self.Xty = None
        self.beta = None
        self.metrics = {}

    def set_data(self, x_values, y_values, meta=None):
        """
        1-QADAM: Kiruvchi ma'lumotlar (dataset) ni o'rnatish va tozalash.
        """
        x_arr = np.asarray(x_values, dtype=np.float64).flatten()
        y_arr = np.asarray(y_values, dtype=np.float64).flatten()

        # Faqat yaroqli (NaN va Inf bo'lmagan) juftliklarni qoldiramiz
        mask = np.isfinite(x_arr) & np.isfinite(y_arr)
        self.x = x_arr[mask]
        self.y = y_arr[mask]

        if meta:
            self.meta.update(meta)

        if len(self.x) < 2:
            raise ValueError("Regressiya qurish uchun kamida 2 ta nuqta kerak!")

    def fit(self, degree=1):
        """
        2-QADAM: Eng kichik kvadratlar usuli (Normal tenglamalar) bilan modelni o'qitish.

        Parametrlar:
            degree: Polinom darajasi (1 = Chiziqli regressiya, 2 = Kvadratik, 3 = Kubik).
        Natija:
            Koeffitsiyentlar, matritsalar, bashorat chizig'i va metrikalar lug'ati.
        """
        n = len(self.x)
        if n < 2:
            raise ValueError("Ma'lumot yetarli emas!")

        # Darajani cheklash (ortiqcha o'rgatish / overfitting oldini olish)
        self.degree = max(1, min(int(degree), min(5, n - 1)))

        # A) Dizayn matritsasini (Vandermonde matritsasi) qurish:
        # X = [1, x, x^2, ..., x^degree]
        X = np.column_stack([self.x ** p for p in range(self.degree + 1)])
        y = self.y

        # B) Normal tenglama matritsalari:
        # XtX = X^T * X   va   Xty = X^T * y
        XtX = X.T @ X
        Xty = X.T @ y

        # C) (X^T * X) * beta = X^T * y tenglamasini yechish
        # Agar XtX deyarli singulyar bo'lsa, psevdoteskari (SVD/lstsq) ga o'tamiz
        det_val = float(np.linalg.det(XtX))
        if abs(det_val) > 1e-12:
            beta = np.linalg.solve(XtX, Xty)
            method_used = "Normal tenglamalar: beta = (X^T X)^(-1) X^T y"
        else:
            beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
            method_used = "Psevdoteskari matritsa (SVD / Moore-Penrose)"

        self.X_design = X
        self.XtX = XtX
        self.Xty = Xty
        self.beta = beta

        # D) Bashorat va qoldiqlar (residuals)
        y_pred = X @ beta
        residuals = y - y_pred

        # E) Sifat metrikalari
        ss_res = float(np.sum(residuals ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        mse = ss_res / n
        rmse = math.sqrt(mse)
        mae = float(np.mean(np.abs(residuals)))
        r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-15 else 1.0

        # Pearson korrelyatsiya koeffitsiyenti (faqat x va y o'rtasida)
        if np.std(self.x) > 1e-12 and np.std(y) > 1e-12:
            corr = float(np.corrcoef(self.x, y)[0, 1])
        else:
            corr = 0.0

        # Tenglama matn ko'rinishida
        eq_parts = [f"{beta[0]:.3f}"]
        for p in range(1, len(beta)):
            coef = beta[p]
            sign = " + " if coef >= 0 else " - "
            abs_c = abs(coef)
            if p == 1:
                eq_parts.append(f"{sign}{abs_c:.3f}·x")
            else:
                eq_parts.append(f"{sign}{abs_c:.3f}·x^{p}")
        equation_str = "y = " + "".join(eq_parts)

        # Sifat ta'rifi
        if r2 >= 0.90:
            quality = "A'lo (Juda kuchli bog'liqlik)"
        elif r2 >= 0.75:
            quality = "Yaxshi (Ishonchli trend)"
        elif r2 >= 0.50:
            quality = "O'rtacha (Sezilarli shovqin bor)"
        else:
            quality = "Kuchsiz (Chiziqli bog'liqlik past)"

        self.metrics = {
            'n': n,
            'degree': self.degree,
            'beta': [float(b) for b in beta],
            'equation': equation_str,
            'method': method_used,
            'det_XtX': det_val,
            'mse': mse,
            'rmse': rmse,
            'mae': mae,
            'r2': r2,
            'r2_percent': r2 * 100.0,
            'correlation': corr,
            'quality': quality,
            'y_pred': [float(v) for v in y_pred],
            'residuals': [float(v) for v in residuals]
        }
        return self.metrics

    def predict(self, x_new):
        """
        3-QADAM: O'qitilgan model yordamida yangi X qiymat uchun Y ni bashorat qilish.
        """
        if self.beta is None:
            raise ValueError("Avval modelni fit() orqali o'qiting!")

        x_val = float(x_new)
        features = np.array([x_val ** p for p in range(self.degree + 1)], dtype=np.float64)
        return float(features @ self.beta)

    def get_curve_points(self, num_points=120):
        """
        Grafikda silliq trend chizig'ini chizish uchun nuqtalar massivini qaytaradi.
        """
        if self.beta is None or len(self.x) == 0:
            return [], []

        x_min, x_max = float(np.min(self.x)), float(np.max(self.x))
        pad = (x_max - x_min) * 0.08 if x_max > x_min else 1.0
        xs = np.linspace(x_min - pad, x_max + pad, num_points)
        X_line = np.column_stack([xs ** p for p in range(self.degree + 1)])
        ys = X_line @ self.beta
        return [float(v) for v in xs], [float(v) for v in ys]

    def get_matrices_text(self):
        """
        Normal tenglamadagi X^T*X, X^T*y va beta matritsalarini matn shaklida chiqaradi.
        """
        if self.XtX is None:
            return {}
        return {
            'XtX': np.array2string(self.XtX, precision=3, suppress_small=True),
            'Xty': np.array2string(self.Xty, precision=3, suppress_small=True),
            'beta': np.array2string(self.beta, precision=5, suppress_small=True)
        }

    @staticmethod
    def get_preset_dataset(name="housing"):
        """
        Sinov va himoya namoyishi uchun 3 ta realistik ma'lumotlar bazasi (dataset).
        """
        if name == "housing":
            # Toshkent shahrida kvartira maydoni (m^2) va narxi (ming $)
            x = [32, 38, 42, 48, 52, 56, 60, 65, 70, 74, 80, 85, 92, 98, 108, 118, 125, 138]
            y = [41, 47, 53, 58, 66, 69, 75, 81, 88, 91, 101, 106, 118, 124, 136, 151, 159, 178]
            meta = {
                'title': "Toshkent ko'chmas mulk bozori (Maydon vs Narx)",
                'x_label': "Kvartira maydoni (m²)",
                'y_label': "Narxi (ming $)",
                'x_unit': "m²",
                'y_unit': "ming $"
            }
            return x, y, meta

        elif name == "study":
            # Talabaning haftalik mustaqil tayyorgarlik soati vs Imtihon bali (100 ballik)
            x = [1.5, 2.0, 2.5, 3.0, 3.8, 4.5, 5.0, 5.5, 6.2, 7.0, 7.5, 8.2, 9.0, 9.8, 10.5, 11.5]
            y = [42, 46, 51, 54, 59, 64, 68, 70, 75, 79, 83, 86, 90, 93, 95, 98]
            meta = {
                'title': "Talaba tayyorgarligi (Haftalik soat vs Imtihon bali)",
                'x_label': "Tayyorgarlik vaqti (soat/hafta)",
                'y_label': "Imtihon natijasi (ball)",
                'x_unit': "soat",
                'y_unit': "ball"
            }
            return x, y, meta

        elif name == "salary":
            # IT dasturchi tajribasi (yil) vs Oylik maoshi ($)
            x = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.8, 5.5, 6.2, 7.0, 8.0, 9.0, 10.0]
            y = [550, 720, 900, 1150, 1380, 1620, 1950, 2250, 2700, 3150, 3600, 4100, 4650, 5200, 5850]
            meta = {
                'title': "IT Dasturchilar maoshi (Tajriba yili vs Oylik maosh)",
                'x_label': "Ish tajribasi (yil)",
                'y_label': "Oylik maosh ($)",
                'x_unit': "yil",
                'y_unit': "$"
            }
            return x, y, meta

        else:
            # Polinomial (chiziqli bo'lmagan) misol: Tormozlanish masofasi vs Tezlik
            x = [20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
            y = [6, 12, 20, 31, 44, 59, 77, 96, 118, 143, 170]
            meta = {
                'title': "Avtomobil tezligi vs Tormozlanish masofasi (Kvadratik)",
                'x_label': "Tezlik (km/soat)",
                'y_label': "Tormoz masofasi (metr)",
                'x_unit': "km/soat",
                'y_unit': "m"
            }
            return x, y, meta
