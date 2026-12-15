"""Reduce per-model record files to the parts that the deposited analyses read.

The complete files written by src/final_eval.py (results/final/<model>_records.pkl), src/p_tol_secondary.py
(results/final/<model>_tol50_records.pkl) and src/extra_eval.py (results/final_extra/<model>_records.pkl) also hold
best-lead, QTDB-best-lead and ISP parts and every fiducial point; together they exceed 700 MB. The deposited copies keep
the parts listed below with their values unchanged (same per-subject tp, fn, fp and error lists), so
src/seed_replication.py, src/stage7_analysis.py, src/aug_ablation.py, src/final_selection.py and
figures/make_figures.py give the same results on them as on the complete files.

Usage: python analysis/reduce_result_records.py <complete results folder> <output results folder> <model> [<model> ...]
(applies FINAL_BASIC and EXTRA_BASIC; the specifications for the component and selection models are listed below).
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

# part -> None (keep the part as it is) or tuple of fiducial points kept in part["subj"] (part["table"] is kept whole)
FINAL_BASIC = {"butpdb_each_lead": None, "butpdb_nooverlap_each_lead": None}
FINAL_ABLATION = {**FINAL_BASIC, "pwave_each_lead": None, "qtdb_each_lead": None, "ludb_test": None}  # aug_ablation.py
TOL50_SELECTION = {"butpdb_nooverlap_each_lead": None}                                                 # final_selection.py
EXTRA_BASIC = {"zj_each_lead": ("P_on", "P_off")}
EXTRA_SELECTION = {"zj_each_lead": ("P_on", "P_off"), "zj_each_lead_tol40": ("P_on", "P_off")}       # final_selection.py


def reduce(obj: dict, spec: dict) -> dict:
    out = {}
    for part, points in spec.items():
        if points is None:
            out[part] = obj[part]
        else:
            out[part] = {"table": obj[part]["table"], "subj": {q: obj[part]["subj"][q] for q in points}}
    return out


def reduce_file(src: Path, dst: Path, spec: dict) -> None:
    with open(src, "rb") as fh:
        obj = pickle.load(fh)
    red = reduce(obj, spec)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as fh:
        pickle.dump(red, fh, protocol=pickle.HIGHEST_PROTOCOL)
    with open(dst, "rb") as fh:                     # round trip: the kept parts are equal to the source parts
        back = pickle.load(fh)
    assert _equal(back, red)


def _equal(a, b) -> bool:
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    try:
        import numpy as np
        if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
            return bool(np.array_equal(np.asarray(a), np.asarray(b), equal_nan=True))
    except ImportError:
        pass
    return a == b or (a != a and b != b)


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    for m in sys.argv[3:]:
        reduce_file(src / "final" / f"{m}_records.pkl", dst / "final" / f"{m}_records.pkl", FINAL_BASIC)
        f = src / "final_extra" / f"{m}_records.pkl"
        if f.exists():
            reduce_file(f, dst / "final_extra" / f"{m}_records.pkl", EXTRA_BASIC)
