"""
main_pagerank.py
================
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani
PBL 2-Loyiha: Qidiruv tizimlari asosi (Google PageRank).

Ishga tushirish:
    python main_pagerank.py
"""

from gui_pagerank import PageRankApp

def main():
    print("==================================================================")
    print(" TIU PBL 2-Loyiha: Google PageRank Simulyatori")
    print(" Matematik asos: Xos sonlar va Xos vektorlar (Eigenvalues & Eigenvectors)")
    print(" Desktop interfeysi ishga tushirilmoqda...")
    print("==================================================================")
    app = PageRankApp()
    app.mainloop()

if __name__ == "__main__":
    main()
