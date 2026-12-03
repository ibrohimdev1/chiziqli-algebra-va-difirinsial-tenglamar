"""
gui_regression.py
=================
TIU PBL 3-Loyiha: Eng kichik kvadratlar usuli (Least Squares / Linear Regression)
Desktop GUI ilovasi (Tkinter + Matplotlib).
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

from regression_engine import LeastSquaresEngine


class LeastSquaresApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Least Squares ML Studio — TIU PBL 3-Loyiha (MATH201)")
        self.geometry("1120x700")
        self.minsize(950, 600)
        self.configure(bg="#090d16")

        self.engine = LeastSquaresEngine()
        self.degree = 1
        self.pred_point = None

        self._build_ui()
        self.load_dataset("housing")

    def _build_ui(self):
        toolbar = tk.Frame(self, bg="#121a2b", height=50, bd=1, relief="ridge")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            toolbar, text="📈 Least Squares ML Studio (Eng kichik kvadratlar usuli)",
            font=("Segoe UI", 11, "bold"), bg="#121a2b", fg="#ffffff", padx=14
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar, text="📐 Normal Tenglama Matritsalari", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="white", relief="flat", padx=12, pady=5, cursor="hand2",
            command=self.show_matrices
        ).pack(side=tk.RIGHT, padx=12, pady=8)

        main_frame = tk.Frame(self, bg="#090d16")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        left = tk.Frame(main_frame, bg="#090d16", width=380)
        left.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left.pack_propagate(False)

        self.right = tk.Frame(main_frame, bg="#121a2b", bd=1, relief="solid")
        self.right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 1-karta: Dataset
        c1 = tk.LabelFrame(left, text=" 🗂️ Dataset va Daraja ", font=("Segoe UI", 10, "bold"),
                           bg="#121a2b", fg="#60a5fa", padx=12, pady=10, bd=1, relief="groove")
        c1.pack(fill=tk.X, pady=(0, 8))

        tk.Label(c1, text="Ma'lumotlar bazasi:", bg="#121a2b", fg="#94a3b8", font=("Segoe UI", 9)).pack(anchor="w")
        self.ds_var = tk.StringVar(value="housing")
        cb = ttk.Combobox(c1, textvariable=self.ds_var, values=["housing", "study", "salary", "braking"], state="readonly")
        cb.pack(fill=tk.X, pady=(2, 8))
        cb.bind("<<ComboboxSelected>>", lambda e: self.load_dataset(self.ds_var.get()))

        tk.Label(c1, text="Polinom darajasi (1=Chiziqli, 2=Kvadrat, 3=Kubik):", bg="#121a2b", fg="#94a3b8", font=("Segoe UI", 9)).pack(anchor="w")
        self.deg_var = tk.IntVar(value=1)
        deg_frame = tk.Frame(c1, bg="#121a2b")
        deg_frame.pack(fill=tk.X, pady=4)
        for d, lbl in [(1, "1-daraja"), (2, "2-daraja"), (3, "3-daraja")]:
            tk.Radiobutton(
                deg_frame, text=lbl, variable=self.deg_var, value=d,
                bg="#121a2b", fg="#ffffff", selectcolor="#2563eb",
                command=self.refit_and_draw
            ).pack(side=tk.LEFT, expand=True)

        # 2-karta: Bashorat
        c2 = tk.LabelFrame(left, text=" 🔮 Bashorat (Prediction) ", font=("Segoe UI", 10, "bold"),
                           bg="#121a2b", fg="#34d399", padx=12, pady=10, bd=1, relief="groove")
        c2.pack(fill=tk.X, pady=(0, 8))

        self.lbl_x_prompt = tk.Label(c2, text="Yangi X qiymatini kiriting:", bg="#121a2b", fg="#94a3b8", font=("Segoe UI", 9))
        self.lbl_x_prompt.pack(anchor="w")

        pred_row = tk.Frame(c2, bg="#121a2b")
        pred_row.pack(fill=tk.X, pady=4)
        self.ent_x = tk.Entry(pred_row, bg="#090d16", fg="#ffffff", insertbackground="white", font=("Consolas", 10))
        self.ent_x.insert(0, "75")
        self.ent_x.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        tk.Button(
            pred_row, text="Bashorat", bg="#10b981", fg="white", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, command=self.run_predict
        ).pack(side=tk.RIGHT)

        self.lbl_pred = tk.Label(c2, text="Natija: —", bg="#090d16", fg="#fbbf24", font=("Consolas", 11, "bold"), pady=6)
        self.lbl_pred.pack(fill=tk.X, pady=(4, 0))

        # 3-karta: Metrikalar
        c3 = tk.LabelFrame(left, text=" 📊 Model Metrikalari ", font=("Segoe UI", 10, "bold"),
                           bg="#121a2b", fg="#60a5fa", padx=12, pady=10, bd=1, relief="groove")
        c3.pack(fill=tk.BOTH, expand=True)

        self.lbl_stats = tk.Label(
            c3, text="Yuklanmoqda...", bg="#090d16", fg="#e2e8f0",
            font=("Consolas", 9), justify=tk.LEFT, anchor="nw", padx=10, pady=10
        )
        self.lbl_stats.pack(fill=tk.BOTH, expand=True)

    def load_dataset(self, name):
        x, y, meta = LeastSquaresEngine.get_preset_dataset(name)
        self.engine.set_data(x, y, meta)
        self.lbl_x_prompt.config(text=f"Yangi {meta['x_label']}:")
        mid_x = round((min(x) + max(x)) / 2, 1)
        self.ent_x.delete(0, tk.END)
        self.ent_x.insert(0, str(mid_x))
        self.pred_point = None
        self.refit_and_draw()

    def refit_and_draw(self):
        self.degree = self.deg_var.get()
        m = self.engine.fit(degree=self.degree)
        txt = (
            f"Tenglama:\n  {m['equation']}\n\n"
            f"R² aniqlik  : {m['r2']:.4f} ({m['r2_percent']:.1f}%)\n"
            f"RMSE        : {m['rmse']:.3f}\n"
            f"MSE         : {m['mse']:.3f}\n"
            f"MAE         : {m['mae']:.3f}\n"
            f"Korrelyatsiya: {m['correlation']:.4f}\n"
            f"Nuqtalar (n): {m['n']}\n\n"
            f"Holat: {m['quality']}"
        )
        self.lbl_stats.config(text=txt)
        self.run_predict()

    def run_predict(self):
        try:
            xv = float(self.ent_x.get())
            yv = self.engine.predict(xv)
            unit = self.engine.meta.get('y_unit', '')
            self.lbl_pred.config(text=f"Bashorat: {yv:.2f} {unit}")
            self.pred_point = (xv, yv)
            self._render_plot()
        except ValueError:
            messagebox.showwarning("Xatolik", "Iltimos, to'g'ri raqam kiriting!")

    def _render_plot(self):
        for w in self.right.winfo_children():
            w.destroy()

        fig, ax = plt.subplots(figsize=(6.8, 5.8))
        fig.patch.set_facecolor('#121a2b')
        ax.set_facecolor('#090d16')

        cx, cy = self.engine.get_curve_points()
        ax.scatter(self.engine.x, self.engine.y, color='#3b82f6', edgecolors='white', s=60, zorder=4, label="Haqiqiy ma'lumotlar")
        ax.plot(cx, cy, color='#10b981', lw=2.5, zorder=3, label=f"Trend (daraja={self.degree})")

        # Qoldiqlar
        y_pred = self.engine.metrics['y_pred']
        for xi, yi, ypi in zip(self.engine.x, self.engine.y, y_pred):
            ax.plot([xi, xi], [yi, ypi], color='#f43f5e', linestyle='--', lw=1, alpha=0.6)

        if self.pred_point:
            ax.scatter([self.pred_point[0]], [self.pred_point[1]], color='#f59e0b', edgecolors='white', s=110, zorder=5, label="Yangi bashorat")

        ax.set_title(self.engine.meta['title'], color='#ffffff', fontsize=11, fontweight='bold')
        ax.set_xlabel(self.engine.meta['x_label'], color='#94a3b8')
        ax.set_ylabel(self.engine.meta['y_label'], color='#94a3b8')
        ax.tick_params(colors='#94a3b8')
        for s in ax.spines.values():
            s.set_color('#22304d')
        ax.grid(True, linestyle='--', alpha=0.25, color='#475569')
        ax.legend(facecolor='#121a2b', edgecolor='#22304d', labelcolor='#f8fafc')

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.right)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def show_matrices(self):
        mats = self.engine.get_matrices_text()
        win = tk.Toplevel(self)
        win.title("Normal Tenglama Matritsalari: (X^T X) beta = X^T y")
        win.geometry("600x460")
        win.configure(bg="#121a2b")
        txt = tk.Text(win, bg="#090d16", fg="#93c5fd", font=("Consolas", 10), padx=12, pady=12)
        txt.pack(fill=tk.BOTH, expand=True)
        txt.insert(tk.END, "=== 1. GRAM MATRITSASI (X^T * X) ===\n" + mats['XtX'] + "\n\n")
        txt.insert(tk.END, "=== 2. O'NG TOMON VEKTORI (X^T * y) ===\n" + mats['Xty'] + "\n\n")
        txt.insert(tk.END, "=== 3. YECHIM VEKTORI beta = (X^T X)^(-1) X^T y ===\n" + mats['beta'] + "\n")
        txt.config(state=tk.DISABLED)


if __name__ == "__main__":
    app = LeastSquaresApp()
    app.mainloop()
