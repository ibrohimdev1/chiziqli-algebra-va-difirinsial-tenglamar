"""
main_regression.py
==================
TIU PBL 3-Loyiha: Eng kichik kvadratlar usuli (Machine Learning — Linear Regression).
Desktop dasturni ishga tushirish uchun:
    python main_regression.py
"""

from gui_regression import LeastSquaresApp


def main():
    print("==================================================================")
    print(" TIU PBL 3-Loyiha: Least Squares ML Studio")
    print(" Matematik asos: Normal Tenglamalar (X^T X) * beta = X^T * y")
    print(" Desktop interfeysi ishga tushirilmoqda...")
    print("==================================================================")
    app = LeastSquaresApp()
    app.mainloop()


if __name__ == "__main__":
    main()
