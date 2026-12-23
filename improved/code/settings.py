"""Settings of the three figures. Values the paper prints are typed with their place. The others are read from ONE named place
of a figure (out/figure_readings.tsv) and rounded to the roundest value within two pixels of that reading.
Run once before the figures are drawn: writes out/choices.tsv and out/settings.json."""
import csv, json, os
import numpy as np
from scipy.optimize import brentq
import model as M
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
R = {(r["figure"], r["curve"], r["x"]): r["value"] for r in csv.DictReader(open(f"{OUT}/figure_readings.tsv"), delimiter="\t")}
val = lambda f, c, x="": float(R[f, c, x])
def roundest(ok, guess):
    """the value with the fewest digits near the guess that passes the two-pixel test"""
    for digits in range(1, 7):
        v = round(guess, digits)
        if ok(v): return v
    return guess
PX2, PX3 = 3.2 / 508, 1 / 542                        # one pixel, Figures 2 and 3
S, log = {}, []
def put(name, v, why): S[name] = v; log.append((name, v, why))
# Figure 2
hi, lo = val("2", "dashed Tsim=0.05", "0.00"), val("2", "dashed Tsim=0.05", "1.00")
put("d", roundest(lambda d: abs(.05/d - lo) < 2*PX2, .05/lo), f"right end of the lowest dashed line reads {lo}: equals 0.05/d")
put("T_m0", roundest(lambda t: abs((t+.05)/S["d"] - hi) < 2*PX2, hi*S["d"] - .05), f"left end of the lowest dashed line reads {hi}: equals (T_m0 + 0.05)/d")
r = val("2", "fixed policy", "0.00"); put("S0", roundest(lambda v: abs(v-r) < 2*PX2, r), f"solid red curve at m_A = 0 reads {r}")
for n, c in (("m_step1", "first step mA"), ("m_step2", "second step mA")):
    r2 = val("2", c); put(n, roundest(lambda v: abs(v-r2) < 2*1.05/722, r2), f"dot on the figure reads {r2}")
r3 = val("2", "floor"); put("S_floor", roundest(lambda v: abs(v-r3) < 2*PX2, r3), f"dotted line reads {r3}")
end = val("2", "fixed policy", "1.00"); m = np.linspace(0, 1, 1001)
red = lambda v: M.experience_path(m, S["S0"], v, S["T_m0"], S["d"], lambda x: .05)[-1]
put("speed_m", roundest(lambda v: abs(red(v)-end) < 2*PX2, brentq(lambda v: red(v)-end, .02, .5)), f"solid red curve at m_A = 1 reads {end}; m_A rises linearly in time (our choice)")
# Figure 3
r4 = val("3", "dashed Tnm=0.1", "0.50"); put("eta", roundest(lambda e: abs(.1/(.1+.5*e) - r4) < 2*PX3, .1*(1/r4-1)/.5), f"low dashed line at a gap of 0.5 reads {r4}: equals 0.1/(0.1 + 0.5 eta)")
for n, c, px in (("gap0", "left end gap", 1/811), ("tau0", "left end tau", PX3), ("gap1", "right end gap", 1/811)):
    r5 = val("3", c); put(n, roundest(lambda v: abs(v-r5) < 2*px, r5), f"reads {r5}")
e3 = val("3", "right end tau (no response)"); g = np.linspace(S["gap0"], S["gap1"], 1001)
red3 = lambda v: M.alignment_path(g, S["tau0"], v, S["eta"], lambda x: .1)[-1]
put("speed_gap", roundest(lambda v: abs(red3(v)-e3) < 2*PX3, brentq(lambda v: red3(v)-e3, .02, 2)), f"solid red curve at its right end reads {e3}; the gap rises linearly in time (our choice)")
# Figure 1
r6 = val("1", "w (vertical dashed line)"); put("w", roundest(lambda v: abs(v-r6) < 2/900, r6), f"vertical dashed line reads {r6}")
r7 = val("1", "B (horizontal dashed line)"); put("B", roundest(lambda v: abs(np.log10(v/r7)) < 2*np.log10(4e4)/725, r7), f"horizontal dashed line reads {r7} (log scale)")
mk = list(csv.DictReader(open(f"{OUT}/fig1_markers.tsv"), delimiter="\t"))
x = np.array([float(k["c_A"]) for k in mk]); ly = np.log([float(k["c_H"]) for k in mk])
k = x.mean()*(1-x.mean())/x.var() - 1
put("beta_a", round(x.mean()*k, 1), f"cloud B: Beta law with the mean {x.mean():.3f} and variance {x.var():.4f} of {len(x)} separate markers")
put("beta_b", round((1-x.mean())*k, 1), "same")
put("logn_mu", round(ly.mean(), 1), "cloud B and A: mean of log c_H over the same markers"); put("logn_sigma", round(ly.std(), 1), "standard deviation of the same")
put("n_tasks", 200000, "ours; the paper does not state the number"); put("seed", 4773, "ours")
put("K_C_cloud_A", 1.0, "ours; the horizontal axis of Figure 1 ends at 1")
json.dump(S, open(f"{OUT}/settings.json", "w"), indent=1)
with open(f"{OUT}/choices.tsv", "w") as f:
    f.write("setting\tvalue\twhere it comes from\n"); [f.write(f"{a}\t{b}\t{c}\n") for a, b, c in log]
    for a, b, c in (("T_sim", "0.05, 0.2, 0.45", "printed, legend of Figure 2"), ("T_nm", "0.1, 0.5; step at a gap of 0.40", "printed, Figure 3 and its note"),
                    ("T_m(m_A)", "T_m0 (1 - m_A)", "printed, note of Figure 2"), ("c_A and c_H", "independent", "ours"),
                    ("cloud A", "i uniform on [0, 1], c_A = i/K_C", "equation (19)")): f.write(f"{a}\t{b}\t{c}\n")
if __name__ == "__main__": print(open(f"{OUT}/choices.tsv").read())
