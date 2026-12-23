"""The core model of "Some Simple Economics of AGI" (Catalini, Hui and Wu, arXiv 2602.20946v2), Section 5.
Equation numbers are the paper's. Nothing here depends on the figures."""
import numpy as np

# ---- static block, equations (19) to (23): tasks i, wage w, verification budget B
def cost_automate(i, K_C): return i / K_C                       # (19)
def cost_verify(t_fb, S_nm, w): return w * t_fb / S_nm           # (20)
def shares(c_A, c_H, w, B):
    """m_A and m_H (21), the gap, and the verified share s_v (23)"""
    a, h = c_A < w, c_H < B
    m_A, m_H = a.mean(), h.mean()
    return dict(m_A=m_A, m_H=m_H, gap=m_A - m_H, s_v=(a & h).mean())

# ---- the two laws of motion
def dS(S, T_m, T_sim, d): return T_m + T_sim - d * S             # (24)
def dtau(tau, T_nm, eta, gap): return (1 - tau) * T_nm - tau * eta * max(gap, 0.0)    # (25)
def S_star(T_m, T_sim, d): return (T_m + T_sim) / d              # Proposition 2
def tau_star(T_nm, eta, gap): return T_nm / (T_nm + eta * np.maximum(gap, 0))         # Proposition 3

def rk4(f, y0, x):
    """classical Runge-Kutta for one variable on the grid x"""
    y = np.empty(len(x)); y[0] = y0
    for k in range(len(x) - 1):
        h, u, v = x[k + 1] - x[k], x[k], y[k]
        a = f(u, v); b = f(u + h/2, v + h/2*a); c = f(u + h/2, v + h/2*b); e = f(u + h, v + h*c)
        y[k + 1] = v + h/6 * (a + 2*b + 2*c + e)
    return y

def experience_path(m, S0, speed, T_m0, d, T_sim_of_m):
    """stock S_nm along automation m_A, with m_A rising at a constant speed and T_m = T_m0 (1 - m_A)"""
    return rk4(lambda x, S: dS(S, T_m0 * (1 - x), T_sim_of_m(x), d) / speed, S0, m)

def alignment_path(gap, tau0, speed, eta, T_nm_of_gap):
    """alignment tau along the measurability gap, with the gap rising at a constant speed"""
    return rk4(lambda x, t: dtau(t, T_nm_of_gap(x), eta, x) / speed, tau0, gap)
