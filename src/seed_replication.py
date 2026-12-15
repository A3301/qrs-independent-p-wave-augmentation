"""Seed replication: every configuration of the four original architectures trained at seeds 1 and 2.

1. Contrast per seed: augmented vs baseline (label "Stage 1" in the outputs), BUT PDB P-peak F1 (each lead, +-150 ms), paired
   source-record bootstrap (B = 10,000, stats.compare), Holm over the four architectures.
2. Seed-averaged contrast: mean over seeds of the F1 difference; the same source-record resample is applied to both
   seeds in each replicate, so the interval reflects patient sampling with the training seed averaged out. Holm over
   the architectures of each comparison.
3. Timing-coupled / dissociated P-wave sensitivity per seed (Equation (9) rule, results/mechanism_detail*).
4. Secondary endpoints per seed, mean and range across seeds.
Output: results/seed_replication.json, results/tables/seed_replication.md
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
ARCH4 = ["unet", "cnn_bilstm", "unet_kan", "deq"]
ARCH3 = ["cnn_bilstm", "unet_kan", "deq"]
NICE = {"unet": "U-Net", "cnn_bilstm": "CNN–BiLSTM", "unet_kan": "U-Net-KAN", "deq": "DEQ"}
CONFIGS = [("Stage 1", "", ARCH4), ("aug", "__s2dissoc", ARCH4), ("aug + QTDB (Plan C)", "__s3xdb", ARCH3),
           ("aug + multi-source (Plan D)", "__s4multi", ARCH3)]
SIX = ["P_on", "P_off", "QRS_on", "QRS_off", "T_on", "T_off"]
PART, PT = "butpdb_each_lead", "P_peak"
SEEDS = (1, 2)
# Study cohort: 48 BUT PDB segments with valid P references (segments 08 and 48 excluded), 43 source recordings
COH = json.loads((ROOT / "configs" / "butpdb_cohort48.json").read_text(encoding="utf-8"))
ELIG, ELIG_NO = set(COH["all"]), set(COH["no_overlap"])
EXCL_SEG = set(COH["excluded_segments"])


def pooled(name, part, keys):
    """Se/PPV/F1 of P peaks pooled over the cohort's source recordings (from the per-subject counts)."""
    subj = stats.load_records(name)[part]["subj"][PT]
    tp, fn, fp, _ = stats.subj_arrays(subj, sorted(keys))
    T, N, P = tp.sum(), fn.sum(), fp.sum()
    return {"Se": float(100 * T / (T + N)), "PPV": float(100 * T / (T + P)), "F1": float(stats.f1(T, N, P)), "refs": int(T + N)}


def compare48(name_a, name_b):
    """stats.compare restricted to the 43 cohort source recordings (same resampling as stats.compare)."""
    sa = stats.load_records(name_a)[PART]["subj"][PT]
    sb = stats.load_records(name_b)[PART]["subj"][PT]
    keys = sorted(ELIG)
    ta, na, pa, _ = stats.subj_arrays(sa, keys)
    tb, nb, pb, _ = stats.subj_arrays(sb, keys)
    fa, fb = stats.f1(ta.sum(), na.sum(), pa.sum()), stats.f1(tb.sum(), nb.sum(), pb.sum())
    idx = np.random.default_rng(0).integers(0, len(keys), (stats.B, len(keys)))
    d = stats.f1(ta[idx].sum(1), na[idx].sum(1), pa[idx].sum(1)) - stats.f1(tb[idx].sum(1), nb[idx].sum(1), pb[idx].sum(1))
    return {"A": name_a, "B": name_b, "F1_A": float(fa), "F1_B": float(fb), "diff": float(fa - fb),
            "diff_CI95": [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))],
            "p_boot": float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))), "n_subjects": len(keys)}


def nm(arch, tag, seed):
    return f"{arch}{tag}" + ("" if seed == 1 else f"__seed{seed}")


def jl(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def endpoints(name):
    out = {}
    j = jl(R / "final" / f"{name}.json")
    if j:
        b = pooled(name, PART, ELIG)
        out["BUT_F1"], out["BUT_Se"], out["BUT_PPV"], out["BUT_refs"] = b["F1"], b["Se"], b["PPV"], b["refs"]
        out["BUTno_F1"] = pooled(name, "butpdb_nooverlap_each_lead", ELIG_NO)["F1"]
        out["PW_F1"] = j["pwave_each_lead"][PT]["F1"]
        out["LUDB_mean6"] = float(np.mean([j["ludb_test"][q]["F1"] for q in SIX]))
        out["LUDB_Pon"] = j["ludb_test"]["P_on"]["F1"]
    x = jl(R / "final_extra" / f"{name}.json")
    if x:
        for db in ["zj", "isp"]:
            z = x[f"{db}_each_lead"]
            out[f"{db.upper()}_P"] = (z["P_on"]["F1"] + z["P_off"]["F1"]) / 2
            out[f"{db.upper()}_mean6"] = float(np.mean([z[q]["F1"] for q in SIX]))
    for db, d in [("BUT", "mechanism_detail"), ("PW", "mechanism_detail_pwave")]:
        f = R / d / f"{name}.pkl"
        if not f.exists():
            continue
        with open(f, "rb") as fh:
            rows = pickle.load(fh)
        if db == "BUT":
            rows = [r for r in rows if r["record"] not in EXCL_SEG]
        fo = np.concatenate([np.asarray(r["found"], bool) for r in rows])
        c = np.concatenate([np.asarray(r["coupled"], bool) for r in rows])
        is231 = np.concatenate([np.full(len(r["found"]), r["subject"].endswith(":231")) for r in rows])
        out[f"{db}_dis_found"], out[f"{db}_dis_n"] = int(fo[~c].sum()), int((~c).sum())
        out[f"{db}_coup_found"], out[f"{db}_coup_n"] = int(fo[c].sum()), int(c.sum())
        out[f"{db}_dis_Se"] = float(100 * fo[~c].mean())
        out[f"{db}_coup_Se"] = float(100 * fo[c].mean())
        out[f"{db}_dis231_Se"] = float(100 * fo[~c & is231].mean()) if (~c & is231).any() else None
        out[f"{db}_disother_Se"] = float(100 * fo[~c & ~is231].mean()) if (~c & ~is231).any() else None
    return out


def seed_avg_compare(arch, tag, seeds=SEEDS):
    """Mean over seeds of F1(variant) - F1(baseline); one source-record resample shared by all seeds."""
    recs = {s: (stats.load_records(nm(arch, tag, s))[PART]["subj"][PT],
                stats.load_records(nm(arch, "", s))[PART]["subj"][PT]) for s in seeds}
    keys = sorted(ELIG)
    idx = np.random.default_rng(0).integers(0, len(keys), (stats.B, len(keys)))
    d_obs, d_boot = [], []
    for s in seeds:
        ta, na, pa, _ = stats.subj_arrays(recs[s][0], keys)
        tb, nb, pb, _ = stats.subj_arrays(recs[s][1], keys)
        d_obs.append(float(stats.f1(ta.sum(), na.sum(), pa.sum()) - stats.f1(tb.sum(), nb.sum(), pb.sum())))
        d_boot.append(stats.f1(ta[idx].sum(1), na[idx].sum(1), pa[idx].sum(1))
                      - stats.f1(tb[idx].sum(1), nb[idx].sum(1), pb[idx].sum(1)))
    d = np.mean(d_boot, 0)
    return {"diff": float(np.mean(d_obs)), "diff_per_seed": d_obs,
            "CI95": [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))],
            "p_boot": float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))), "n_subjects": len(keys)}


def f(v, d=2):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{d}f}"


def mr(vals, d=2):
    if not vals or any(x is None for x in vals):
        return "–"
    return f"{np.mean(vals):.{d}f} ({min(vals):.{d}f}–{max(vals):.{d}f})"


def holm_into(tests):
    for t, h in zip(tests, stats.holm([t["p_boot"] for t in tests])):
        t["p_holm"] = h
    return tests


def main():
    res = {"endpoints": {}, "primary_per_seed": {}}
    for _, tag, archs in CONFIGS:
        for a in archs:
            for s in SEEDS:
                res["endpoints"][nm(a, tag, s)] = endpoints(nm(a, tag, s))
    for s in SEEDS:
        tests = holm_into([compare48(nm(a, "__s2dissoc", s), nm(a, "", s)) for a in ARCH4])
        res["primary_per_seed"][str(s)] = dict(zip(ARCH4, tests))
    res["primary_seed_avg"] = dict(zip(ARCH4, holm_into([seed_avg_compare(a, "__s2dissoc") for a in ARCH4])))
    for tag in ["__s3xdb", "__s4multi"]:
        res[f"seed_avg{tag}"] = dict(zip(ARCH3, holm_into([seed_avg_compare(a, tag) for a in ARCH3])))
    (R / "seed_replication.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    E = res["endpoints"]
    md = ["### Primary contrast per seed: BUT PDB P-peak F1, augmented vs Stage 1 (48 segments, 43 source recordings; "
          "each lead, ±150 ms; 10,000 paired source-record draws; Holm over 4)", "",
          "| Architecture | Seed | F1 Stage 1 → aug | ΔF1 [95% CI] | p (bootstrap) | p (Holm) | Se | PPV |",
          "|---|---|---|---|---|---|---|---|"]
    for a in ARCH4:
        for s in SEEDS:
            t = res["primary_per_seed"][str(s)][a]
            e1, e2 = E[nm(a, "", s)], E[nm(a, "__s2dissoc", s)]
            md.append(f"| {NICE[a]} | {s} | {f(t['F1_B'])} → {f(t['F1_A'])} | {t['diff']:+.2f} "
                      f"[{t['diff_CI95'][0]:+.2f}, {t['diff_CI95'][1]:+.2f}] | {f(t['p_boot'], 4)} | {f(t['p_holm'], 4)} | "
                      f"{f(e1['BUT_Se'], 1)} → {f(e2['BUT_Se'], 1)} | {f(e1['BUT_PPV'], 1)} → {f(e2['BUT_PPV'], 1)} |")
    md += ["", "### Seed-averaged contrasts (mean over seeds 1 and 2 of ΔF1; one source-record resample shared by both "
           "seeds; Holm over the architectures of each comparison)", "",
           "| Comparison | Architecture | ΔF1 seed 1 / seed 2 | mean ΔF1 [95% CI] | p (bootstrap) | p (Holm) |",
           "|---|---|---|---|---|---|"]
    for key, lab in [("primary_seed_avg", "aug vs Stage 1"), ("seed_avg__s3xdb", "Plan C vs Stage 1"),
                     ("seed_avg__s4multi", "Plan D vs Stage 1")]:
        for a, t in res[key].items():
            md.append(f"| {lab} | {NICE[a]} | {t['diff_per_seed'][0]:+.2f} / {t['diff_per_seed'][1]:+.2f} | {t['diff']:+.2f} "
                      f"[{t['CI95'][0]:+.2f}, {t['CI95'][1]:+.2f}] | {f(t['p_boot'], 4)} | {f(t['p_holm'], 4)} |")
    md += ["", "### Timing-stratified P-wave sensitivity, BUT PDB (each lead, ±150 ms): seed 1 / seed 2", "",
           "| Model | coupled Se % | dissociated found / n | dissociated Se % | record 231 Se % | other records Se % |",
           "|---|---|---|---|---|---|"]
    for lab, tag, archs in CONFIGS:
        for a in archs:
            v = [E[nm(a, tag, s)] for s in SEEDS]
            name = NICE[a] + ("" if not tag else " + " + lab)
            g = " | ".join(" / ".join(f(x.get(k), 1) for x in v) for k in ["BUT_coup_Se"])
            dis = " / ".join(f"{x.get('BUT_dis_found', '–')}/{x.get('BUT_dis_n', '–')}" for x in v)
            rest = " | ".join(" / ".join(f(x.get(k), 1) for x in v) for k in ["BUT_dis_Se", "BUT_dis231_Se", "BUT_disother_Se"])
            md.append(f"| {name} | {g} | {dis} | {rest} |")
    md += ["", "### Secondary endpoints, mean (range) over seeds 1 and 2 (F1 %, sensitivity %)", "",
           "| Model | BUT PDB P peak | BUT PDB no overlap | MIT-BIH P-wave | LUDB mean 6 points | Zhejiang P on/off | "
           "ISP P on/off | BUT PDB dissociated Se | MIT-BIH P-wave dissociated Se |",
           "|---|---|---|---|---|---|---|---|---|"]
    for lab, tag, archs in CONFIGS:
        for a in archs:
            v = [E[nm(a, tag, s)] for s in SEEDS]
            name = NICE[a] + ("" if not tag else " + " + lab)
            cells = [mr([x.get(k) for x in v], 1 if k.endswith("dis_Se") else 2)
                     for k in ["BUT_F1", "BUTno_F1", "PW_F1", "LUDB_mean6", "ZJ_P", "ISP_P", "BUT_dis_Se", "PW_dis_Se"]]
            md.append(f"| {name} | " + " | ".join(cells) + " |")
    (R / "tables" / "seed_replication.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
