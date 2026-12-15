"""Robustness of the timing-class results (resubmission analyses, 2026-12-15), from the stored P-peak detections of
src/p_detections.py; no network is run here.

For every model of the five architectures in the baseline, QRS-independent, synthetic and combined arms (two seeds):
  1. reference variants: 'published' = the reference P marks as released; 'merged' = marks of the same lead closer than
     100 ms merged into one mark at their mean position (two marks that close cannot be two atrial depolarisations;
     MIT-BIH record 119 repeats one mark 78 times). Timing classes are recomputed on each variant with the rule of
     equation (9) (coupling_analysis.coupled_mask);
  2. tolerances: +-150 ms (primary) and +-50 ms;
  3. dissociated counts: all, record 231, other recordings; per source recording; P waves of every class per record;
  4. seed-averaged difference in dissociated sensitivity between arms, with a paired source-recording bootstrap
     (10,000 draws over the recordings that hold dissociated P waves, one resample for both seeds) and Holm adjustment
     over the five architectures; also restricted to the recordings other than 231;
  5. exact McNemar test per training seed on the first lead only (every physical P wave counted once), Holm over the
     five architectures within each seed;
  6. pooled P-peak F1 at +-50 ms (each lead; BUT PDB 48-segment cohort and 39 segments without development-set overlap;
     MIT-BIH P-wave annotations), as in supplementary table S4.
Check: the published-variant +-150 ms counts must reproduce results/stage7.json exactly (assertion).
Output: results/dissociated_robustness.json
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data  # noqa: E402
import seed_replication as SR  # noqa: E402
import stats  # noqa: E402
from coupling_analysis import coupled_mask  # noqa: E402
from coupling_detail import pwave_samples  # noqa: E402
from metrics import Accumulator, match  # noqa: E402

R = SR.R
DET = R / "p_detections"
ARCH5 = ["unet", "cnn_bilstm", "transformer", "unet_kan", "deq"]
TAGS = {"s1": "", "aug": "__s2dissoc", "synth": "__s7synth", "combo": "__s8combo"}
SEEDS = (1, 2)
TOL = {150: int(round(150 * data.FS / 1000)), 50: int(round(50 * data.FS / 1000))}
DUP = int(round(0.100 * data.FS))
B = 10_000
CONTRASTS = [("combo", "s1"), ("combo", "synth"), ("aug", "s1"), ("aug", "synth"), ("combo", "aug")]


def nm(arch, arm, seed):
    return f"{arch}{TAGS[arm]}" + ("" if seed == 1 else f"__seed{seed}")


def merge(ref):
    """Merge runs of marks closer than DUP samples into one mark at their mean (sorted input)."""
    if len(ref) == 0:
        return ref, 0
    out, cur = [], [ref[0]]
    for t in ref[1:]:
        if t - cur[-1] < DUP:
            cur.append(t)
        else:
            out.append(cur)
            cur = [t]
    out.append(cur)
    return np.array([int(round(np.mean(c))) for c in out]), sum(len(c) - 1 for c in out if len(c) > 1)


def prepare(db):
    """Per lead: reference variants with timing classes; BUT PDB excludes the two segments without valid P marks
    from the timing analysis (they stay in the pooled F1, as in the main evaluation)."""
    samples = data.get("butpdb") if db == "BUT" else pwave_samples()
    first = {}
    out = []
    for s in samples:
        first.setdefault(s.record, s.lead)
        q = np.sort(s.points["QRS_ref"]).astype(int)
        raw = np.sort(s.points["P_peak"]).astype(int)
        mrg, n_merged = merge(raw)
        out.append({"record": s.record, "subject": s.subject, "lead": s.lead, "first": s.lead == first[s.record],
                    "span": s.span, "timing": not (db == "BUT" and s.record in SR.EXCL_SEG),
                    "is231": s.subject.endswith(":231"), "n_merged": n_merged,
                    "ref": {"published": raw, "merged": mrg},
                    "coupled": {"published": coupled_mask(raw, q), "merged": coupled_mask(mrg, q)}})
    return out


def load_det(name, db):
    f = DET / f"{name}__{'butpdb' if db == 'BUT' else 'pwave'}.pkl"
    if not f.exists():
        return None
    with open(f, "rb") as fh:
        return pickle.load(fh)


def flags(prep, det):
    """found[variant][tol] per lead (same semantics as coupling_detail: a reference value counts as found when it was
    matched, greedy one-to-one)."""
    out = []
    for p, d in zip(prep, det):
        assert p["record"] == d["record"] and p["lead"] == d["lead"]
        f = {}
        for v in ("published", "merged"):
            for t, tol in TOL.items():
                mref, _, _, _ = match(p["ref"][v], d["det"], tol)
                f[(v, t)] = np.isin(p["ref"][v], mref)
        out.append(f)
    return out


def counts(prep, fl, v, t, sel=lambda p: True):
    fo = [f[(v, t)] for p, f in zip(prep, fl) if p["timing"] and sel(p)]
    c = [p["coupled"][v] for p in prep if p["timing"] and sel(p)]
    fo, c = np.concatenate(fo), np.concatenate(c)
    return {"dis_found": int(fo[~c].sum()), "dis_n": int((~c).sum()), "coup_found": int(fo[c].sum()),
            "coup_n": int(c.sum())}


def per_subject(prep, fl, v, t, first_only=False):
    """{subject: [dissociated found, dissociated n, all found, all n]} over the timing cohort."""
    out = {}
    for p, f in zip(prep, fl):
        if not p["timing"] or (first_only and not p["first"]):
            continue
        fo, c = f[(v, t)], p["coupled"][v]
        x = out.setdefault(p["subject"], [0, 0, 0, 0])
        x[0] += int(fo[~c].sum())
        x[1] += int((~c).sum())
        x[2] += int(fo.sum())
        x[3] += int(len(fo))
    return out


def pooled_f1(prep, det, tol, keep):
    acc = Accumulator()
    for p, d in zip(prep, det):
        acc.add("P_peak", p["subject"], p["ref"]["published"], d["det"], tol, fp_windows=[p["span"]])
    subj = acc.c["P_peak"]["subj"]
    tp = sum(v["tp"] for k, v in subj.items() if keep(k))
    fn = sum(v["fn"] for k, v in subj.items() if keep(k))
    fp = sum(v["fp"] for k, v in subj.items() if keep(k))
    se, ppv = 100 * tp / (tp + fn), 100 * tp / (tp + fp)
    return {"Se": se, "PPV": ppv, "F1": 2 * se * ppv / (se + ppv)}


def boot_diff(subj_a, subj_b, keys):
    """Seed-averaged difference of pooled dissociated Se (A - B), paired source-recording bootstrap."""
    idx = np.random.default_rng(0).integers(0, len(keys), (B, len(keys)))
    d_obs, d_boot = [], []
    for s in SEEDS:
        fa = np.array([subj_a[s][k][0] for k in keys], float)
        fb = np.array([subj_b[s][k][0] for k in keys], float)
        n = np.array([subj_a[s][k][1] for k in keys], float)
        assert np.array_equal(n, [subj_b[s][k][1] for k in keys])
        d_obs.append(100 * (fa.sum() - fb.sum()) / n.sum())
        d_boot.append(100 * (fa[idx].sum(1) - fb[idx].sum(1)) / n[idx].sum(1))
    d = np.mean(d_boot, 0)
    return {"diff": float(np.mean(d_obs)), "diff_per_seed": [float(x) for x in d_obs],
            "CI95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
            "p_boot": float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))), "n_recordings": len(keys)}


def mcnemar_first(fl_a, fl_b, prep, v):
    a = np.concatenate([f[(v, 150)] for p, f in zip(prep, fl_a) if p["timing"] and p["first"]])
    b = np.concatenate([f[(v, 150)] for p, f in zip(prep, fl_b) if p["timing"] and p["first"]])
    c = np.concatenate([p["coupled"][v] for p in prep if p["timing"] and p["first"]])
    x, y = int((a & ~b & ~c).sum()), int((~a & b & ~c).sum())
    return {"A_only": x, "B_only": y, "n": int((~c).sum()),
            "p_exact": float(binomtest(x, x + y, 0.5).pvalue) if x + y else 1.0}


def main():
    s7 = json.loads((R / "stage7.json").read_text(encoding="utf-8"))["endpoints"]
    res = {"settings": {"dup_ms": 100, "tol_samples": TOL, "B": B}, "references": {}, "models": {}, "per_subject": {},
           "bootstrap": {}, "mcnemar_first_lead": {}, "f1_tol50": {}}
    FL = {}
    for db in ("BUT", "PW"):
        prep = prepare(db)
        tim = [p for p in prep if p["timing"]]
        res["references"][db] = {
            v: {"marks": int(sum(len(p["ref"][v]) for p in tim)),
                "dissociated": int(sum((~p["coupled"][v]).sum() for p in tim)),
                "dissociated_231": int(sum((~p["coupled"][v]).sum() for p in tim if p["is231"])),
                "dissociated_first_lead": int(sum((~p["coupled"][v]).sum() for p in tim if p["first"])),
                "dissociated_231_first_lead": int(sum((~p["coupled"][v]).sum() for p in tim
                                                      if p["first"] and p["is231"]))}
            for v in ("published", "merged")}
        res["references"][db]["merged_marks_removed"] = int(sum(p["n_merged"] for p in tim))
        res["references"][db]["merged_by_subject"] = {k: v for k, v in (
            (s, sum(p["n_merged"] for p in tim if p["subject"] == s)) for s in sorted({p["subject"] for p in tim}))
            if v}
        for a in ARCH5:
            for arm in TAGS:
                for s in SEEDS:
                    name = nm(a, arm, s)
                    det = load_det(name, db)
                    if det is None:
                        continue
                    fl = flags(prep, det)
                    FL[(db, name)] = (prep, fl)
                    m = res["models"].setdefault(name, {}).setdefault(db, {})
                    for v in ("published", "merged"):
                        for t in TOL:
                            k = f"{v}_{t}"
                            m[k] = {"all": counts(prep, fl, v, t), "r231": counts(prep, fl, v, t, lambda p: p["is231"]),
                                    "other": counts(prep, fl, v, t, lambda p: not p["is231"]),
                                    "first_lead": counts(prep, fl, v, t, lambda p: p["first"])}
                    # check against the archived endpoints (published marks, +-150 ms)
                    e, c = s7[name], m["published_150"]
                    assert c["all"]["dis_found"] == e[f"{db}_dis_found"] and c["all"]["dis_n"] == e[f"{db}_dis_n"], \
                        (name, db, c["all"], e[f"{db}_dis_found"])
                    assert abs(100 * c["r231"]["dis_found"] / c["r231"]["dis_n"] - e[f"{db}_dis231_Se"]) < 1e-9
                    res["per_subject"].setdefault(name, {})[db] = {
                        f"{v}_{t}": per_subject(prep, fl, v, t) for v in ("published", "merged") for t in TOL}
                    if s == 1 or db == "BUT":
                        keep = (lambda k: True) if db == "PW" else (lambda k: k in SR.ELIG)
                        f50 = {"each_lead": pooled_f1(prep, det, TOL[50], keep)}
                        f150 = pooled_f1(prep, det, TOL[150], keep)
                        if db == "BUT":
                            f50["no_overlap"] = pooled_f1(prep, det, TOL[50], lambda k: k in SR.ELIG_NO)
                            assert abs(f150["F1"] - e["BUT_F1"]) < 1e-6, (name, f150["F1"], e["BUT_F1"])
                        else:
                            assert abs(f150["F1"] - e["PW_F1"]) < 1e-6, (name, f150["F1"], e["PW_F1"])
                        res["f1_tol50"].setdefault(name, {})[db] = f50
    # bootstrap of the dissociated-sensitivity differences and first-lead McNemar tests
    for db in ("BUT", "PW"):
        for v in ("published", "merged"):
            for t in TOL:
                key = f"{v}_{t}"
                for sub in ("all", "other"):
                    for ta, tb in CONTRASTS:
                        fam = {}
                        for a in ARCH5:
                            try:
                                sa = {s: res["per_subject"][nm(a, ta, s)][db][key] for s in SEEDS}
                                sb = {s: res["per_subject"][nm(a, tb, s)][db][key] for s in SEEDS}
                            except KeyError:
                                continue
                            keys = sorted(k for k, x in sa[1].items() if x[1] > 0
                                          and (sub == "all" or not k.endswith(":231")))
                            fam[a] = boot_diff(sa, sb, keys)
                        if len(fam) == len(ARCH5):
                            for a, h in zip(fam, stats.holm([fam[a]["p_boot"] for a in fam])):
                                fam[a]["p_holm"] = h
                            res["bootstrap"].setdefault(db, {}).setdefault(key, {}).setdefault(sub, {})[
                                f"{ta}_vs_{tb}"] = fam
            for ta, tb in [("combo", "synth"), ("aug", "synth"), ("combo", "s1")]:
                for s in SEEDS:
                    fam = {}
                    for a in ARCH5:
                        ka, kb = (db, nm(a, ta, s)), (db, nm(a, tb, s))
                        if ka in FL and kb in FL:
                            fam[a] = mcnemar_first(FL[ka][1], FL[kb][1], FL[ka][0], v)
                    if len(fam) == len(ARCH5):
                        for a, h in zip(fam, stats.holm([fam[a]["p_exact"] for a in fam])):
                            fam[a]["p_holm"] = h
                        res["mcnemar_first_lead"].setdefault(db, {}).setdefault(v, {}).setdefault(
                            f"{ta}_vs_{tb}", {})[f"seed{s}"] = fam
    (R / "dissociated_robustness.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("models:", len(res["models"]), "references:", json.dumps(res["references"], indent=1))


if __name__ == "__main__":
    main()
