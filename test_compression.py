"""
test_compression.py
===================
SVD asosidagi rasm siqish algoritmini avtomatik test qilish va
matematik tahlil jadvalini chiqarish skripti.
"""

import os
import numpy as np
from PIL import Image, ImageDraw
from svd_engine import SVDEngine

def create_rich_sample(width=400, height=300):
    """
    Test uchun rangli va detallarga boy rasm yaratish.
    """
    img = Image.new('RGB', (width, height), color=(20, 30, 48))
    draw = ImageDraw.Draw(img)
    
    # Gradient va naqshlar
    for y in range(height):
        r = int(255 * (y / height))
        g = int(180 * (1 - y / height))
        b = 150
        draw.line([(0, y), (width, y)], fill=(r, g, b))
        
    draw.rectangle([50, 50, 180, 180], fill=(244, 63, 94), outline=(255, 255, 255), width=3)
    draw.ellipse([140, 90, 280, 230], fill=(59, 130, 246), outline=(255, 255, 255), width=3)
    draw.polygon([(280, 70), (380, 210), (220, 210)], fill=(16, 185, 129), outline=(255, 255, 255), width=3)
    draw.text((30, 260), "TIU Linear Algebra - SVD Compression Test", fill=(255, 255, 255))
    
    os.makedirs("test_outputs", exist_ok=True)
    sample_path = os.path.join("test_outputs", "original_sample.png")
    img.save(sample_path)
    return sample_path

def run_benchmarks():
    print("=" * 78)
    print("      TIU CHIZIQLI ALGEBRA VA DIFFERENSIAL TENGLAMALAR")
    print("         PBL 1-LOYIHA: SVD RASM SIQISH METRIKALAR TAHLILI")
    print("=" * 78)
    
    sample_file = create_rich_sample(400, 300)
    engine = SVDEngine()
    shape = engine.load_image(sample_file)
    h, w, c = shape
    
    print(f"Tasvir o'lchami: {w} x {h} px, Kanallar: {c} (RGB)")
    print(f"Asl piksellar/raqamlar soni: {h * w * c:,} ta")
    print(f"Maksimal SVD rank (min(m, n)): {engine.max_k}")
    print("-" * 78)
    print(f"{'Rank (k)':<10} | {'SVD Sonlar':<12} | {'Tejamkorlik':<13} | {'Energiya %':<11} | {'MSE':<10} | {'PSNR (dB)':<10}")
    print("-" * 78)
    
    test_k_values = [5, 15, 30, 60, 100, 200]
    
    for k in test_k_values:
        if k > engine.max_k:
            continue
        recon_img, stats = engine.compress_with_k(k)
        
        # Natijani saqlash
        out_name = os.path.join("test_outputs", f"compressed_k_{k}.png")
        recon_img.save(out_name)
        
        print(f"{stats['k']:<10} | {stats['svd_elements']:<12,d} | {stats['space_saving_pct']:>10.1f} % | {stats['avg_energy']:>9.2f} % | {stats['mse']:>10.2f} | {stats['psnr']:>9.2f} dB")
        
    print("-" * 78)
    
    # SVD raw arxivni test qilish
    raw_archive = os.path.join("test_outputs", "package_k30.npz")
    actual_path, archive_size = engine.save_raw_svd_archive(raw_archive, 30)
    orig_raw_size = h * w * c
    print(f"\n[OK] Sof SVD matritsa arxivi saqlandi: {actual_path} ({archive_size / 1024.0:.1f} KB)")
    
    # Qayta o'qish
    loaded_img, l_shape, l_k = SVDEngine.load_raw_svd_archive(actual_path)
    print(f"[OK] Arxivdan qayta tiklangan rasm: o'lchami={l_shape}, rank={l_k}")
    print(f"[OK] Barcha sinov tasvirlari 'test_outputs' jildiga saqlandi!")

if __name__ == "__main__":
    run_benchmarks()
