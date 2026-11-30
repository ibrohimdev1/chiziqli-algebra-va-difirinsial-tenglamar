"""
svd_engine.py
==============
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani
PBL 1-Loyiha: Ma'lumotlarni qisish va Matritsalar (SVD yoyilmasi).

MUHIM MATEMATIK NAZARIYA VA FORMULALAR:
----------------------------------------
1. Singulyar Qiymatlar Yoyilmasi (SVD):
   Har qanday A (m x n) o'lchamli matritsani uchta matritsa ko'paytmasi
   ko'rinishida yozish mumkin:
       A = U * Sigma * V^T

   Bu yerda:
   - U: (m x m) o'lchamli ortogonal matritsa. U ning ustunlari A*A^T ning
     xos vektorlaridan (chap singulyar vektorlar) iborat.
   - Sigma: (m x n) diagonal matritsa. Bosh diagonalida kamayish tartibida
     joylashgan manfiy bo'lmagan singulyar sonlar (sigma_1 >= sigma_2 >= ...) o'rin olgan.
   - V^T: (n x n) o'lchamli ortogonal matritsa. V ning ustunlari A^T*A ning
     xos vektorlaridan (o'ng singulyar vektorlar) iborat.

2. Rank-k yaqinlashuvi (Eckart-Young-Mirsky teoremasi):
   Agar biz barcha n ta emas, faqat eng katta k ta singulyar qiymatni saqlab qolsak:
       A_k = sum_{i=1}^k (sigma_i * u_i * v_i^T) = U[:, :k] * Sigma[:k] * V^T[:k, :]
   bu A matritsasiga ranki k bo'lgan eng yaqin (eng kichik Frobenius xatolikdagi)
   optimal yaqinlashuvchi matritsadir!

3. Xotiraning tejalishi:
   - Asl rasm: m * n ta son talab qiladi.
   - Siqilgan SVD: k * (m + n + 1) ta son talab qiladi.
"""

import numpy as np
from PIL import Image
import os
import math

class SVDEngine:
    """
    Tasvirlarni SVD (Singular Value Decomposition) usuli yordamida
    siqish, qayta tiklash va metrikalarini hisoblash uchun asosiy sinf.
    """

    def __init__(self):
        # Asl rasm obyektlari
        self.original_image = None
        self.original_array = None
        self.image_shape = None # (balandlik, kenglik, kanallar)
        self.is_rgb = True      # Rangli (RGB) yoki oq-qora (Grayscale)
        
        # SVD hisoblash natijalarini keshda saqlash
        # Har bir kanal uchun: (U, S, Vt) uchligi saqlanadi
        self.svd_cache = []
        self.max_k = 1          # Maksimal mumkin bo'lgan rank = min(m, n)

    def load_image(self, file_path_or_image):
        """
        1-QADAM: Tasvirni yuklash va uni raqamli matritsaga o'tkazish.
        
        Parametrlar:
            file_path_or_image: Rasm faylining manzili (str) yoki PIL.Image obyekti.
        Natija:
            image_shape: Tasvirning o'lchamlari (balandlik, kenglik, kanallar).
        """
        # Agar fayl manzili berilgan bo'lsa, PIL orqali ochamiz
        if isinstance(file_path_or_image, str):
            img = Image.open(file_path_or_image)
        else:
            img = file_path_or_image
            
        # Agar rasmda shaffoflik (Alpha kanal - RGBA) bo'lsa, oq fonga o'tkazamiz
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        elif img.mode != 'RGB' and img.mode != 'L':
            # Har qanday boshqa formatni standart RGB ga o'tkazish
            img = img.convert('RGB')
            
        self.original_image = img
        # Rasmni sonlar massiviga (float64 matritsaga) aylantiramiz
        self.original_array = np.array(img, dtype=np.float64)
        
        # Tasvir ranglimi yoki oq-qorami ekanini aniqlaymiz
        if len(self.original_array.shape) == 3 and self.original_array.shape[2] >= 3:
            self.is_rgb = True
            h, w, c = self.original_array.shape
            self.image_shape = (h, w, 3)
            # Maksimal singulyar sonlar miqdori balandlik va kenglikning kichigiga teng
            self.max_k = min(h, w)
            self._compute_full_svd() # SVD ni hisoblaymiz
        else:
            self.is_rgb = False
            h, w = self.original_array.shape[:2]
            self.image_shape = (h, w, 1)
            self.max_k = min(h, w)
            self._compute_full_svd()

        return self.image_shape

    def _compute_full_svd(self):
        """
        2-QADAM: Har bir rang kanali uchun SVD yoyilmasini hisoblash.
        Bu jarayon har bir rasm uchun faqat 1 marta bajariladi va keshga olinadi.
        """
        self.svd_cache = []
        if self.is_rgb:
            # RGB tasvirda 3 ta kanal bor: 0-Qizil (Red), 1-Yashil (Green), 2-Ko'k (Blue)
            for ch in range(3):
                # ch-kanal matritsasini ajratib olamiz: o'lchami (h x w)
                channel_mat = self.original_array[:, :, ch]
                
                # numpy.linalg.svd funksiyasi:
                # U: chap singulyar vektorlar matritsasi (h x k_max)
                # S: singulyar qiymatlar vektori (kamayish tartibidagi sonlar) (k_max,)
                # Vt: o'ng singulyar vektorlar transponirlangani (k_max x w)
                U, S, Vt = np.linalg.svd(channel_mat, full_matrices=False)
                self.svd_cache.append((U, S, Vt))
        else:
            # Kulrang (1 kanalli) rasm uchun yagona matritsa
            channel_mat = self.original_array if len(self.original_array.shape) == 2 else self.original_array[:, :, 0]
            U, S, Vt = np.linalg.svd(channel_mat, full_matrices=False)
            self.svd_cache.append((U, S, Vt))

    def compress_with_k(self, k):
        """
        3-QADAM: Berilgan k ta singulyar qiymat orqali rasmni qayta tiklash (Siqish).
        
        Parametrlar:
            k: Saqlab qolinadigan singulyar qiymatlar soni (1 dan max_k gacha).
        Natija:
            reconstructed_image: Qayta tiklangan yangi rasm (PIL Image).
            stats: Matematik va sifat ko'rsatkichlari (dict).
        """
        if not self.svd_cache:
            raise ValueError("Xatolik: Avval rasm yuklanishi kerak!")

        # k qiymatini chegaralar oralig'ida tekshiramiz
        k = max(1, min(int(k), self.max_k))
        h, w = self.image_shape[:2]
        
        reconstructed_channels = []
        energy_retained_list = []
        
        # Har bir kanal (R, G, B) ni alohida-alohida qayta tiklaymiz
        for U, S, Vt in self.svd_cache:
            # --- ASOSIY MATEMATIK AMAL: Rank-k matritsasini yig'ish ---
            # U ning dastlabki k ta ustuni: U[:, :k]
            # S ning dastlabki k ta qiymati: S[:k]
            # Vt ning dastlabki k ta qatori: Vt[:k, :]
            # Tezkor matritsaviy ko'paytirish: (U[:, :k] * S[:k]) @ Vt[:k, :]
            approx_channel = (U[:, :k] * S[:k]) @ Vt[:k, :]
            
            # Piksellar qiymati [0, 255] oralig'ida bo'lishi shart (clipping)
            approx_channel = np.clip(approx_channel, 0, 255)
            reconstructed_channels.append(approx_channel)
            
            # Saqlangan energiya foizini hisoblaymiz:
            # Jami energiya = sum(S^2) (Frobenius normasi kvadrati)
            # Saqlangan energiya = sum(S[:k]^2)
            total_energy = np.sum(S ** 2)
            k_energy = np.sum(S[:k] ** 2)
            energy_retained_list.append((k_energy / total_energy) * 100.0)

        # Qayta yig'ish: 3 ta kanalni bitta rangli tasvir massiviga birlashtiramiz
        if self.is_rgb:
            reconstructed_array = np.stack(reconstructed_channels, axis=2).astype(np.uint8)
            orig_uint8 = np.clip(self.original_array[:, :, :3], 0, 255).astype(np.uint8)
        else:
            reconstructed_array = reconstructed_channels[0].astype(np.uint8)
            orig_uint8 = np.clip(self.original_array, 0, 255).astype(np.uint8)

        # Massivni rasm formatiga o'tkazish
        reconstructed_image = Image.fromarray(reconstructed_array)
        
        # Matematik va sifat ko'rsatkichlarini hisoblaymiz
        stats = self._calculate_metrics(orig_uint8, reconstructed_array, k, energy_retained_list)
        
        return reconstructed_image, stats

    def _calculate_metrics(self, orig, recon, k, energy_list):
        """
        4-QADAM: Sifat va Tejamkorlik Metrikalarini hisoblash:
        - Xotira tejamkorligi (Compression Ratio & Space Saving %)
        - MSE (Mean Squared Error — O'rtacha kvadratik xatolik)
        - PSNR (Peak Signal-to-Noise Ratio — Desibellarda sifat ko'rsatkichi)
        """
        h, w = self.image_shape[:2]
        c = 3 if self.is_rgb else 1
        
        # Nazariy jihatdan saqlanadigan sonlar miqdori:
        # Asl rasmda: h * w * c ta son
        # SVD da: k * (h + w + 1) * c ta son
        orig_elements = h * w * c
        svd_elements = k * (h + w + 1) * c
        
        # Siqish koeffitsiyenti (necha barobar kam joy olgani)
        compression_ratio = orig_elements / max(1, svd_elements)
        # Tejalgan xotira foizi
        space_saving_pct = (1.0 - (svd_elements / orig_elements)) * 100.0
        
        # 1. MSE hisoblash: har bir pikseldagi farq kvadratlarining o'rtachasi
        diff = orig.astype(np.float64) - recon.astype(np.float64)
        mse = np.mean(diff ** 2)
        
        # 2. PSNR hisoblash: 20 * log10(MAX / sqrt(MSE))
        # Agar MSE nol bo'lsa (mukammal aynan bir xil), PSNR = 100 dB
        if mse == 0:
            psnr = 100.0
        else:
            psnr = 20.0 * math.log10(255.0 / math.sqrt(mse))
            
        avg_energy = float(np.mean(energy_list))
        
        # Inson tushunadigan sifat tavsifi
        if psnr >= 38:
            quality_desc = "A'lo (Originaldan deyarli farq yo'q)"
        elif psnr >= 30:
            quality_desc = "Juda yaxshi (Yuqori sifat)"
        elif psnr >= 25:
            quality_desc = "O'rtacha (Sezilarli tejamkorlik)"
        elif psnr >= 20:
            quality_desc = "Past (Yuqori darajada siqilgan)"
        else:
            quality_desc = "Minimal (Mavhum ko'rinish)"

        return {
            'k': k,
            'max_k': self.max_k,
            'k_percent': (k / self.max_k) * 100.0,
            'orig_elements': orig_elements,
            'svd_elements': svd_elements,
            'compression_ratio': compression_ratio,
            'space_saving_pct': space_saving_pct,
            'mse': mse,
            'psnr': psnr,
            'quality_desc': quality_desc,
            'avg_energy': avg_energy
        }

    def get_singular_values_data(self):
        """
        Singulyar qiymatlarning kamayish grafigini chizish uchun
        kamayuvchi sigma qiymatlarini va jamlangan energiya foizini qaytaradi.
        """
        if not self.svd_cache:
            return None
        
        S = self.svd_cache[0][1] # Birinchi kanalning singulyar qiymatlari
        cumulative_energy = np.cumsum(S ** 2) / np.sum(S ** 2) * 100.0
        return S, cumulative_energy

    def save_raw_svd_archive(self, file_path, k):
        """
        Haqiqiy SVD ma'lumotlarini (U, S, V^T matritsalarini float16 aniqlikda)
        alohida arxiv fayliga (.npz) saqlash. Bu hech qanday JPEG/PNG siqishsiz,
        sof chiziqli algebra orqali olingan haqiqiy siqilgan faylni beradi.
        """
        if not file_path.endswith('.npz') and not file_path.endswith('.svdzip'):
            file_path += '.npz'
            
        k = max(1, min(int(k), self.max_k))
        save_dict = {
            'shape': np.array(self.image_shape, dtype=np.int32),
            'k': np.array(k, dtype=np.int32),
            'is_rgb': np.array(self.is_rgb, dtype=bool)
        }
        for ch, (U, S, Vt) in enumerate(self.svd_cache):
            # Faqat dastlabki k ta ustun va qatorni saqlaymiz
            save_dict[f'U_{ch}'] = U[:, :k].astype(np.float16)
            save_dict[f'S_{ch}'] = S[:k].astype(np.float16)
            save_dict[f'Vt_{ch}'] = Vt[:k, :].astype(np.float16)
            
        actual_path = file_path if file_path.endswith('.npz') else file_path + '.npz'
        with open(actual_path, 'wb') as f:
            np.savez_compressed(f, **save_dict)
        return actual_path, os.path.getsize(actual_path)

    @staticmethod
    def load_raw_svd_archive(file_path):
        """
        Arxiv (.npz) faylidan SVD matritsalarini o'qib olib,
        hech qanday qo'shimcha ma'lumotsiz rasmni to'liq qayta tiklash.
        """
        if not os.path.exists(file_path) and os.path.exists(file_path + '.npz'):
            file_path = file_path + '.npz'
            
        data = np.load(file_path)
        shape = tuple(data['shape'])
        k = int(data['k'])
        is_rgb = bool(data['is_rgb'])
        channels_count = 3 if is_rgb else 1
        
        reconstructed_channels = []
        for ch in range(channels_count):
            U = data[f'U_{ch}'].astype(np.float64)
            S = data[f'S_{ch}'].astype(np.float64)
            Vt = data[f'Vt_{ch}'].astype(np.float64)
            # Matritsalarni qayta ko'paytiramiz: A = U * S * Vt
            approx = (U * S) @ Vt
            approx = np.clip(approx, 0, 255)
            reconstructed_channels.append(approx)
            
        if is_rgb:
            arr = np.stack(reconstructed_channels, axis=2).astype(np.uint8)
        else:
            arr = reconstructed_channels[0].astype(np.uint8)
            
        return Image.fromarray(arr), shape, k
