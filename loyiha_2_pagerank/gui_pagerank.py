"""
gui_pagerank.py
===============
TIU PBL 2-Loyiha: Google PageRank Algoritmi Desktop GUI (Tkinter + Matplotlib).
Xos sonlar va xos vektorlar asosida veb-saytlar reytingini hisoblash.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

from pagerank_engine import PageRankEngine

class PageRankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Google PageRank Simulyatori — TIU PBL 2-Loyiha (MATH201)")
        self.geometry("1100x700")
        self.minsize(950, 600)
        self.configure(bg="#0a0e17")

        self.engine = PageRankEngine(damping_factor=0.85)
        self.nodes, self.links = PageRankEngine.get_preset_network("google_mini")
        self.engine.set_network(self.nodes, self.links)

        self._build_ui()
        self.calculate_and_render()

    def _build_ui(self):
        # 1. Toolbar
        toolbar = tk.Frame(self, bg="#121826", height=50, bd=1, relief="ridge")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(
            toolbar, text="🔍 Google PageRank Simulyatori (Xos sonlar va Xos vektorlar)",
            font=("Segoe UI", 11, "bold"), bg="#121826", fg="#ffffff", padx=14
        ).pack(side=tk.LEFT)

        btn_calc = tk.Button(
            toolbar, text="⚡ Qayta Hisoblash", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8",
            relief="flat", padx=12, pady=5, cursor="hand2", command=self.calculate_and_render
        )
        btn_calc.pack(side=tk.RIGHT, padx=12, pady=8)

        btn_matrix = tk.Button(
            toolbar, text="📐 Matritsalarni ko'rish", font=("Segoe UI", 9),
            bg="#1e293b", fg="#e2e8f0", relief="groove", bd=1,
            padx=10, pady=5, cursor="hand2", command=self.show_matrices
        )
        btn_matrix.pack(side=tk.RIGHT, padx=6, pady=8)

        # 2. Asosiy bo'linma
        main_frame = tk.Frame(self, bg="#0a0e17")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Chap panel (Boshqaruv va Reyting jadvali)
        left_panel = tk.Frame(main_frame, bg="#0a0e17", width=420)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)

        # O'ng panel (Matplotlib grafik)
        self.right_panel = tk.Frame(main_frame, bg="#121826", bd=1, relief="solid")
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._build_left_controls(left_panel)

    def _build_left_controls(self, parent):
        # Parametrlar kartasi
        card_ctrl = tk.LabelFrame(parent, text=" ⚙️ Sozlamalar ", font=("Segoe UI", 10, "bold"),
                                  bg="#121826", fg="#60a5fa", padx=12, pady=10, bd=1, relief="groove")
        card_ctrl.pack(fill=tk.X, pady=(0, 8))

        tk.Label(card_ctrl, text="Tayyor tarmoq modeli:", font=("Segoe UI", 9), bg="#121826", fg="#94a3b8").pack(anchor="w")
        self.preset_var = tk.StringVar(value="google_mini")
        combo = ttk.Combobox(card_ctrl, textvariable=self.preset_var, values=["google_mini", "spider_trap", "simple"], state="readonly")
        combo.pack(fill=tk.X, pady=(2, 8))
        combo.bind("<<ComboboxSelected>>", self._on_preset_change)

        # Damping slider
        self.lbl_damping = tk.Label(card_ctrl, text="Damping Factor (d): 0.85", font=("Segoe UI", 9, "bold"), bg="#121826", fg="#38bdf8")
        self.lbl_damping.pack(anchor="w")
        self.damping_slider = ttk.Scale(card_ctrl, from_=0.50, to=0.99, orient=tk.HORIZONTAL, command=self._on_damping_change)
        self.damping_slider.set(0.85)
        self.damping_slider.pack(fill=tk.X, pady=(2, 6))

        # Matematik xulosa qutisi
        self.lbl_eigen = tk.Label(
            card_ctrl, text="Dominant xos son: λ = 1.000000\nIteratsiyalar: 17 ta qadam",
            font=("Consolas", 8, "bold"), bg="#0a0e17", fg="#93c5fd", relief="ridge", bd=1, padx=8, pady=6, justify=tk.LEFT
        )
        self.lbl_eigen.pack(fill=tk.X, pady=4)

        # Reyting jadvali kartasi
        card_table = tk.LabelFrame(parent, text=" 🏆 PageRank Reyting Jadvali ", font=("Segoe UI", 10, "bold"),
                                   bg="#121826", fg="#60a5fa", padx=8, pady=8, bd=1, relief="groove")
        card_table.pack(fill=tk.BOTH, expand=True)

        columns = ("rank", "name", "score", "percent")
        self.tree = ttk.Treeview(card_table, columns=columns, show="headings", height=12)
        self.tree.heading("rank", text="#")
        self.tree.heading("name", text="Sayt")
        self.tree.heading("score", text="Ball")
        self.tree.heading("percent", text="Ulush (%)")

        self.tree.column("rank", width=35, anchor="center")
        self.tree.column("name", width=160, anchor="w")
        self.tree.column("score", width=70, anchor="center")
        self.tree.column("percent", width=70, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True)

    def _on_preset_change(self, event=None):
        name = self.preset_var.get()
        self.nodes, self.links = PageRankEngine.get_preset_network(name)
        self.engine.set_network(self.nodes, self.links)
        self.calculate_and_render()

    def _on_damping_change(self, val):
        d = float(val)
        self.lbl_damping.config(text=f"Damping Factor (d): {d:.2f}")
        self.engine.damping_factor = d

    def calculate_and_render(self):
        scores, history = self.engine.compute_pagerank_power_iteration()
        self.engine.compute_pagerank_eigenvectors()

        self.lbl_eigen.config(
            text=f"Dominant xos son: λ = {self.engine.eigenvalue:.6f}\nIteratsiyalar: {len(history)} ta qadam\nSaytlar: {len(self.nodes)} ta"
        )

        # Jadvalni yangilash
        for item in self.tree.get_children():
            self.tree.delete(item)

        sorted_sites = sorted(scores.values(), key=lambda x: x['score'], reverse=True)
        for idx, s in enumerate(sorted_sites, 1):
            self.tree.insert("", tk.END, values=(idx, s['name'], f"{s['score']:.4f}", f"{s['percent']:.1f}%"))

        # Matplotlib grafik chizish
        self._render_plot(sorted_sites)

    def _render_plot(self, sorted_sites):
        for widget in self.right_panel.winfo_children():
            widget.destroy()

        names = [s['name'] for s in sorted_sites]
        scores = [s['percent'] for s in sorted_sites]

        fig, ax = plt.subplots(figsize=(6.5, 6))
        fig.patch.set_facecolor('#121826')
        ax.set_facecolor('#0a0e17')

        y_pos = np.arange(len(names))
        colors = plt.cm.viridis(np.linspace(0.8, 0.2, len(names)))

        bars = ax.barh(y_pos, scores, color=colors, edgecolor='#3b82f6', height=0.6)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(names, color='#f8fafc', fontsize=9, fontweight='bold')
        ax.invert_yaxis()
        ax.set_xlabel("PageRank Ulushi (%)", color='#94a3b8', fontsize=10, fontweight='bold')
        ax.set_title("Veb-saytlar PageRank Salmog'i Taqsimoti", color='#ffffff', fontsize=12, fontweight='bold', pad=12)

        for spine in ax.spines.values():
            spine.set_color('#1e293b')
        ax.tick_params(colors='#94a3b8')
        ax.grid(axis='x', linestyle='--', alpha=0.3, color='#475569')

        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f"{width:.1f}%",
                    va='center', ha='left', color='#38bdf8', fontsize=9, fontweight='bold')

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.right_panel)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def show_matrices(self):
        A, M, G = self.engine.build_matrices()
        win = tk.Toplevel(self)
        win.title("Chiziqli Algebra Matritsalari (A, M, G)")
        win.geometry("620x520")
        win.configure(bg="#121826")

        txt = tk.Text(win, bg="#0a0e17", fg="#93c5fd", font=("Consolas", 9), padx=10, pady=10)
        txt.pack(fill=tk.BOTH, expand=True)

        txt.insert(tk.END, "=== 1. STOXASTIK O'TISH MATRITSASI M (Ustun yig'indisi = 1) ===\n")
        txt.insert(tk.END, np.array2string(M, precision=3, suppress_small=True) + "\n\n")

        txt.insert(tk.END, "=== 2. GOOGLE MATRITSASI G = d*M + ((1-d)/N)*E ===\n")
        txt.insert(tk.END, np.array2string(G, precision=3, suppress_small=True) + "\n\n")

        txt.insert(tk.END, f"=== 3. DOMINANT XOS QIYMAT VA XOS VEKTOR ===\n")
        txt.insert(tk.END, f"Dominant xos son lambda: {self.engine.eigenvalue:.6f}\n")
        txt.config(state=tk.DISABLED)

if __name__ == "__main__":
    app = PageRankApp()
    app.mainloop()
