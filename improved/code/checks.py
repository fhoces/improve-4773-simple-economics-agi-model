"""Tests of the code, Proposition 1, and the comparison with the authors' figures. Writes out/checks.txt and out/comparison.tsv."""
import csv, os
import numpy as np
from scipy.integrate import solve_ivp
import model as M
from run_figures import P, OUT, curves2, curves3, clouds, at
L = []; bad = 0
def ck(name, ok, info=""):
    L.append(f"{'PASS' if ok else 'FAIL'}  {name}  {info}")
cl = clouds()
# --- code
e = max(abs(at(cl["A"], K=k)["m_A"] - min(1, P["w"] * k)) for k in (.25, .5, 1, 1.5, 2, 8)); ck("T1 cloud A: m_A = min(1, w K_C), the paper's closed form", e < .005, f"largest gap {e:.4f}")
ok = all(r["s_v"] <= min(r["m_A"], r["m_H"]) for c in "AB" for k in (.5, 1, 3) for s in (.2, 1, 3) for r in [at(cl[c], K=k, S=s)]); ck("T2 s_v never above m_A or m_H", ok)
m, d2 = curves2(); g, d3 = curves3()
def ivp(f, x0, x1, y0, xs): return solve_ivp(f, (x0, x1), [y0], t_eval=xs, rtol=1e-10, atol=1e-12, method="LSODA").y[0]
a = ivp(lambda x, y: M.dS(y, P["T_m0"]*(1-x), .05, P["d"]) / P["speed_m"], 0, 1, P["S0"], m); b = ivp(lambda x, y: M.dtau(y, .1, P["eta"], x) / P["speed_gap"], g[0], g[-1], P["tau0"], g)
e = max(abs(a - d2["fixed policy"]).max(), abs(b - d3["no response"]).max()); ck("T3 a second solver agrees", e < 1e-6, f"largest gap {e:.1e}")
v, dd, k = P["speed_m"], P["d"], P["T_m0"]                                  # closed form of (24) with T_m = T_m0(1 - v t)
A = (k + .05) / dd + k * v / dd**2; cf = A - k/dd*m + (P["S0"] - A) * np.exp(-dd * m / v); e = abs(cf - d2["fixed policy"]).max(); ck("T4 fixed policy equals the closed form of the linear law", e < 1e-6, f"largest gap {e:.1e}")
m_, h2 = curves2(4001); g_, h3 = curves3(3761); e = max(abs(h2[c][::2] - d2[c]).max() for c in d2); e = max(e, max(abs(h3[c][::2] - d3[c]).max() for c in d3)); ck("T5 half the step changes nothing", e < 1e-3, f"largest gap {e:.1e}")
t = np.linspace(0, 400, 40001); e = abs(M.rk4(lambda x, y: M.dS(y, .3, .2, P["d"]), 5, t)[-1] - M.S_star(.3, .2, P["d"])) + abs(M.rk4(lambda x, y: M.dtau(y, .1, P["eta"], .4), .9, t)[-1] - M.tau_star(.1, P["eta"], .4)); ck("T6 constant inputs reach the printed steady states", e < 1e-9, f"{e:.1e}")
# --- Proposition 1
for c in "AB":
    r = [at(cl[c], K=k) for k in (.25, .5, 1, 2, 4, 8, 100, 1e6)]; ck(f"P1 cloud {c}: m_A never falls as K_C rises and reaches 1", all(np.diff([u["m_A"] for u in r]) >= 0) and r[-1]["m_A"] == 1, " ".join(f"{u['m_A']:.3f}" for u in r))
    f = lambda **q: at(cl[c], **q)["m_H"]; ck(f"P2 cloud {c}: m_H rises with S_nm and B, falls with w and latency", f(S=.5) < f(S=1) < f(S=2) and f(B=1) < f(B=2) < f(B=4) and f(w=.25) > f(w=.5) > f(w=1) and f(lat=.5) > f() > f(lat=2), f"S_nm 0.5, 1, 2: {f(S=.5):.3f} {f(S=1):.3f} {f(S=2):.3f}")
    z = at(cl[c], K=1e6); ck(f"P3 cloud {c}: in the limit s_v = m_H and the gap = 1 - s_v (equation 22)", z["s_v"] == z["m_H"] and abs(z["gap"] - 1 + z["s_v"]) < 1e-12, f"s_v {z['s_v']:.3f}, gap {z['gap']:.3f}")
    u = [at(cl[c], K=k, S=1/k) for k in (1, 2, 4, 8)]; L.append(f"note  cloud {c}, K_C 1 2 4 8 with S_nm = 1/K_C: m_A " + " ".join(f"{x['m_A']:.3f}" for x in u) + "; s_v " + " ".join(f"{x['s_v']:.3f}" for x in u))
# --- comparison with the figures, 4 percent, only points not used to set a value
use = {("2","dashed Tsim=0.2"): (0,.5,1), ("2","dashed Tsim=0.45"): (0,.5,1), ("2","fixed policy"): np.arange(.1,.91,.05), ("2","adaptive policy"): np.arange(.45,.96,.05),
       ("3","dashed Tnm=0.5"): np.arange(.2,.91,.05), ("3","no response"): np.arange(.2,.81,.05), ("3","always high"): np.arange(.2,.96,.05), ("3","adaptive"): np.arange(.2,.96,.05)}
rows = list(csv.DictReader(open(f"{OUT}/figure_readings.tsv"), delimiter="\t")); comp = []
for (f, c), xs in use.items():
    x, d = (m, d2) if f == "2" else (g, d3); got = []
    for r in rows:
        if (r["figure"], r["curve"]) == (f, c) and r["x"] and any(abs(float(r["x"]) - q) < 1e-6 for q in xs) and r["value"] != "not readable":
            y, o = float(r["value"]), float(np.interp(float(r["x"]), x, d[c])); got.append(abs(o/y - 1)); comp.append((f, c, r["x"], r["value"], f"{o:.4f}", f"{100*(o/y-1):.2f}"))
    ck(f"F{f} {c}: within 4 percent", max(got) <= .04, f"{sum(q <= .04 for q in got)} of {len(got)} points, {len(xs)-len(got)} not readable; largest gap {100*max(got):.2f} percent")
sv = at(cl["B"])["s_v"]; ck("F1 s_v of cloud B against the printed 0.59 (soft: the cloud is fitted to the picture)", abs(sv/.59 - 1) <= .04, f"{sv:.4f} against 0.59")
L.append(f"note  cloud A, the model as written with K_C = 1: s_v {at(cl['A'])['s_v']:.4f}; it cannot pass m_A = w K_C = {P['w']}")
open(f"{OUT}/comparison.tsv", "w").write("figure\tcurve\tx\tauthors (read)\tours\tpercent\n" + "".join("\t".join(r) + "\n" for r in comp))
open(f"{OUT}/checks.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
