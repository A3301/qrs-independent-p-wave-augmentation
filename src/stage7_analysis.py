"""Main analysis: five architectures, QRS-independent augmentation versus the synthetic-ECG augmentation of
Jimenez-Perez et al. (2024), and the Patch Transformer with and without augmentation.

Contrasts (two training seeds, seed-averaged as in seed_replication.py; 10,000 paired source-record draws on the
48-segment BUT PDB cohort; Holm over the five architectures of each comparison). The baseline arm is labelled
"Stage 1" in the outputs, aug + QTDB "Plan C" and aug + RDB + Multi-Expert "Plan D" (see README.md):
  A. QRS-independent augmentation vs baseline
  B. synthetic augmentation (Ref. 12) vs baseline
  C. QRS-independent augmentation vs synthetic augmentation (head-to-head)
  D. augmentation + QTDB vs baseline (Transformer added to CNN-BiLSTM, U-Net-KAN and DEQ)
  E. augmentation + RDB + Multi-Expert vs baseline (three architectures)
  F-H. combined synthetic + QRS-independent augmentation (tag s8combo) vs baseline, vs synthetic
       augmentation and vs QRS-independent augmentation
Timing-dissociated P waves (Equation (9) rule): detected / total per model and seed on BUT PDB (record 231 and the
other recordings) and on the 30-min MIT-BIH P-wave annotation of the same patient; paired exact McNemar test of
augmentation (and the combined arm) vs synthetic on the same reference events, per training seed, Holm over
architectures within each seed.
Record 231 by lead (first and second lead): dissociated and coupled P waves found, per model (per_lead_231).
Output: results/stage7.json, results/tables/stage7.md
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seed_replication as SR  # noqa: E402
import stats  # noqa: E402

R = SR.R
ARCH5 = ["unet", "cnn_bilstm", "unet_kan", "deq", "transformer"]
ARCH4T = ["cnn_bilstm", "unet_kan", "deq", "transformer"]
NICE = dict(SR.NICE, transformer="Patch Transformer")
CONF = [("Stage 1", "", ARCH5), ("QRS-independent aug", "__s2dissoc", ARCH5),
        ("synthetic aug (Ref. 12)", "__s7synth", ARCH5), ("synthetic + QRS-independent aug", "__s8combo", ARCH5),
        ("aug + QTDB", "__s3xdb", ARCH4T)]
SEEDS = (1, 2)
nm = SR.nm


def seed_avg(arch, tag_a, tag_b):
    """Mean over seeds of F1(A) - F1(B) on the BUT PDB cohort; one source-record resample shared by all seeds."""
    keys = sorted(SR.ELIG)
    idx = np.random.default_rng(0).integers(0, len(keys), (stats.B, len(keys)))
    d_obs, d_boot = [], []
    for s in SEEDS:
        ra = stats.load_records(nm(arch, tag_a, s))[SR.PART]["subj"][SR.PT]
        rb = stats.load_records(nm(arch, tag_b, s))[SR.PART]["subj"][SR.PT]
        ta, na, pa, _ = stats.subj_arrays(ra, keys)
        tb, nb, pb, _ = stats.subj_arrays(rb, keys)
        d_obs.append(float(stats.f1(ta.sum(), na.sum(), pa.sum()) - stats.f1(tb.sum(), nb.sum(), pb.sum())))
        d_boot.append(stats.f1(ta[idx].sum(1), na[idx].sum(1), pa[idx].sum(1))
                      - stats.f1(tb[idx].sum(1), nb[idx].sum(1), pb[idx].sum(1)))
    d = np.mean(d_boot, 0)
    return {"diff": float(np.mean(d_obs)), "diff_per_seed": d_obs,
            "CI95": [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))],
            "p_boot": float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean())))}


def zj_rec(name):
    with open(R / "final_extra" / f"{name}_records.pkl", "rb") as fh:
        return pickle.load(fh)["zj_each_lead"]["subj"]


def zj_seed_avg(arch, tag_a, tag_b):
    """Zhejiang mean(P_on, P_off) F1 difference, seed-averaged; one subject resample shared by seeds and points."""
    recs = {s: (zj_rec(nm(arch, tag_a, s)), zj_rec(nm(arch, tag_b, s))) for s in SEEDS}
    keys = sorted(set(recs[1][0]["P_on"]) | set(recs[1][1]["P_on"]))
    idx = np.random.default_rng(0).integers(0, len(keys), (stats.B, len(keys)))
    d_obs, d_boot = [], []
    for s in SEEDS:
        po, pb = [], []
        for side in (0, 1):
            pt, bt = [], []
            for q in ("P_on", "P_off"):
                t, n, p, _ = stats.subj_arrays(recs[s][side][q], keys)
                pt.append(stats.f1(t.sum(), n.sum(), p.sum()))
                bt.append(stats.f1(t[idx].sum(1), n[idx].sum(1), p[idx].sum(1)))
            po.append(float(np.mean(pt)))
            pb.append(np.mean(bt, 0))
        d_obs.append(po[0] - po[1])
        d_boot.append(pb[0] - pb[1])
    d = np.mean(d_boot, 0)
    return {"diff": float(np.mean(d_obs)), "diff_per_seed": d_obs, "n_subjects": len(keys),
            "CI95": [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))],
            "p_boot": float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean())))}


def events(name, db):
    """found flags of the timing-dissociated reference P waves, in a fixed reference order."""
    d = "mechanism_detail" if db == "BUT" else "mechanism_detail_pwave"
    with open(R / d / f"{name}.pkl", "rb") as fh:
        rows = pickle.load(fh)
    if db == "BUT":
        rows = [r for r in rows if r["record"] not in SR.EXCL_SEG]
    fo = np.concatenate([np.asarray(r["found"], bool) for r in rows])
    c = np.concatenate([np.asarray(r["coupled"], bool) for r in rows])
    s231 = np.concatenate([np.full(len(r["found"]), r["subject"].endswith(":231")) for r in rows])
    return fo, c, s231


def mcnemar(arch, tag_a, tag_b, db, seed):
    """Exact McNemar on the dissociated events of one training seed (A_only: found by A only)."""
    fa, ca, _ = events(nm(arch, tag_a, seed), db)
    fb, cb, _ = events(nm(arch, tag_b, seed), db)
    assert np.array_equal(ca, cb)
    dis = ~ca
    b = int((fa & ~fb & dis).sum())
    c_ = int((~fa & fb & dis).sum())
    p = binomtest(b, b + c_, 0.5).pvalue if b + c_ > 0 else 1.0
    return {"A_only": b, "B_only": c_, "p_exact": float(p)}


def mcnemar_family(tag_a, tag_b, db):
    """Per-seed exact McNemar for the five architectures, Holm-adjusted over architectures within each seed."""
    out = {a: {} for a in ARCH5}
    for s in SEEDS:
        tests = [mcnemar(a, tag_a, tag_b, db, s) for a in ARCH5]
        for a, t, h in zip(ARCH5, tests, stats.holm([t["p_exact"] for t in tests])):
            t["p_holm"] = h
            out[a][f"seed{s}"] = t
    return out


def per_lead_231(name):
    """Record 231 of BUT PDB by lead (ch0 = first lead, ch1 = second lead): found / total for QRS-dissociated and
    QRS-coupled reference P waves, both segments pooled."""
    with open(R / "mechanism_detail" / f"{name}.pkl", "rb") as fh:
        rows = [r for r in pickle.load(fh) if r["subject"].endswith(":231") and r["record"] not in SR.EXCL_SEG]
    out = {}
    for lead in sorted({r["lead"] for r in rows}):
        rr = [r for r in rows if r["lead"] == lead]
        fo = np.concatenate([np.asarray(r["found"], bool) for r in rr])
        c = np.concatenate([np.asarray(r["coupled"], bool) for r in rr])
        out[lead] = {"dis_found": int((fo & ~c).sum()), "dis_n": int((~c).sum()),
                     "coup_found": int((fo & c).sum()), "coup_n": int(c.sum())}
    return out


def f(v, d=2):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{d}f}"


def main():
    res = {"endpoints": {}, "contrasts": {}, "mcnemar": {}}
    res["endpoints"]["wavelet"] = SR.endpoints("wavelet")
    for a in ARCH4T[:3]:
        for s in SEEDS:
            res["endpoints"][nm(a, "__s4multi", s)] = SR.endpoints(nm(a, "__s4multi", s))
    for _, tag, archs in CONF:
        for a in archs:
            for s in SEEDS:
                res["endpoints"][nm(a, tag, s)] = SR.endpoints(nm(a, tag, s))
    for key, ta, tb, archs in [("A_aug_vs_stage1", "__s2dissoc", "", ARCH5),
                               ("B_synth_vs_stage1", "__s7synth", "", ARCH5),
                               ("C_aug_vs_synth", "__s2dissoc", "__s7synth", ARCH5),
                               ("F_combo_vs_stage1", "__s8combo", "", ARCH5),
                               ("G_combo_vs_synth", "__s8combo", "__s7synth", ARCH5),
                               ("H_combo_vs_aug", "__s8combo", "__s2dissoc", ARCH5),
                               ("D_planC_vs_stage1", "__s3xdb", "", ARCH4T)]:
        res["contrasts"][key] = dict(zip(archs, SR.holm_into([seed_avg(a, ta, tb) for a in archs])))
    res["zhejiang"] = {}
    for key, ta, tb, archs in [("A_aug_vs_stage1", "__s2dissoc", "", ARCH5),
                               ("B_synth_vs_stage1", "__s7synth", "", ARCH5),
                               ("C_aug_vs_synth", "__s2dissoc", "__s7synth", ARCH5),
                               ("D_planC_vs_stage1", "__s3xdb", "", ARCH4T),
                               ("F_combo_vs_stage1", "__s8combo", "", ARCH5),
                               ("G_combo_vs_synth", "__s8combo", "__s7synth", ARCH5),
                               ("H_combo_vs_aug", "__s8combo", "__s2dissoc", ARCH5),
                               ("E_planD_vs_stage1", "__s4multi", "", ARCH4T[:3])]:
        res["zhejiang"][key] = dict(zip(archs, SR.holm_into([zj_seed_avg(a, ta, tb) for a in archs])))
    res["contrasts"]["E_planD_vs_stage1"] = dict(zip(ARCH4T[:3], SR.holm_into(
        [seed_avg(a, "__s4multi", "") for a in ARCH4T[:3]])))
    res["mcnemar_combo"] = {}
    for db in ["BUT", "PW"]:   # aug vs synthetic, and combined vs synthetic, on the same dissociated events
        res["mcnemar"][db] = mcnemar_family("__s2dissoc", "__s7synth", db)
        res["mcnemar_combo"][db] = mcnemar_family("__s8combo", "__s7synth", db)
    res["per_lead_231"] = {nm(a, tag, s): per_lead_231(nm(a, tag, s))
                           for _, tag, archs in CONF[:4] for a in archs for s in SEEDS}
    (R / "stage7.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    E = res["endpoints"]
    md = ["### Seed-averaged BUT PDB P-peak F1 contrasts (48 segments, 43 source recordings; each lead, ±150 ms; "
          "10,000 paired source-record draws; Holm within each comparison)", "",
          "| Comparison | Architecture | ΔF1 seed 1 / seed 2 | mean ΔF1 [95% CI] | p (bootstrap) | p (Holm) |",
          "|---|---|---|---|---|---|"]
    labs = {"A_aug_vs_stage1": "QRS-independent aug vs Stage 1", "B_synth_vs_stage1": "Synthetic aug vs Stage 1",
            "C_aug_vs_synth": "QRS-independent aug vs synthetic aug", "D_planC_vs_stage1": "Aug + QTDB vs Stage 1",
            "E_planD_vs_stage1": "Aug + RDB + Multi-Expert vs Stage 1",
            "F_combo_vs_stage1": "Synthetic + QRS-independent aug vs Stage 1",
            "G_combo_vs_synth": "Synthetic + QRS-independent aug vs synthetic aug",
            "H_combo_vs_aug": "Synthetic + QRS-independent aug vs QRS-independent aug"}
    for key, lab in labs.items():
        for a, t in res["contrasts"][key].items():
            md.append(f"| {lab} | {NICE[a]} | {t['diff_per_seed'][0]:+.2f} / {t['diff_per_seed'][1]:+.2f} | "
                      f"{t['diff']:+.2f} [{t['CI95'][0]:+.2f}, {t['CI95'][1]:+.2f}] | {f(t['p_boot'], 4)} | "
                      f"{f(t['p_holm'], 4)} |")
    md += ["", "### Seed-averaged Zhejiang mean(P onset, P offset) F1 contrasts (each lead, ±150 ms; 334 subjects; "
           "10,000 paired subject draws; Holm within each comparison)", "",
           "| Comparison | Architecture | ΔF1 seed 1 / seed 2 | mean ΔF1 [95% CI] | p (bootstrap) | p (Holm) |",
           "|---|---|---|---|---|---|"]
    for key, lab in labs.items():
        for a, t in res["zhejiang"][key].items():
            md.append(f"| {lab} | {NICE[a]} | {t['diff_per_seed'][0]:+.2f} / {t['diff_per_seed'][1]:+.2f} | "
                      f"{t['diff']:+.2f} [{t['CI95'][0]:+.2f}, {t['CI95'][1]:+.2f}] | {f(t['p_boot'], 4)} | "
                      f"{f(t['p_holm'], 4)} |")
    md += ["", "### Timing-dissociated P waves detected (seed 1 / seed 2)", "",
           "| Model | BUT PDB all dissociated | record 231 Se % | other records Se % | MIT-BIH P-wave 231 (30 min) found / n |"
           " coupled Se % (BUT PDB) |", "|---|---|---|---|---|---|"]
    for lab, tag, archs in CONF:
        for a in archs:
            v = [E[nm(a, tag, s)] for s in SEEDS]
            md.append(f"| {NICE[a]} {'' if not tag else '+ ' + lab} | "
                      + " / ".join(f"{x.get('BUT_dis_found', '–')}/{x.get('BUT_dis_n', '–')}" for x in v) + " | "
                      + " / ".join(f(x.get("BUT_dis231_Se"), 1) for x in v) + " | "
                      + " / ".join(f(x.get("BUT_disother_Se"), 1) for x in v) + " | "
                      + " / ".join(f"{x.get('PW_dis_found', '–')}/{x.get('PW_dis_n', '–')}" for x in v) + " | "
                      + " / ".join(f(x.get("BUT_coup_Se"), 1) for x in v) + " |")
    for key, lab in [("mcnemar", "QRS-independent aug"), ("mcnemar_combo", "synthetic + QRS-independent aug")]:
        md += ["", f"### Paired exact McNemar per training seed, dissociated events: {lab} vs synthetic aug "
               "(Holm over architectures within each seed)", "",
               "| Architecture | Seed | BUT PDB: A only / synth only | p (Holm) | MIT-BIH P-wave: A only / synth only "
               "| p (Holm) |", "|---|---|---|---|---|---|"]
        for a in ARCH5:
            for s in SEEDS:
                bt, pw = res[key]["BUT"][a][f"seed{s}"], res[key]["PW"][a][f"seed{s}"]
                md.append(f"| {NICE[a]} | {s} | {bt['A_only']} / {bt['B_only']} | {f(bt['p_holm'], 4)} | "
                          f"{pw['A_only']} / {pw['B_only']} | {f(pw['p_holm'], 4)} |")
    md += ["", "### Secondary endpoints, mean (range) over seeds 1 and 2", "",
           "| Model | BUT PDB P peak F1 | BUT PDB no overlap F1 | MIT-BIH P-wave F1 | LUDB mean 6 | Zhejiang P on/off |"
           " Zhejiang mean 6 | ISP P on/off |", "|---|---|---|---|---|---|---|---|"]
    for lab, tag, archs in CONF:
        for a in archs:
            v = [E[nm(a, tag, s)] for s in SEEDS]
            cells = [SR.mr([x.get(k) for x in v]) for k in
                     ["BUT_F1", "BUTno_F1", "PW_F1", "LUDB_mean6", "ZJ_P", "ZJ_mean6", "ISP_P"]]
            md.append(f"| {NICE[a]} {'' if not tag else '+ ' + lab} | " + " | ".join(cells) + " |")
    (R / "tables" / "stage7.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
