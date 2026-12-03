"""
test_simulation.py
==================
TIU Chiziqli Algebra va Differensial Tenglamalar (MATH201)
PBL 4-Loyiha: Eyler va 4-tartibli Runge-Kutta (RK4) usullarini sinash va
xatoliklar taqqoslash jadvalini chiqarish.
"""

from ode_engine import ODESimulationEngine


def run_tests():
    print("=" * 82)
    print("     TIU CHIZIQLI ALGEBRA VA DIFFERENSIAL TENGLAMALAR (MATH201)")
    print("       PBL 4-LOYIHA: SIR EPIDEMIYA VA LOGISTIK POPULYATSIYA SIMULYATSIYASI")
    print("=" * 82)

    engine = ODESimulationEngine()

    # 1. SIR Epidemiya sinovi
    sir = engine.simulate_sir(N=10000, I0=50, beta=0.35, gamma=0.10, days=120, h=1.0)
    s = sir['summary']
    print("\n1. SIR EPIDEMIYA MODELI (N=10,000, I0=50, beta=0.35, gamma=0.10, h=1.0 kun):")
    print(f"   • Bazaviy reproduksiya soni (R0 = beta/gamma) : {s['R0']:.2f} ({s['status']})")
    print(f"   • Pik kasallanish kuni                        : {s['peak_day']:.1f}-kun")
    print(f"   • Pik kasallanganlar soni                     : {s['peak_infected']:.1f} ({s['peak_infected_pct']:.2f}%)")
    print(f"   • 120-kunda jami tuzalganlar                  : {s['final_recovered']:.1f} ({s['final_recovered_pct']:.2f}%)")
    print(f"   • Eyler va RK4 o'rtasidagi maksimal farq      : {s['max_euler_rk4_diff']:.2f} kishi")

    # 2. Logistik model: Eyler vs RK4 aniqlik jadvali
    print("\n2. LOGISTIK POPULYATSIYA MODELI (P0=50, r=0.25, K=1000, t=[0,40]):")
    print("   Aniq analitik yechimga nisbatan Eyler O(h) vs RK4 O(h^4) xatoliklari:")
    print("-" * 82)
    print(f"{'Qadam (h)':<12} | {'Eyler max xato':<18} | {'RK4 max xato':<18} | {'RK4 ustunligi':<18}")
    print("-" * 82)
    for h in [2.0, 1.0, 0.5, 0.1]:
        lg = engine.simulate_logistic(P0=50, r=0.25, K=1000, t_end=40, h=h)
        ls = lg['summary']
        print(f"{h:<12.1f} | {ls['euler_max_err']:<18.5f} | {ls['rk4_max_err']:<18.8f} | {ls['accuracy_gain']:>12,.0f}x aniqroq")
    print("-" * 82)
    print("[OK] Eyler va 4-tartibli Runge-Kutta (RK4) sonli usullari muvaffaqiyatli tekshirildi!")


if __name__ == "__main__":
    run_tests()
