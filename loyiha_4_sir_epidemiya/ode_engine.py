"""
ode_engine.py
=============
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani (MATH201)
PBL 4-Loyiha: Kompyuter simulyatsiyasi (Epidemiya / Populyatsiya).

Mavzu: Eyler (Euler) va 4-tartibli Runge-Kutta (RK4) sonli usullari yordamida
       kasallik tarqalishi (SIR modeli) hamda logistik populyatsiyani
       vaqt bo'yicha modellashtiruvchi dastur.

MUHIM MATEMATIK NAZARIYA:
--------------------------
1. SIR Epidemiya Differensial Tenglamalar Sistemasi (Kermack-McKendrick, 1927):
   Aholi N kishi 3 guruhga ajratiladi:
   - S(t) (Susceptible): Sog'lom, kasallikka moyil kishilar
   - I(t) (Infected)   : Kasallangan va yuqtiruvchi kishilar
   - R(t) (Recovered)  : Tuzalgan (immunitet olgan) kishilar
   Shart: S(t) + I(t) + R(t) = N

   Differensial tenglamalar sistemasi:
       dS/dt = -beta * (S * I) / N
       dI/dt =  beta * (S * I) / N - gamma * I
       dR/dt =  gamma * I

   Bazaviy reproduksiya soni (R_0):
       R_0 = beta / gamma
   - Agar R_0 > 1: Epidemiya avj oladi!
   - Agar R_0 < 1: Kasallik o'z-o'zidan so'nadi!

2. Logistik Populyatsiya Differensial Tenglamasi (Verhulst modeli):
       dP/dt = r * P * (1 - P / K)
   bu yerda:
   - r: Populyatsiyaning o'sish sur'ati
   - K: Muhitning maksimal sig'imi (Carrying capacity)
   Aniq analitik yechimi mavjud:
       P(t) = (K * P_0 * e^(r*t)) / (K + P_0 * (e^(r*t) - 1))

3. Sonli Yechish Usullari (Numerical Methods):
   A) Eyler usuli (1-tartibli aniqlik, xatolik O(h)):
       y_{n+1} = y_n + h * f(t_n, y_n)

   B) 4-tartibli Runge-Kutta usuli — RK4 (4-tartibli aniqlik, xatolik O(h^4)):
       k1 = f(t_n,         y_n)
       k2 = f(t_n + h/2,   y_n + (h/2)*k1)
       k3 = f(t_n + h/2,   y_n + (h/2)*k2)
       k4 = f(t_n + h,     y_n + h*k3)
       y_{n+1} = y_n + (h / 6) * (k1 + 2*k2 + 2*k3 + k4)
"""

import numpy as np
import math


class ODESimulationEngine:
    """
    Oddiy differensial tenglamalar (ODE) sistemalarini Eyler va 4-tartibli
    Runge-Kutta (RK4) usullari yordamida yechuvchi hamda ularning aniqligini
    solishtiruvchi matematik dvigatel.
    """

    @staticmethod
    def solve_euler(f, y0, t_start, t_end, h):
        """
        1-USUL: Eyler sonli usuli (Explicit Euler Method).
        Har bir qadamda: y_{n+1} = y_n + h * f(t_n, y_n)
        """
        h = max(0.01, float(h))
        num_steps = int(math.ceil((t_end - t_start) / h))
        t = np.linspace(t_start, t_end, num_steps + 1)
        actual_h = t[1] - t[0] if num_steps > 0 else h

        y0_arr = np.asarray(y0, dtype=np.float64)
        Y = np.zeros((num_steps + 1, len(y0_arr)), dtype=np.float64)
        Y[0] = y0_arr

        for i in range(num_steps):
            # Eyler formulasi: keyingi qiymat = joriy + qadam * hosila
            Y[i + 1] = Y[i] + actual_h * f(t[i], Y[i])

        return t, Y

    @staticmethod
    def solve_rk4(f, y0, t_start, t_end, h):
        """
        2-USUL: 4-tartibli Runge-Kutta usuli (Classic RK4 Method).
        Har bir qadamda 4 ta qiyalik (k1, k2, k3, k4) o'rtacha vazn bilan olinadi.
        Xatolik darajasi O(h^4) — Eyler usulidan minglab marta aniqroq!
        """
        h = max(0.01, float(h))
        num_steps = int(math.ceil((t_end - t_start) / h))
        t = np.linspace(t_start, t_end, num_steps + 1)
        actual_h = t[1] - t[0] if num_steps > 0 else h

        y0_arr = np.asarray(y0, dtype=np.float64)
        Y = np.zeros((num_steps + 1, len(y0_arr)), dtype=np.float64)
        Y[0] = y0_arr

        for i in range(num_steps):
            ti = t[i]
            yi = Y[i]
            k1 = f(ti, yi)
            k2 = f(ti + 0.5 * actual_h, yi + 0.5 * actual_h * k1)
            k3 = f(ti + 0.5 * actual_h, yi + 0.5 * actual_h * k2)
            k4 = f(ti + actual_h, yi + actual_h * k3)
            Y[i + 1] = yi + (actual_h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        return t, Y

    def simulate_sir(self, N=10000, I0=50, R0_init=0, beta=0.35, gamma=0.10, days=120, h=1.0):
        """
        SIR Epidemiya modelini Eyler va RK4 usullari bilan parallel simulyatsiya qilish.
        """
        N = float(N)
        I0 = float(I0)
        R0_init = float(R0_init)
        S0 = max(0.0, N - I0 - R0_init)
        beta = float(beta)
        gamma = float(gamma)
        days = float(days)
        h = float(h)

        def sir_rhs(t, state):
            S, I, R = state
            dS = -beta * S * I / N
            dI = (beta * S * I / N) - gamma * I
            dR = gamma * I
            return np.array([dS, dI, dR], dtype=np.float64)

        y0 = [S0, I0, R0_init]

        # Ikkala usul bilan hisoblaymiz
        t_rk4, Y_rk4 = self.solve_rk4(sir_rhs, y0, 0.0, days, h)
        t_eul, Y_eul = self.solve_euler(sir_rhs, y0, 0.0, days, h)

        # Manfiy qiymatlardan himoya (katta h da Eyler biroz og'ishi mumkin)
        Y_rk4 = np.clip(Y_rk4, 0.0, N)
        Y_eul = np.clip(Y_eul, 0.0, N)

        # Asosiy epidemiologik ko'rsatkichlar (RK4 bo'yicha)
        R_naught = beta / gamma if gamma > 1e-12 else float('inf')
        peak_idx = int(np.argmax(Y_rk4[:, 1]))
        peak_infected = float(Y_rk4[peak_idx, 1])
        peak_day = float(t_rk4[peak_idx])
        final_recovered = float(Y_rk4[-1, 2])
        final_susceptible = float(Y_rk4[-1, 0])

        # Eyler vs RK4 maksimal farqi (I(t) kasallanganlar egri chizig'i bo'yicha)
        max_euler_rk4_diff = float(np.max(np.abs(Y_eul[:, 1] - Y_rk4[:, 1])))

        if R_naught > 1.0:
            epidemic_status = f"Epidemiya avj oladi (R₀ = {R_naught:.2f} > 1)"
        elif abs(R_naught - 1.0) < 0.02:
            epidemic_status = f"Chegara holati (R₀ ≈ 1)"
        else:
            epidemic_status = f"Epidemiya so'nadi (R₀ = {R_naught:.2f} < 1)"

        return {
            'model': 'sir',
            'params': {'N': N, 'I0': I0, 'S0': S0, 'R0_init': R0_init, 'beta': beta, 'gamma': gamma, 'days': days, 'h': h},
            't': [float(v) for v in t_rk4],
            'rk4': {
                'S': [float(v) for v in Y_rk4[:, 0]],
                'I': [float(v) for v in Y_rk4[:, 1]],
                'R': [float(v) for v in Y_rk4[:, 2]],
            },
            'euler': {
                'S': [float(v) for v in Y_eul[:, 0]],
                'I': [float(v) for v in Y_eul[:, 1]],
                'R': [float(v) for v in Y_eul[:, 2]],
            },
            'summary': {
                'R0': R_naught,
                'status': epidemic_status,
                'peak_infected': peak_infected,
                'peak_infected_pct': (peak_infected / N) * 100.0,
                'peak_day': peak_day,
                'final_recovered': final_recovered,
                'final_recovered_pct': (final_recovered / N) * 100.0,
                'final_susceptible': final_susceptible,
                'max_euler_rk4_diff': max_euler_rk4_diff
            }
        }

    def simulate_logistic(self, P0=50, r=0.25, K=1000, t_end=40, h=1.0):
        """
        Logistik populyatsiya modelini Eyler, RK4 va ANIQ ANALITIK yechim bilan
        solishtirish: dP/dt = r * P * (1 - P / K)
        """
        P0 = float(P0)
        r = float(r)
        K = float(K)
        t_end = float(t_end)
        h = float(h)

        def logistic_rhs(t, state):
            P = state[0]
            return np.array([r * P * (1.0 - P / K)], dtype=np.float64)

        t_rk4, Y_rk4 = self.solve_rk4(logistic_rhs, [P0], 0.0, t_end, h)
        t_eul, Y_eul = self.solve_euler(logistic_rhs, [P0], 0.0, t_end, h)

        # Aniq analitik yechim: P(t) = (K * P0 * e^(rt)) / (K + P0 * (e^(rt) - 1))
        exp_rt = np.exp(np.clip(r * t_rk4, -500, 500))
        P_exact = (K * P0 * exp_rt) / (K + P0 * (exp_rt - 1.0))

        P_rk4 = Y_rk4[:, 0]
        P_eul = Y_eul[:, 0]

        euler_max_err = float(np.max(np.abs(P_eul - P_exact)))
        rk4_max_err = float(np.max(np.abs(P_rk4 - P_exact)))
        accuracy_gain = euler_max_err / max(rk4_max_err, 1e-15)

        # Burilish nuqtasi (inflection point): P = K/2 bo'ladigan vaqt
        if 0 < P0 < K and r > 0:
            t_half = math.log((K - P0) / P0) / r
        else:
            t_half = 0.0

        return {
            'model': 'logistic',
            'params': {'P0': P0, 'r': r, 'K': K, 't_end': t_end, 'h': h},
            't': [float(v) for v in t_rk4],
            'exact': [float(v) for v in P_exact],
            'rk4': [float(v) for v in P_rk4],
            'euler': [float(v) for v in P_eul],
            'summary': {
                'K': K,
                'final_P': float(P_rk4[-1]),
                't_half': t_half,
                'euler_max_err': euler_max_err,
                'rk4_max_err': rk4_max_err,
                'accuracy_gain': accuracy_gain
            }
        }
