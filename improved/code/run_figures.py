"""Draws the three figures and runs Proposition 1 on two clouds of simulated tasks. Reads out/settings.json only."""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import model as M
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
P = json.load(open(f"{OUT}/settings.json"))

def curves2(n=2001):
    m = np.linspace(0, 1, n); a = (P["S0"], P["speed_m"], P["T_m0"], P["d"])
    step = lambda x: .05 if x < P["m_step1"] - 1e-12 else (.2 if x < P["m_step2"] - 1e-12 else .45)
    d = {f"dashed Tsim={t}": M.S_star(P["T_m0"] * (1 - m), t, P["d"]) for t in (.05, .2, .45)}
    d["fixed policy"] = M.experience_path(m, *a, lambda x: .05); d["adaptive policy"] = M.experience_path(m, *a, step)
    return m, d
def curves3(n=1881):
    g = np.linspace(P["gap0"], P["gap1"], n); a = (P["tau0"], P["speed_gap"], P["eta"])
    d = {f"dashed Tnm={t}": M.tau_star(t, P["eta"], g) for t in (.1, .5)}
    d["no response"] = M.alignment_path(g, *a, lambda x: .1); d["always high"] = M.alignment_path(g, *a, lambda x: .5)
    d["adaptive"] = M.alignment_path(g, *a, lambda x: .1 if x < .40 - 1e-12 else .5)
    return g, d
def clouds():
    """cost to automate at K_C = 1 and feedback latency t_fb at S_nm = 1"""
    r = np.random.default_rng(P["seed"]); n = P["n_tasks"]
    t_fb = np.exp(r.normal(P["logn_mu"], P["logn_sigma"], n)) / P["w"]
    return {"A": (r.uniform(0, 1, n) / P["K_C_cloud_A"], t_fb), "B": (r.beta(P["beta_a"], P["beta_b"], n), t_fb)}
def at(cloud, K=1.0, S=1.0, w=None, B=None, lat=1.0):
    i, t = cloud; w = w or P["w"]; B = B or P["B"]
    return M.shares(M.cost_automate(i, K), M.cost_verify(t * lat, S, w), w, B)

if __name__ == "__main__":
    cl = clouds(); rows = []
    K, S = np.array([.25, .5, 1, 2, 4, 8, 100, 1e6]), np.array([4, 2, 1, .5, .25, .1, .01])
    for c in "AB":
        rows += [(c, "compute rises", k, 1.0, at(cl[c], K=k)) for k in K]
        rows += [(c, "experience falls", 1.0, s, at(cl[c], S=s)) for s in S]
        rows += [(c, "both", k, 1/k, at(cl[c], K=k, S=1/k)) for k in (1, 1.5, 2, 3, 4, 8)]
    with open(f"{OUT}/proposition1.tsv", "w") as f:
        f.write("cloud\texercise\tK_C\tS_nm\tm_A\tm_H\tgap\ts_v\n")
        for c, e, k, s, r in rows: f.write(f"{c}\t{e}\t{k:g}\t{s:.4g}\t" + "\t".join(f"{r[q]:.4f}" for q in ("m_A", "m_H", "gap", "s_v")) + "\n")
    for n, (x, d) in ((2, curves2()), (3, curves3())):
        np.savetxt(f"{OUT}/figure{n}.tsv", np.column_stack([x, *d.values()]), fmt="%.6f", delimiter="\t", header="x\t" + "\t".join(d), comments="")
    fig, ax = plt.subplots(2, 2, figsize=(13, 10))
    i, t = cl["B"]; h = M.cost_verify(t, 1, P["w"]); k = slice(0, 2000); q = at(cl["B"]); a = ax[0, 0]
    zone = (i >= P["w"]) + 2 * (h >= P["B"])
    for z, (col, mk, lab) in enumerate((("tab:green", "o", "safe industrial"), ("tab:blue", "s", "human manual"), ("tab:red", "x", "runaway risk"), ("tab:purple", "^", "pure tacit"))):
        w = zone[k] == z; a.scatter(i[k][w], h[k][w], s=9, c=col, marker=mk, alpha=.5, label=lab)
    a.set_yscale("log"); a.set_ylim(1e-2, 4e2); a.set_xlim(0, 1); a.axvline(P["w"], c="k", ls="--"); a.axhline(P["B"], c="k", ls="--"); a.legend(fontsize=7)
    a.set_title(f"Figure 1, cloud B (task law fitted to the published picture)\ns_v = {q['s_v']:.2f}", fontsize=9); a.set_xlabel("cost to automate"); a.set_ylabel("cost to verify")
    a = ax[0, 1]
    ks = np.geomspace(1, 8, 60)
    for c, ls in (("A", "-"), ("B", "--")):
        r = [at(cl[c], K=v, S=1/v) for v in ks]
        for q, col in (("m_A", "tab:red"), ("m_H", "tab:blue"), ("s_v", "tab:green")): a.plot(ks, [u[q] for u in r], ls, c=col, label=f"{q}, cloud {c}")
    a.set_title("Proposition 1: compute K_C rises, experience S_nm = 1/K_C falls", fontsize=9); a.set_xlabel("K_C"); a.legend(fontsize=7)
    for a, (x, d), t, xl in ((ax[1, 0], curves2(), "Figure 2: experience stock", "agent measurability m_A"), (ax[1, 1], curves3(), "Figure 3: alignment", "measurability gap")):
        for (lab, y), col in zip(d.items(), ("tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple") if "2" in t else ("lightcoral", "lightgreen", "tab:red", "tab:green", "tab:purple")):
            a.plot(x, y, "--" if "dashed" in lab else "-", c=col, label=lab.replace("dashed", "steady state,"))
        a.set_title(t, fontsize=9); a.set_xlabel(xl); a.set_ylim(0); a.legend(fontsize=7)
    ax[1, 0].axhline(P["S_floor"], c="r", ls=":")
    fig.tight_layout(); fig.savefig(f"{OUT}/figures.png", dpi=110)
