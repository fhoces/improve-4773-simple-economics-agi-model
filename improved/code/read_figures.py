"""Read the authors' curves and markers off the PNG figures of the arXiv source, by colour. No model code here.
Usage: python3 read_figures.py <folder with the three PNG files> <output folder>"""
import sys, os, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage
src, out = sys.argv[1], sys.argv[2]
rows = []
def img(n): return np.array(Image.open(os.path.join(src, n)).convert("RGB")).astype(int)
def curve(a, rgbs, col, y0, y1, tol=40):
    """centre (row) of the coloured pixels nearest one another in one pixel column, or None"""
    best = np.min([np.abs(a[y0:y1, col] - np.array(c)).max(1) for c in rgbs], axis=0)
    r = np.where(best < tol)[0]
    if len(r) == 0: return None
    runs = np.split(r, np.where(np.diff(r) > 1)[0] + 1)         # keep the longest unbroken run of pixels
    run = max(runs, key=len)
    if len(run) > 12 or sum(len(q) == len(run) for q in runs) > 1: return "split"
    return y0 + run.mean()

# ---------- Figure 2: x 0 at column 58, right edge 1.05 at column 780; y 0 at row 538, top edge 3.2 at row 30
a = img("fig2_verification_trap_v3.png")
X2 = lambda x: 58 + x * (780 - 58) / 1.05
Y2 = lambda r: (538 - r) * 3.2 / (538 - 30)
C = {"blue": (31,119,180), "orange": (255,127,14), "green": (44,160,44), "red": (214,39,40), "purple": (148,103,189)}
def scan(a, fig, name, rgbs, xs, X, Y, y0, y1, half=6, tol=40):
    for x in xs:
        c0 = X(x); got = []
        for c in range(int(round(c0)) - half, int(round(c0)) + half + 1):      # neighbours: dashed lines have holes
            if 0 <= c < a.shape[1]:
                r = curve(a, rgbs, c, y0, y1, tol)
                if r not in (None, "split"): got.append((c, r))
        if got:
            med = np.median([g[1] for g in got]); got = [g for g in got if abs(g[1] - med) < 9]
        if len(got) >= 4 and min(g[0] for g in got) <= c0 + 2 and max(g[0] for g in got) >= c0 - 2:
            p = np.polyfit([g[0] - c0 for g in got], [g[1] for g in got], 1); v = f"{Y(p[1]):.4f}"
        else: v = "not readable"
        rows.append((fig, name, f"{x:.2f}", v))
g = np.arange(0, 1.0001, .05)
a[38:152, 555:775] = 255                                    # the legend
for n, t in (("blue", "Tsim=0.05"), ("orange", "Tsim=0.2"), ("green", "Tsim=0.45")):
    scan(a, "2", "dashed " + t, [C[n]], g, X2, Y2, 32, 537)
scan(a, "2", "fixed policy", [C["red"], C["purple"]], g[g < .36], X2, Y2, 150, 436)     # red and purple lie on one another
scan(a, "2", "fixed policy", [C["red"]], g[(g > .39) & (g < .93)], X2, Y2, 150, 537)
scan(a, "2", "fixed policy", [C["red"]], g[g > .93], X2, Y2, 447, 537)     # below the dotted floor line
scan(a, "2", "adaptive policy", [C["purple"]], g[g > .42], X2, Y2, 150, 436)
# the dots where the policy steps up: filled circles on the curves
for n, lab in (("blue", "first step"), ("orange", "second step")):
    m = np.abs(a - np.array(C[n])).max(2) < 10
    m[:, :300] = 0; m[:, 440:] = 0; m[:270] = 0; m[310:] = 0
    m = ndimage.binary_opening(m, np.ones((5, 5)))
    r, c = np.where(m)
    rows += [("2", lab + " mA", "", f"{(c.mean()-58)*1.05/722:.4f}"), ("2", lab + " Snm", "", f"{Y2(r.mean()):.4f}")]
m = (np.abs(a[:, 560:740] - np.array([211, 47, 47])).max(2) < 60).sum(1)
rr = [r for r in range(436, 450) if m[r] > 40]; rows.append(("2", "floor", "", f"{Y2(np.mean(rr)):.4f}" if rr else "not readable"))

# ---------- Figure 3: x 0 at column 59, 1 at 870; y 1 at row 44, 0 at row 586
a = img("fig3_alignment_race_fig_v3.png")
X3 = lambda x: 59 + 811 * x
Y3 = lambda r: (586 - r) / 542
g = np.r_[np.arange(.05, .96, .05), .98]
a[50:169, 510:865] = 255                                    # the legend
scan(a, "3", "dashed Tnm=0.1", [(232,136,137)], g, X3, Y3, 60, 585, tol=8)
scan(a, "3", "dashed Tnm=0.5", [(139,202,139)], g, X3, Y3, 50, 585, tol=8)
scan(a, "3", "no response", [C["red"]], g[g > .41], X3, Y3, 170, 585)
scan(a, "3", "no response", [C["red"], C["purple"]], g[g < .36], X3, Y3, 50, 170)    # purple is drawn over red until the step
scan(a, "3", "adaptive", [C["purple"]], g[(g > .19) & (g < .36)], X3, Y3, 50, 170)
scan(a, "3", "always high", [C["green"]], g[g > .12], X3, Y3, 50, 585)
scan(a, "3", "adaptive", [C["purple"]], g[g > .43], X3, Y3, 170, 585)
m = np.abs(a - np.array(C["purple"])).max(2) < 25
cc = [c for c in range(80, 200) if m[60:90, c].any()]; c0 = min(cc)
rows += [("3", "left end gap", "", f"{(c0+1.7-59)/811:.4f}"), ("3", "left end tau", "", f"{Y3(60+np.where(m[60:90, c0+3])[0].mean()):.4f}")]
m = np.abs(a - np.array(C["red"])).max(2) < 25
c1 = max(c for c in range(700, 885) if m[300:500, c].any())
rows += [("3", "right end gap", "", f"{(c1-1.7-59)/811:.4f}"), ("3", "right end tau (no response)", "", f"{Y3(300+np.where(m[300:500, c1-3])[0].mean()):.4f}")]

# ---------- Figure 1: x 0 at column 70, 1 at 970; y log scale, 1e-2 at row 735, 4e2 at row 10
a = img("fig1_static_regime_map_v3.png")
Xr = lambda c: (c - 70) / 900
Yr = lambda r: 10 ** (-2 + (735 - r) * np.log10(4e4) / 725)
dark = (a.max(2) < 70)
col = max(range(480, 560), key=lambda c: dark[:, c].sum()); row = max(range(340, 400), key=lambda r: dark[r].sum())
rows += [("1", "w (vertical dashed line)", "", f"{Xr(col):.4f}"), ("1", "B (horizontal dashed line)", "", f"{Yr(row):.4f}")]
mk = []
hsv = np.array(Image.open(os.path.join(src, "fig1_static_regime_map_v3.png")).convert("RGB").convert("HSV")).astype(int)
sat = hsv[..., 1] > 35
zones = {"green": (slice(row+1, 735), slice(71, col)), "red": (slice(11, row), slice(71, col)),
         "blue": (slice(row+1, 735), slice(col+1, 970)), "purple": (slice(11, row), slice(col+1, 970))}
labels = {"green": (445, 490, 229, 361), "red": (212, 257, 189, 401), "blue": (445, 490, 663, 827), "purple": (221, 249, 660, 830)}
for z, (sr, sc) in zones.items():
    m = np.zeros(sat.shape, bool); m[sr, sc] = sat[sr, sc]
    y0, y1, x0, x1 = labels[z]; m[y0:y1, x0:x1] = 0           # the boxed zone name
    lab, n = ndimage.label(m, np.ones((3, 3)))
    area = ndimage.sum(m, lab, range(1, n + 1)); cen = ndimage.center_of_mass(m, lab, range(1, n + 1))
    typ = np.median(area[(area > 15) & (area < 80)])
    rows.append(("1", f"coloured pixels {z}", "", str(int(m.sum())))); rows.append(("1", f"pixels of one marker {z}", "", f"{typ:.0f}"))
    for ar, (r, c) in zip(area, cen):
        if .75 * typ <= ar <= 1.25 * typ: mk.append((z, f"{Xr(c):.4f}", f"{Yr(r):.5f}"))
os.makedirs(out, exist_ok=True)
def save(n, head, rs):
    s = "\t".join(head) + "\n" + "".join("\t".join(r) + "\n" for r in rs)
    open(os.path.join(out, n), "w").write(s); return hashlib.sha256(s.encode()).hexdigest() + "  " + n + "\n"
h = save("figure_readings.tsv", ["figure", "curve", "x", "value"], rows) + save("fig1_markers.tsv", ["zone", "c_A", "c_H"], mk)
open(os.path.join(out, "readings.sha256"), "w").write(h); print(h)
