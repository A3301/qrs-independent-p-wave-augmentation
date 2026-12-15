# -*- coding: utf-8 -*-
"""Accessors for the seed-dependent numbers reported in the article, read from the analysis outputs.

Sources (results/):
  seed_replication.json  - baseline, QRS-independent augmentation, aug + QTDB and aug + RDB + Multi-Expert for the
                           four original architectures, both training seeds
  stage7.json            - five architectures incl. the Patch Transformer, synthetic ECG augmentation
                           (Jimenez-Perez et al 2024), seed-averaged contrasts on BUT PDB and Zhejiang, McNemar tests,
                           record 231 of BUT PDB by lead (per_lead_231)
Arm keys of TAG: s1 baseline, aug QRS-independent augmentation, synth synthetic ECG augmentation, combo both combined,
planC aug + QTDB, planD aug + RDB + Multi-Expert. Missing values are returned as a visible placeholder and listed in
MISSING.

Example (from the repository root):
    python -I -c "import sys; sys.path.insert(0, 'figures'); import numbers_from_results as N; print(N.contrast('A_aug_vs_stage1', 'unet_kan'))"
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]      # repository root
RES = ROOT / "results"
ARCH5 = ["unet", "cnn_bilstm", "transformer", "unet_kan", "deq"]
ARCH4 = ["unet", "cnn_bilstm", "unet_kan", "deq"]
ARCH4T = ["cnn_bilstm", "transformer", "unet_kan", "deq"]
ARCH3 = ["cnn_bilstm", "unet_kan", "deq"]
NICE = {"unet": "U-Net", "cnn_bilstm": "CNN–BiLSTM", "transformer": "Patch Transformer", "unet_kan": "U-Net-KAN",
        "deq": "DEQ"}
TAG = {"s1": "", "aug": "__s2dissoc", "synth": "__s7synth", "planC": "__s3xdb", "planD": "__s4multi",
       "combo": "__s8combo"}
MISSING = []


def _load(name):
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


SR = _load("seed_replication.json")
S7 = _load("stage7.json")


def nm(arch, arm, seed):
    return f"{arch}{TAG[arm]}" + ("" if seed == 1 else f"__seed{seed}")


def ep(arch, arm, seed):
    """Endpoint dict of one trained model (stage7 first, seed replication as fallback)."""
    k = nm(arch, arm, seed)
    for src in (S7, SR):
        if src and k in src.get("endpoints", {}) and src["endpoints"][k]:
            return src["endpoints"][k]
    return None


def val(arch, arm, seed, key):
    e = ep(arch, arm, seed)
    if e is None or e.get(key) is None:
        MISSING.append(f"{nm(arch, arm, seed)}:{key}")
        return None
    return e[key]


def contrast(key, arch, db="BUT"):
    """Seed-averaged contrast from stage7.json (BUT PDB 'contrasts' or 'zhejiang')."""
    src = None if S7 is None else (S7["contrasts"] if db == "BUT" else S7["zhejiang"])
    if not src or key not in src or arch not in src[key]:
        MISSING.append(f"contrast:{db}:{key}:{arch}")
        return None
    return src[key][arch]


SEEDS = ("seed1", "seed2")


def mcnemar(db, arch, which="mcnemar", seed=None):
    """Exact McNemar test per training seed on the same QRS-dissociated reference events.

    which = 'mcnemar' (QRS-independent vs synthetic) or 'mcnemar_combo' (combined vs synthetic); stage7.json holds
    S7[which][db][arch] = {"seed1": {A_only, B_only, p_exact, p_holm}, "seed2": {...}}, with Holm adjustment over the
    five architectures within each seed. seed=None returns both seeds (dict keyed 'seed1', 'seed2'); seed=1 or 2
    returns that seed's dict. None (and an entry in MISSING) when a value is missing."""
    t = None if S7 is None else S7.get(which, {}).get(db, {}).get(arch)
    if not t or any(s not in t or not t[s] for s in SEEDS):
        MISSING.append(f"{which}:{db}:{arch}")
        return None
    return t if seed is None else t[f"seed{seed}"]


LEADS = ("ch0", "ch1")                                  # first lead, second lead
PL_FIELDS = ("dis_found", "dis_n", "coup_found", "coup_n")


def per_lead(arch, arm, seed):
    """Record 231 of BUT PDB by lead (both segments pooled), from stage7.json S7["per_lead_231"][model name]:
    {"ch0": {dis_found, dis_n, coup_found, coup_n}, "ch1": {...}}; ch0 is the first lead, ch1 the second lead.
    None (and an entry in MISSING) when the entry or one of its fields is absent."""
    k = nm(arch, arm, seed)
    t = None if S7 is None else S7.get("per_lead_231", {}).get(k)
    if not t or any(ld not in t or t[ld].get(f) is None for ld in LEADS for f in PL_FIELDS):
        MISSING.append(f"per_lead_231:{k}")
        return None
    return t


def pl_val(arch, arm, seed, lead, field):
    """One count of per_lead(); None when missing."""
    t = per_lead(arch, arm, seed)
    return None if t is None else t[lead][field]


# ---------------------------------------------------------------- formatting
PH = "⟨?⟩"


def num(x, d=2, sign=False):
    if x is None:
        return PH
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace("-", "−")


def pfmt(p):
    if p is None:
        return PH
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}" if p < 0.1 else f"{p:.2f}"


def rng(vals, d=1, sign=False):
    vals = [v for v in vals]
    if any(v is None for v in vals) or not vals:
        return PH
    lo, hi = min(vals), max(vals)
    return f"{num(lo, d, sign)} to {num(hi, d, sign)}" if sign else f"{num(lo, d)}–{num(hi, d)}"


def irng(vals):
    """Range of integer counts ('66–77', or '80' when all equal); placeholder when a value is missing."""
    vals = list(vals)
    if not vals or any(v is None for v in vals):
        return PH
    lo, hi = int(min(vals)), int(max(vals))
    return f"{lo}" if lo == hi else f"{lo}–{hi}"


def ci(t, d=2):
    if t is None:
        return PH
    return f"{num(t['diff'], d, True)} [{num(t['CI95'][0], d, True)}, {num(t['CI95'][1], d, True)}]"


def mean_seeds(arch, arm, key):
    v = [val(arch, arm, s, key) for s in (1, 2)]
    return None if any(x is None for x in v) else sum(v) / 2


def max_holm(key, archs, db="BUT"):
    ts = [contrast(key, a, db) for a in archs]
    return None if any(t is None for t in ts) else max(t["p_holm"] for t in ts)


def diffs(key, archs, db="BUT"):
    ts = [contrast(key, a, db) for a in archs]
    return [None if t is None else t["diff"] for t in ts]
