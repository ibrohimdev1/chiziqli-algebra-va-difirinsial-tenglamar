"""
gui_simulation.py
=================
TIU PBL 4-Loyiha: SIR Epidemiya va Logistik Populyatsiya Kompyuter Simulyatsiyasi
Desktop GUI (Tkinter + Matplotlib). Eyler vs 4-tartibli Runge-Kutta (RK4).
"""

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ode_engine import ODESimulationEngine


class SimulationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ODE Simulyatsiya Lab (SIR & Populyatsiya) — TIU PBL 4-Loyiha")
        self.geometry("1120x700")
        self.minsize(960, 620)
        self.configure(bg="#090d16")

        self.engine = ODESimulationEngine()
        self.mode = tk.StringVar(value="sir")

        self._build_ui()
        self.run_simulation()

    def _build_ui(self):
        toolbar = tk.Frame(self, bg="#121a2b", height=50, bd=1, relief="ridge")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            toolbar, text="🦠 ODE Simulyatsiya Lab — Eyler va Runge-Kutta (RK4)",
            font=("Segoe UI", 11, "bold"), bg="#121a2b", fg="#ffffff", padx=14
        ).pack(side=tk.LEFT)

        tk.Radiobutton(
            toolbar, text="🦠 SIR Epidemiya", variable=self.mode, value="sir",
            bg="#121a2b", fg="#ffffff", selectcolor="#2563eb", font=("Segoe UI", 9, "bold"),
            command=self.run_simulation
        ).pack(side=tk.RIGHT, padx=10)

        tk.Radiobutton(
            toolbar, text="🌱 Logistik Populyatsiya", variable=self.mode, value="logistic",
            bg="#121a2b", fg="#ffffff", selectcolor="#10b981", font=("Segoe UI", 9, "bold"),
            command=self.run_simulation
        ).pack(side=tk.RIGHT, padx=10)

        main = tk.Frame(self, bg="#090d16")
        main.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        left = tk.Frame(main, bg="#090d16", width=370)
        left.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left.pack_propagate(False)

        self.right = tk.Frame(main, bg="#121a2b", bd=1, relief="solid")
        self.right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Parametrlar kartasi
        c1 = tk.LabelFrame(left, text=" 🎛️ Parametrlar ", font=("Segoe UI", 10, "bold"),
                           bg="#121a2b", fg="#60a5fa", padx=12, pady=10, bd=1, relief="groove")
        c1.pack(fill=tk.X, pady=(0, 8))

        self.beta_var = tk.DoubleVar(value=0.35)
        self.gamma_var = tk.DoubleVar(value=0.10)
        self.r_var = tk.DoubleVar(value=0.25)
        self.h_var = tk.DoubleVar(value=2.0)

        self._add_slider(c1, "SIR Yuqtirish (β):", self.beta_var, 0.05, 0.90)
        self._add_slider(c1, "SIR Tuzalish (γ):", self.gamma_var, 0.02, 0.50)
        self._add_slider(c1, "Logistik o'sish (r):", self.r_var, 0.05, 0.70)
        self._add_slider(c1, "Vaqt qadami (h):", self.h_var, 0.2, 5.0)

        tk.Button(
            c1, text="⚡ Simulyatsiyani Yangilash", bg="#2563eb", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=6, cursor="hand2",
            command=self.run_simulation
        ).pack(fill=tk.X, pady=(6, 0))

        # Natijalar kartasi
        c2 = tk.LabelFrame(left, text=" 📊 Matematik Natijalar ", font=("Segoe UI", 10, "bold"),
                           bg="#121a2b", fg="#34d399", padx=12, pady=10, bd=1, relief="groove")
        c2.pack(fill=tk.BOTH, expand=True)

        self.lbl_info = tk.Label(
            c2, text="", bg="#090d16", fg="#e2e8f0",
            font=("Consolas", 9), justify=tk.LEFT, anchor="nw", padx=10, pady=10
        )
        self.lbl_info.pack(fill=tk.BOTH, expand=True)

    def _add_slider(self, parent, label_text, var, from_, to_):
        row = tk.Frame(parent, bg="#121a2b")
        row.pack(fill=tk.X, pady=3)
        lbl = tk.Label(row, text=f"{label_text} {var.get():.2f}", bg="#121a2b", fg="#cbd5e1", font=("Segoe UI", 9))
        lbl.pack(anchor="w")

        def on_chg(v):
            lbl.config(text=f"{label_text} {float(v):.2f}")

        sc = ttk.Scale(row, from_=from_, to=to_, variable=var, orient=tk.HORIZONTAL, command=on_chg)
        sc.pack(fill=tk.X)

    def run_simulation(self):
        for w in self.right.winfo_children():
            w.destroy()

        fig, ax = plt.subplots(figsize=(6.8, 5.8))
        fig.patch.set_facecolor('#121a2b')
        ax.set_facecolor('#090d16')

        h = self.h_var.get()

        if self.mode.get() == "sir":
            res = self.engine.simulate_sir(N=10000, I0=50, beta=self.beta_var.get(), gamma=self.gamma_var.get(), days=120, h=h)
            t = res['t']
            ax.plot(t, res['rk4']['S'], color='#3b82f6', lw=2.5, label="S(t) Sog'lom (RK4)")
            ax.plot(t, res['rk4']['I'], color='#ef4444', lw=2.8, label="I(t) Kasal (RK4)")
            ax.plot(t, res['rk4']['R'], color='#10b981', lw=2.5, label="R(t) Tuzalgan (RK4)")
            ax.plot(t, res['euler']['I'], color='#f59e0b', lw=2.0, linestyle='--', label="I(t) Eyler usuli")
            ax.set_title(f"SIR Epidemiya Modeli (N=10,000, h={h:.1f} kun)", color='#ffffff', fontweight='bold')
            ax.set_xlabel("Vaqt (kunlar)", color='#94a3b8')
            ax.set_ylabel("Aholi soni", color='#94a3b8')

            s = res['summary']
            self.lbl_info.config(text=(
                f"Model: SIR Epidemiya\n"
                f"R0 = beta / gamma = {s['R0']:.2f}\n"
                f"Holat: {s['status']}\n\n"
                f"Pik kuni       : {s['peak_day']:.1f}-kun\n"
                f"Pik kasallar   : {s['peak_infected']:.0f} ({s['peak_infected_pct']:.1f}%)\n"
                f"Tuzalganlar    : {s['final_recovered']:.0f} ({s['final_recovered_pct']:.1f}%)\n"
                f"Sog'lom qolgan : {s['final_susceptible']:.0f}\n\n"
                f"Eyler vs RK4 max farq:\n  {s['max_euler_rk4_diff']:.2f} kishi"
            ))
        else:
            res = self.engine.simulate_logistic(P0=50, r=self.r_var.get(), K=1000, t_end=40, h=h)
            t = res['t']
            ax.plot(t, res['exact'], color='#ffffff', lw=3.5, label="Aniq Analitik Yechim")
            ax.plot(t, res['rk4'], color='#10b981', lw=2.2, label="Runge-Kutta (RK4)")
            ax.plot(t, res['euler'], color='#f59e0b', lw=2.2, linestyle='--', label="Eyler usuli")
            ax.axhline(1000, color='#94a3b8', linestyle=':', alpha=0.6, label="Sig'im K=1000")
            ax.set_title(f"Logistik Populyatsiya: Eyler vs RK4 (h={h:.1f})", color='#ffffff', fontweight='bold')
            ax.set_xlabel("Vaqt (t)", color='#94a3b8')
            ax.set_ylabel("Populyatsiya P(t)", color='#94a3b8')

            s = res['summary']
            self.lbl_info.config(text=(
                f"Model: Logistik Populyatsiya\n"
                f"dP/dt = r*P*(1 - P/K)\n\n"
                f"Sig'im (K)     : {s['K']:.0f}\n"
                f"Yakuniy P(t)   : {s['final_P']:.2f}\n"
                f"Burilish (K/2) : t = {s['t_half']:.2f}\n\n"
                f"Eyler max xato : {s['euler_max_err']:.4f}\n"
                f"RK4 max xato   : {s['rk4_max_err']:.6f}\n"
                f"RK4 ustunligi  : {s['accuracy_gain']:.0f}x aniqroq!"
            ))

        ax.tick_params(colors='#94a3b8')
        for sp in ax.spines.values():
            sp.set_color('#22304d')
        ax.grid(True, linestyle='--', alpha=0.25, color='#475569')
        ax.legend(facecolor='#121a2b', edgecolor='#22304d', labelcolor='#f8fafc')

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.right)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


if __name__ == "__main__":
    app = SimulationApp()
    app.mainloop()
