"""
main_simulation.py
==================
TIU PBL 4-Loyiha: SIR Epidemiya va Logistik Populyatsiya Simulyatori.
Desktop ilovani ishga tushirish:
    python main_simulation.py
"""

from gui_simulation import SimulationApp


def main():
    print("==================================================================")
    print(" TIU PBL 4-Loyiha: ODE Simulyatsiya Lab (SIR & Logistik)")
    print(" Matematik asos: Eyler va 4-tartibli Runge-Kutta (RK4) usullari")
    print(" Desktop interfeysi ishga tushirilmoqda...")
    print("==================================================================")
    app = SimulationApp()
    app.mainloop()


if __name__ == "__main__":
    main()
