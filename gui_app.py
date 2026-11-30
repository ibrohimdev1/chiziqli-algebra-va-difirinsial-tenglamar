"""
gui_app.py
==========
ImageBrake - Chiziqli algebra asosidagi tasvirlarni siqish dasturi (SVD).
HandBrake uslubidagi qulay grafik interfeys (Tkinter + ttk).
TIU talabalari uchun 1-loyiha: SVD Image Compression.
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from svd_engine import SVDEngine

class ImageBrakeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("ImageBrake — SVD Image Compressor (Chiziqli algebra loyihasi)")
        self.geometry("1180x760")
        self.minsize(980, 640)
        
        # SVD Dvigateli
        self.engine = SVDEngine()
        self.current_file_path = None
        self.original_preview_img = None
        self.compressed_preview_img = None
        self.full_compressed_img = None
        self.current_stats = None
        
        # Ranglar palitrasi (zamonaviy quyuq / toza mavzu)
        self.colors = {
            'bg': "#f4f6f9",
            'card_bg': "#ffffff",
            'primary': "#1f6feb",
            'primary_dark': "#1158c7",
            'accent': "#2ea043",
            'text_dark': "#1a1f2c",
            'text_muted': "#586069",
            'border': "#d0d7de"
        }
        
        self.configure(bg=self.colors['bg'])
        self._init_styles()
        self._build_ui()
        
        # Boshlang'ich namuna rasmni avtomatik yuklash
        self.after(200, self.load_sample_image)

    def _init_styles(self):
        self.style = ttk.Style(self)
        self.style.theme_use('clam')
        
        self.style.configure(".", background=self.colors['bg'], foreground=self.colors['text_dark'])
        self.style.configure("Card.TFrame", background=self.colors['card_bg'], relief="solid", borderwidth=1)
        self.style.configure("Header.TLabel", font=("Bahnschrift", 12, "bold"), background=self.colors['card_bg'], foreground=self.colors['primary_dark'])
        self.style.configure("Sub.TLabel", font=("Bahnschrift", 9), background=self.colors['card_bg'], foreground=self.colors['text_muted'])
        self.style.configure("Value.TLabel", font=("Bahnschrift", 10, "bold"), background=self.colors['card_bg'], foreground=self.colors['text_dark'])
        
        self.style.configure("Primary.TButton", font=("Bahnschrift", 10, "bold"), background=self.colors['primary'], foreground="#ffffff")
        self.style.map("Primary.TButton", background=[("active", self.colors['primary_dark'])])
        
        self.style.configure("Accent.TButton", font=("Bahnschrift", 10, "bold"), background=self.colors['accent'], foreground="#ffffff")

    def _build_ui(self):
        # 1. Yuqori uskunalar paneli (Toolbar - HandBrake style)
        toolbar = tk.Frame(self, bg="#ffffff", height=54, bd=1, relief="ridge")
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        btn_open = tk.Button(
            toolbar, text="📂 Rasm ochish", font=("Bahnschrift", 10, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8", activeforeground="white",
            relief="flat", padx=14, pady=6, cursor="hand2", command=self.open_image_dialog
        )
        btn_open.pack(side=tk.LEFT, padx=(12, 6), pady=8)
        
        btn_sample = tk.Button(
            toolbar, text="🎨 Namuna rasm", font=("Bahnschrift", 9),
            bg="#f1f5f9", fg="#1e293b", activebackground="#e2e8f0",
            relief="flat", padx=10, pady=6, cursor="hand2", command=self.load_sample_image
        )
        btn_sample.pack(side=tk.LEFT, padx=6, pady=8)

        btn_export = tk.Button(
            toolbar, text="💾 Siqilgan rasmni saqlash", font=("Bahnschrift", 10, "bold"),
            bg="#16a34a", fg="white", activebackground="#15803d", activeforeground="white",
            relief="flat", padx=12, pady=6, cursor="hand2", command=self.export_image
        )
        btn_export.pack(side=tk.LEFT, padx=6, pady=8)

        btn_raw_archive = tk.Button(
            toolbar, text="📦 Sof SVD arxivlash (.svdzip)", font=("Bahnschrift", 9),
            bg="#0284c7", fg="white", activebackground="#0369a1", activeforeground="white",
            relief="flat", padx=10, pady=6, cursor="hand2", command=self.export_raw_svd
        )
        btn_raw_archive.pack(side=tk.LEFT, padx=6, pady=8)

        btn_plot = tk.Button(
            toolbar, text="📈 Singulyar spektr grafigi", font=("Bahnschrift", 9),
            bg="#f8fafc", fg="#334155", activebackground="#e2e8f0",
            relief="solid", bd=1, padx=10, pady=5, cursor="hand2", command=self.show_spectrum_plot
        )
        btn_plot.pack(side=tk.LEFT, padx=6, pady=8)

        # Title Label in toolbar (Right side)
        lbl_app_info = tk.Label(
            toolbar, text="TIU PBL 1: SVD Image Compression", 
            font=("Bahnschrift", 9, "italic"), bg="#ffffff", fg="#64748b"
        )
        lbl_app_info.pack(side=tk.RIGHT, padx=16)

        # 2. Asosiy bo'linma (Chap: Sozlamalar & Metrikalar, O'ng: Taqqoslash oynasi)
        main_container = tk.Frame(self, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Chap panel (Boshqaruv va Metrikalar)
        left_panel = tk.Frame(main_container, bg=self.colors['bg'], width=360)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)

        # O'ng panel (Ikki tomonlama vizual preview)
        right_panel = tk.Frame(main_container, bg="#ffffff", bd=1, relief="solid")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._build_left_controls(left_panel)
        self._build_right_preview(right_panel)

        # 3. Pastki holat paneli (Statusbar)
        self.statusbar = tk.Label(
            self, text="Dastur tayyor. Rasm yuklang yoki slayd orqali k qiymatini o'zgartiring.",
            bd=1, relief=tk.SUNKEN, anchor=tk.W, font=("Bahnschrift", 9),
            bg="#e2e8f0", fg="#334155", padx=8, pady=4
        )
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)

    def _build_left_controls(self, parent):
        # 1-karta: Rasm ma'lumotlari
        card_info = tk.LabelFrame(parent, text=" ℹ️ Rasm parametrlari ", font=("Bahnschrift", 10, "bold"),
                                  bg="#ffffff", fg="#1e293b", padx=12, pady=8, bd=1, relief="groove")
        card_info.pack(fill=tk.X, pady=(0, 8))

        self.lbl_file_name = tk.Label(card_info, text="Fayl: Namuna tasvir", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_file_name.pack(fill=tk.X, pady=1)

        self.lbl_resolution = tk.Label(card_info, text="O'lchami: -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_resolution.pack(fill=tk.X, pady=1)

        self.lbl_max_rank = tk.Label(card_info, text="Maksimal SVD rank (min(m, n)): -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_max_rank.pack(fill=tk.X, pady=1)

        # 2-karta: HandBrake uslubidagi siqish sozlamalari (Compression Slider & Presets)
        card_ctrl = tk.LabelFrame(parent, text=" 🎛️ Siqish darajasi (SVD Rank k) ", font=("Bahnschrift", 10, "bold"),
                                  bg="#ffffff", fg="#1e293b", padx=12, pady=10, bd=1, relief="groove")
        card_ctrl.pack(fill=tk.X, pady=(0, 8))

        # Slider va qiymat
        slider_frame = tk.Frame(card_ctrl, bg="#ffffff")
        slider_frame.pack(fill=tk.X, pady=(0, 6))

        self.lbl_k_value = tk.Label(slider_frame, text="Rank k = 30 (10.0%)", font=("Bahnschrift", 11, "bold"), bg="#ffffff", fg="#2563eb")
        self.lbl_k_value.pack(side=tk.LEFT)

        self.k_slider = ttk.Scale(card_ctrl, from_=1, to=100, orient=tk.HORIZONTAL, command=self._on_slider_moved)
        self.k_slider.set(30)
        self.k_slider.pack(fill=tk.X, pady=(0, 10))

        # Tezkor tayyor andozalar (Presets)
        tk.Label(card_ctrl, text="Tezkor andozalar (Presets):", font=("Bahnschrift", 9, "bold"), bg="#ffffff", fg="#475569").pack(anchor="w", pady=(2, 4))
        
        presets_frame = tk.Frame(card_ctrl, bg="#ffffff")
        presets_frame.pack(fill=tk.X)

        presets = [
            ("3%", 0.03),
            ("10%", 0.10),
            ("25%", 0.25),
            ("50%", 0.50),
            ("80%", 0.80)
        ]
        for name, frac in presets:
            btn = tk.Button(
                presets_frame, text=name, font=("Bahnschrift", 8),
                bg="#f1f5f9", activebackground="#cbd5e1", relief="groove", bd=1,
                padx=5, pady=2, cursor="hand2",
                command=lambda f=frac: self._apply_preset_frac(f)
            )
            btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)

        # 3-karta: Matematik va Sifat Metriklari
        card_stats = tk.LabelFrame(parent, text=" 📊 Metrikalar va Tejamkorlik ", font=("Bahnschrift", 10, "bold"),
                                   bg="#ffffff", fg="#1e293b", padx=12, pady=10, bd=1, relief="groove")
        card_stats.pack(fill=tk.BOTH, expand=True)

        self.lbl_ratio = tk.Label(card_stats, text="Xotira tejamkorligi: -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_ratio.pack(fill=tk.X, pady=2)

        self.lbl_elements = tk.Label(card_stats, text="Saqlangan sonlar nisbati: -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_elements.pack(fill=tk.X, pady=2)

        self.lbl_energy = tk.Label(card_stats, text="Saqlangan energiya: -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_energy.pack(fill=tk.X, pady=2)

        self.lbl_psnr = tk.Label(card_stats, text="PSNR (Sifat indeksi): -", font=("Bahnschrift", 10, "bold"), bg="#ffffff", fg="#16a34a", anchor="w")
        self.lbl_psnr.pack(fill=tk.X, pady=2)

        self.lbl_mse = tk.Label(card_stats, text="MSE (Xatolik): -", font=("Bahnschrift", 9), bg="#ffffff", anchor="w")
        self.lbl_mse.pack(fill=tk.X, pady=2)

        self.lbl_quality = tk.Label(card_stats, text="Holati: -", font=("Bahnschrift", 9, "italic"), bg="#ffffff", fg="#64748b", anchor="w")
        self.lbl_quality.pack(fill=tk.X, pady=(4, 2))

        # Nazariy tushuntirish eslatmasi
        theory_box = tk.Label(
            card_stats, 
            text="Matematik formula:\nAsl = m × n\nSVD = k × (m + n + 1)\nEckart-Young-Mirsky teoremasi",
            font=("Consolas", 8), bg="#f8fafc", fg="#475569", relief="ridge", bd=1, padx=6, pady=6, justify=tk.LEFT
        )
        theory_box.pack(fill=tk.X, side=tk.BOTTOM, pady=4)

    def _build_right_preview(self, parent):
        # Sarlavhalar paneli
        headers = tk.Frame(parent, bg="#f8fafc", height=36, bd=1, relief="groove")
        headers.pack(side=tk.TOP, fill=tk.X)

        tk.Label(headers, text="Asl tasvir (Original)", font=("Bahnschrift", 10, "bold"), bg="#f8fafc", fg="#334155").pack(side=tk.LEFT, expand=True)
        tk.Label(headers, text="Siqilgan tasvir (SVD Rank-k)", font=("Bahnschrift", 10, "bold"), bg="#f8fafc", fg="#2563eb").pack(side=tk.RIGHT, expand=True)

        # Rasmlar joyi (Side-by-side)
        preview_body = tk.Frame(parent, bg="#e2e8f0")
        preview_body.pack(fill=tk.BOTH, expand=True)

        self.canvas_left = tk.Label(preview_body, bg="#0f172a", text="Asl rasm kutilmoqda...", fg="#94a3b8")
        self.canvas_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 1))

        self.canvas_right = tk.Label(preview_body, bg="#0f172a", text="Siqilgan rasm kutilmoqda...", fg="#94a3b8")
        self.canvas_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(1, 0))

        # Oyna hajmi o'zgarganda rasmlarni moslashtirish
        self.canvas_left.bind("<Configure>", self._on_canvas_resize)

    def _on_canvas_resize(self, event=None):
        if self.engine.original_image is not None and self.full_compressed_img is not None:
            self._update_preview_displays()

    def open_image_dialog(self):
        file_path = filedialog.askopenfilename(
            title="Tasvirni tanlang",
            filetypes=[("Tasvirlar", "*.png *.jpg *.jpeg *.bmp *.webp *.tiff"), ("Barcha fayllar", "*.*")]
        )
        if file_path:
            self.load_image_file(file_path)

    def load_image_file(self, file_path):
        try:
            self.statusbar.config(text="Tasvir yuklanmoqda va SVD matritsasi hisoblanmoqda...")
            self.update_idletasks()
            
            shape = self.engine.load_image(file_path)
            self.current_file_path = file_path
            
            file_name = os.path.basename(file_path)
            self.lbl_file_name.config(text=f"Fayl: {file_name}")
            self.lbl_resolution.config(text=f"O'lchami: {shape[1]} × {shape[0]} px ({'RGB' if self.engine.is_rgb else 'Grayscale'})")
            self.lbl_max_rank.config(text=f"Maksimal rank: {self.engine.max_k}")
            
            # Slayder parametrlarini yangilash
            self.k_slider.config(from_=1, to=self.engine.max_k)
            default_k = max(1, int(self.engine.max_k * 0.15)) # 15% rank boshlang'ich
            self.k_slider.set(default_k)
            
            self._apply_compression(default_k)
            self.statusbar.config(text=f"Rasm muvaffaqiyatli yuklandi: {shape[1]}x{shape[0]}. Slayder orqali siqishni boshqaring.")
        except Exception as e:
            messagebox.showerror("Xatolik", f"Rasmni yuklashda xatolik yuz berdi:\n{str(e)}")

    def load_sample_image(self):
        """
        Dastur ishga tushganda yoki tugma bosilganda chiroyli sintetik namuna rasmni yaratib yuklaydi.
        """
        w, h = 480, 360
        # Chiroyli gradient + geometrik shakllar
        img = Image.new('RGB', (w, h), color=(30, 41, 59))
        draw = ImageDraw.Draw(img)
        
        # Diagonal rangli chiziqlar va doiralar
        for i in range(0, w + h, 15):
            draw.line([(0, i), (i, 0)], fill=(int(255 * (i/(w+h))), 120, 200), width=3)
            
        draw.ellipse([60, 50, 200, 190], fill=(234, 88, 12), outline=(255, 255, 255), width=3)
        draw.rectangle([240, 100, 420, 280], fill=(16, 185, 129), outline=(255, 255, 255), width=3)
        draw.ellipse([180, 160, 320, 300], fill=(59, 130, 246), outline=(255, 255, 255), width=3)
        
        draw.text((80, 20), "TIU SVD Compression Demo", fill=(255, 255, 255))
        draw.text((80, 320), "Singular Value Decomposition (A = U * Sigma * V^T)", fill=(241, 245, 249))

        self.statusbar.config(text="Namuna tasvir yuklanmoqda...")
        self.update_idletasks()
        
        shape = self.engine.load_image(img)
        self.current_file_path = "sample_demo.png"
        
        self.lbl_file_name.config(text="Fayl: Namuna sintetik tasvir")
        self.lbl_resolution.config(text=f"O'lchami: {w} × {h} px (RGB)")
        self.lbl_max_rank.config(text=f"Maksimal rank: {self.engine.max_k}")
        
        self.k_slider.config(from_=1, to=self.engine.max_k)
        default_k = max(1, int(self.engine.max_k * 0.12)) # 12%
        self.k_slider.set(default_k)
        
        self._apply_compression(default_k)
        self.statusbar.config(text="Namuna rasm tayyor. Slayderni surib natijani tekshirib ko'ring.")

    def _apply_preset_frac(self, frac):
        if self.engine.original_image is not None:
            target_k = max(1, int(self.engine.max_k * frac))
            self.k_slider.set(target_k)
            self._apply_compression(target_k)

    def _on_slider_moved(self, value):
        k = int(float(value))
        self._apply_compression(k)

    def _apply_compression(self, k):
        if self.engine.original_image is None:
            return
            
        recon_img, stats = self.engine.compress_with_k(k)
        self.full_compressed_img = recon_img
        self.current_stats = stats
        
        # Matnlarni yangilash
        self.lbl_k_value.config(text=f"Rank k = {stats['k']} ({stats['k_percent']:.1f}%)")
        
        if stats['space_saving_pct'] > 0:
            saving_text = f"{stats['space_saving_pct']:.1f}% tejamkorlik ({stats['compression_ratio']:.1f}x kam)"
        else:
            saving_text = f"Ortiqcha ({stats['compression_ratio']:.2f}x)"
            
        self.lbl_ratio.config(text=f"Nazariy xotira: {saving_text}")
        self.lbl_elements.config(text=f"Sonlar: {stats['svd_elements']:,} / {stats['orig_elements']:,}")
        self.lbl_energy.config(text=f"Saqlangan energiya: {stats['avg_energy']:.2f}%")
        self.lbl_psnr.config(text=f"PSNR: {stats['psnr']:.2f} dB")
        self.lbl_mse.config(text=f"MSE xatolik: {stats['mse']:.2f}")
        self.lbl_quality.config(text=f"Sifat: {stats['quality_desc']}")
        
        # PSNR rangi
        if stats['psnr'] >= 35:
            self.lbl_psnr.config(fg="#16a34a") # yashil
        elif stats['psnr'] >= 28:
            self.lbl_psnr.config(fg="#2563eb") # ko'k
        elif stats['psnr'] >= 22:
            self.lbl_psnr.config(fg="#d97706") # to'q sariq
        else:
            self.lbl_psnr.config(fg="#dc2626") # qizil
            
        self._update_preview_displays()

    def _update_preview_displays(self):
        if self.engine.original_image is None or self.full_compressed_img is None:
            return
            
        # Canvas o'lchamini olish
        cw = max(100, self.canvas_left.winfo_width())
        ch = max(100, self.canvas_left.winfo_height())
        
        # Rasmni proportional o'lchamda moslashtirish (thumbnail)
        orig_copy = self.engine.original_image.copy()
        orig_copy.thumbnail((cw - 10, ch - 10), Image.Resampling.LANCZOS)
        
        comp_copy = self.full_compressed_img.copy()
        comp_copy.thumbnail((cw - 10, ch - 10), Image.Resampling.LANCZOS)
        
        self.original_preview_img = ImageTk.PhotoImage(orig_copy)
        self.compressed_preview_img = ImageTk.PhotoImage(comp_copy)
        
        self.canvas_left.config(image=self.original_preview_img, text="")
        self.canvas_right.config(image=self.compressed_preview_img, text="")

    def export_image(self):
        if self.full_compressed_img is None:
            messagebox.showwarning("Ogohlantirish", "Avval rasm yuklang va siqing!")
            return
            
        save_path = filedialog.asksaveasfilename(
            title="Siqilgan tasvirni saqlash",
            defaultextension=".png",
            filetypes=[("PNG rasmi", "*.png"), ("JPEG rasmi", "*.jpg"), ("WebP rasmi", "*.webp")]
        )
        if save_path:
            try:
                self.full_compressed_img.save(save_path)
                file_size_kb = os.path.getsize(save_path) / 1024.0
                messagebox.showinfo("Muvaffaqiyatli", f"Siqilgan rasm muvaffaqiyatli saqlandi!\nFayl hajmi: {file_size_kb:.1f} KB\nManzil: {save_path}")
            except Exception as e:
                messagebox.showerror("Xatolik", f"Faylni saqlashda xatolik yuz berdi:\n{str(e)}")

    def export_raw_svd(self):
        if self.engine.original_image is None or self.current_stats is None:
            messagebox.showwarning("Ogohlantirish", "Avval rasm yuklang!")
            return
            
        k = self.current_stats['k']
        save_path = filedialog.asksaveasfilename(
            title="Sof SVD matritsalarini saqlash (.npz)",
            defaultextension=".npz",
            filetypes=[("SVD Arxiv fayli", "*.npz")]
        )
        if save_path:
            try:
                actual_path, size_bytes = self.engine.save_raw_svd_archive(save_path, k)
                size_kb = size_bytes / 1024.0
                messagebox.showinfo(
                    "SVD Matritsa arxivi saqlandi",
                    f"Rank-{k} U, Sigma, V^T matritsalari to'liq saqlandi!\n"
                    f"Fayl: {os.path.basename(actual_path)}\n"
                    f"Fayl hajmi: {size_kb:.1f} KB\n"
                    f"Bu hech qanday JPEG/PNG siqishsiz, faqat matritsalar sonini kamaytirish orqali tejalgan sof hajmdir."
                )
            except Exception as e:
                messagebox.showerror("Xatolik", f"SVD arxivini saqlashda xatolik:\n{str(e)}")

    def show_spectrum_plot(self):
        if self.engine.original_image is None:
            messagebox.showwarning("Ogohlantirish", "Avval rasm yuklang!")
            return
            
        spec_data = self.engine.get_singular_values_data()
        if spec_data is None:
            return
            
        S, cumulative_energy = spec_data
        
        # Pop-up oyna
        plot_win = tk.Toplevel(self)
        plot_win.title("Singulyar qiymatlar spektrining kamayish grafigi (SVD Spectrum)")
        plot_win.geometry("780x520")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.5))
        fig.patch.set_facecolor('#f8fafc')
        
        # 1-grafik: Singulyar sonlarning eksponensial kamayishi
        ax1.plot(S, color='#1f6feb', lw=2)
        ax1.set_title(r"Singulyar sonlar $\sigma_i$ ning kamayishi", fontsize=11, fontweight='bold')
        ax1.set_xlabel("Indeks (i)")
        ax1.set_ylabel(r"$\sigma_i$ qiymati")
        ax1.grid(True, linestyle='--', alpha=0.6)
        
        # Hozirgi k chizig'i
        cur_k = self.current_stats['k'] if self.current_stats else 30
        ax1.axvline(cur_k, color='#dc2626', linestyle=':', label=f"Tanlangan k={cur_k}")
        ax1.legend()
        
        # 2-grafik: Jamlangan energiya foizi
        ax2.plot(cumulative_energy, color='#2ea043', lw=2)
        ax2.set_title("Jamlangan energiya ulushi (%)", fontsize=11, fontweight='bold')
        ax2.set_xlabel("Rank (k)")
        ax2.set_ylabel("Energiya (%)")
        ax2.axhline(90, color='#d97706', linestyle='--', label="90% chegara")
        ax2.axhline(99, color='#16a34a', linestyle='--', label="99% chegara")
        ax2.axvline(cur_k, color='#dc2626', linestyle=':', label=f"k={cur_k}")
        ax2.grid(True, linestyle='--', alpha=0.6)
        ax2.legend()
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=plot_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

if __name__ == "__main__":
    app = ImageBrakeApp()
    app.mainloop()
