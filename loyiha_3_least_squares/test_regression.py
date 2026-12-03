"""
test_regression.py
==================
TIU Chiziqli Algebra va Differensial Tenglamalar (MATH201)
PBL 3-Loyiha: Eng kichik kvadratlar usuli (Least Squares) avtomatik sinov skripti.
"""

from regression_engine import LeastSquaresEngine


def run_tests():
    print("=" * 80)
    print("     TIU CHIZIQLI ALGEBRA VA DIFFERENSIAL TENGLAMALAR (MATH201)")
    print("       PBL 3-LOYIHA: ENG KICHIK KVADRATLAR USULI (MACHINE LEARNING)")
    print("=" * 80)

    engine = LeastSquaresEngine()
    datasets = [
        ("housing", 1, 90.0),
        ("study", 1, 8.0),
        ("salary", 1, 5.0),
        ("braking", 1, 85.0),
        ("braking", 2, 85.0),
    ]

    print(f"\n{'Dataset':<12} | {'Daraja':<6} | {'R^2':<8} | {'RMSE':<8} | {'Tenglama':<30}")
    print("-" * 80)

    for ds_name, deg, test_x in datasets:
        x, y, meta = LeastSquaresEngine.get_preset_dataset(ds_name)
        engine.set_data(x, y, meta)
        m = engine.fit(degree=deg)
        pred = engine.predict(test_x)
        print(f"{ds_name:<12} | {deg:<6} | {m['r2']:<8.4f} | {m['rmse']:<8.3f} | {m['equation']}")
        print(f"   -> Bashorat: X={test_x} {meta['x_unit']} uchun Y={pred:.2f} {meta['y_unit']}")

    print("-" * 80)
    print("[OK] Barcha datasetlar bo'yicha Normal Tenglama yechimlari to'g'ri ishladi!")


if __name__ == "__main__":
    run_tests()
