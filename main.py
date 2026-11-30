"""
main.py
=======
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani
PBL 1-loyiha: SVD orqali tasvirlarni siqish dasturi (ImageBrake)

Dasturni ishga tushirish uchun:
    python main.py
"""

from gui_app import ImageBrakeApp

def main():
    print("==================================================================")
    print(" TIU PBL Loyihasi: SVD Image Compression (ImageBrake)")
    print(" Matematik asos: Singulyar Qiymatlar Yoyilmasi (A = U * Sigma * V^T)")
    print(" Dastur grafik interfeysi ishga tushirilmoqda...")
    print("==================================================================")
    app = ImageBrakeApp()
    app.mainloop()

if __name__ == "__main__":
    main()
