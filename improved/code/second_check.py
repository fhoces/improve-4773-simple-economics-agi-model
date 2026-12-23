"""Second check, by an agent that did not write model.py. Uses none of its functions. Writes out/second_check.txt.
1. The curves of Figures 2 and 3 from solutions of equations (24) and (25) worked out by hand. 2. Every reading of the figures not used
to set a value. 3. Other time paths of automation. 4. What reading only separate markers does to the spread of a known cloud of tasks."""
import csv, json, os
import numpy as np
from scipy import ndimage
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.stats import beta, norm
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
P = json.load(open(f"{OUT}/settings.json")); L = []
d, Tm, S0, v, eta, u, g0, tau0 = (P[k] for k in ("d", "T_m0", "S0", "speed_m", "eta", "speed_gap", "gap0", "tau0"))
# 1. equation (24) with m_A = v t is linear in time; equation (25) with the gap = g0 + u t has an integrating factor
def S(t, t0, s0, Ts):
    q = lambda x: (Tm*(1 - v*x) + Ts)/d + Tm*v/d**2
    return q(t) + (s0 - q(t0))*np.exp(-d*(t - t0))
fixed = lambda m: S(m/v, 0, S0, .05)
def ladder(m):
    t, t1, t2 = m/v, P["m_step1"]/v, P["m_step2"]/v
    if t <= t1: return S(t, 0, S0, .05)
    s1 = S(t1, 0, S0, .05)
    return S(t, t1, s1, .2) if t <= t2 else S(t, t2, S(t2, t1, s1, .2), .45)
def al(g, a, y, T):
    F = lambda x: (T*x + eta*x*x/2)/u
    return y*np.exp(F(a) - F(g)) + quad(lambda x: T/u*np.exp(F(x) - F(g)), a, g)[0]
stepped = lambda g: al(g, g0, tau0, .1) if g <= .4 else al(g, .4, al(.4, g0, tau0, .1), .5)
C = {("2", "fixed policy"): fixed, ("2", "adaptive policy"): ladder, ("3", "no response"): lambda g: al(g, g0, tau0, .1),
     ("3", "always high"): lambda g: al(g, g0, tau0, .5), ("3", "adaptive"): stepped}
for f in "23":
    a = np.loadtxt(f"{OUT}/figure{f}.tsv", skiprows=1)
    names = open(f"{OUT}/figure{f}.tsv").readline().rstrip("\n").split("\t")
    for (k, c), fn in C.items():
        if k == f:
            j = names.index(c); e = max(abs(fn(r[0]) - r[j]) for r in a[::20]); L.append(f"{'PASS' if e < 1e-3 else 'FAIL'}  Figure {f}, {c}: solution by hand against run_figures.py, largest gap {e:.1e}")
# 2. all readings along the curves
for t in (.05, .2, .45): C["2", f"dashed Tsim={t}"] = lambda m, t=t: (Tm*(1 - m) + t)/d
for t in (.1, .5): C["3", f"dashed Tnm={t}"] = lambda g, t=t: t/(t + eta*g)
used = {("2", "dashed Tsim=0.05", "0.00"), ("2", "dashed Tsim=0.05", "1.00"), ("2", "fixed policy", "0.00"), ("2", "fixed policy", "1.00"), ("3", "dashed Tnm=0.1", "0.50")}
plan = {tuple(r[:3]) for r in csv.reader(open(f"{OUT}/comparison.tsv"), delimiter="\t")}
gap = {"in the plan's comparison": [], "not in it": []}; read = {}
for r in csv.DictReader(open(f"{OUT}/figure_readings.tsv"), delimiter="\t"):
    k = (r["figure"], r["curve"], r["x"]); read[k] = r["value"]
    if k[:2] in C and r["value"] != "not readable" and k not in used: gap["in the plan's comparison" if k in plan else "not in it"].append(100*abs(C[k[:2]](float(r["x"]))/float(r["value"]) - 1))
for k, q in gap.items(): L.append(f"{'PASS' if max(q) <= 4 else 'FAIL'}  readings not used for a setting, {k}: {len(q)}, largest gap {max(q):.2f} percent")
for n, s in (("first", "m_step1"), ("second", "m_step2")): L.append(f"note  height of the {n} dot of Figure 2: read {read['2', n + ' step Snm', '']}, ours {ladder(P[s]):.4f}")
# 3. m_A = (rate t)^p in place of p = 1, the rate set again at the right end of the red curve
xs = np.arange(.1, .91, .05); obs = np.array([float(read["2", "fixed policy", f"{x:.2f}"]) for x in xs]); end = float(read["2", "fixed policy", "1.00"])
def path(p, rate, at): return solve_ivp(lambda m, s: (Tm*(1 - m) + .05 - d*s)/(rate*p*max(m, 1e-9)**(1 - 1/p)), (1e-9, 1), [S0], t_eval=at, method="LSODA", rtol=1e-9, atol=1e-10).y[0]
for p in (.75, 1, 1.25, 2):
    r = brentq(lambda q: path(p, q, [1.0])[0] - end, .005, .5); L.append(f"note  Figure 2, red curve, automation rising as time to the power {p}: largest gap {100*max(abs(path(p, r, xs)/obs - 1)):.1f} percent")
# 4. clouds with a known law, drawn like Figure 1 and read as read_figures.py reads it (separate markers only)
def reread(sig, mu, a, b, n, seed):
    r = np.random.default_rng(seed); x, y = r.beta(a, b, n), np.exp(r.normal(mu, sig, n))
    fig = plt.figure(figsize=(9, 7.25), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_yscale("log"); ax.set_xlim(0, 1); ax.set_ylim(1e-2, 4e2); ax.axis("off")
    z = (x >= .5) + 2*(y >= 2)
    for k, (c, m, al_) in enumerate((("tab:green", "o", .6), ("tab:blue", "s", .4), ("tab:red", "x", .4), ("tab:purple", "^", .4))): ax.scatter(x[z == k], y[z == k], s=16, c=c, marker=m, alpha=al_)
    fig.canvas.draw(); im = np.asarray(fig.canvas.buffer_rgba())[..., :3].astype(int); plt.close(fig)
    m = (im.max(2) - im.min(2))/np.maximum(im.max(2), 1)*255 > 35; h = int(725 - (np.log10(2) + 2)/np.log10(4e4)*725); Y = []
    for sr, sc in ((slice(h+1, 725), slice(0, 450)), (slice(0, h), slice(0, 450)), (slice(h+1, 725), slice(451, 900)), (slice(0, h), slice(451, 900))):
        q = np.zeros(m.shape, bool); q[sr, sc] = m[sr, sc]; lab, k = ndimage.label(q, np.ones((3, 3)))
        ar = ndimage.sum(q, lab, range(1, k+1)); ce = ndimage.center_of_mass(q, lab, range(1, k+1)); t = np.median(ar[(ar > 15) & (ar < 80)])
        Y += [(-2 + (725 - c[0])*np.log10(4e4)/725)*np.log(10) for A, c in zip(ar, ce) if .75*t <= A <= 1.25*t]
    return len(Y), np.std(Y)
for sig in (1.5, 1.6):
    r = np.mean([reread(sig, -.3, 2, 4, 2000, s) for s in range(4)], axis=0); s = beta.cdf(.5, 2, 4)*norm.cdf((np.log(2) + .3)/sig)
    L.append(f"note  2,000 made-up tasks, spread of log c_H {sig}, verified share {s:.3f}: the reader keeps {r[0]:.0f} markers and finds a spread of {r[1]:.2f} (cloud B uses {P['logn_sigma']})")
open(f"{OUT}/second_check.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
