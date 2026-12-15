"""This study's P-wave results under the evaluation protocols of the published detectors (article table 7 and
supplementary table S14, rows of this study computed from the result files; training seed 1).

Blocks (Se, PPV, F1 in %; F1 from the pooled or mean Se and PPV):
  but1      BUT PDB, first lead, 48-segment cohort (configs/butpdb_cohort48.json), pooled
  but_each  BUT PDB, both leads, 48-segment cohort, pooled (equals the stored endpoint BUT_F1)
  pw12      MIT-BIH P-wave annotations, 12 records, first lead, pooled
  pw_each   MIT-BIH P-wave annotations, 12 records, both leads, pooled (equals the stored endpoint PW_F1)
  pw7       MIT-BIH P-wave annotations, 7 pathological records (106, 119, 207, 214, 222, 223, 231), first lead,
            Se and PPV computed per record and averaged (Marsanova et al 2019; Saclova et al 2022)
  r231      MIT-BIH record 231, first lead
  avb231    BUT PDB segments 01 and 13 (source recording 231), both leads, pooled
  avb107    BUT PDB segment 03 (source recording 107), both leads, pooled
  zj150     Zhejiang, mean Se and PPV over the six onset/offset points, +-150 ms
  zj40      the same at +-40 ms
Inputs: results/final/<model>_records.pkl, results/final_firstlead/<model>_records.pkl, results/final_extra/<model>.json.
Output: results/published_comparison/Protocol_Matched_This_Study.json
Usage:  python src/protocol_matched_comparison.py
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
ARCH5 = ["unet", "cnn_bilstm", "transformer", "unet_kan", "deq"]
MODELS = (["wavelet"] + ARCH5 + [f"{a}__s8combo" for a in ARCH5]
          + [f"{a}__s3xdb" for a in ["cnn_bilstm", "transformer", "unet_kan", "deq"]]
          + [f"{a}__s4multi" for a in ["cnn_bilstm", "unet_kan", "deq"]])
PATHO7 = {"106", "119", "207", "214", "222", "223", "231"}
SIX = ["P_on", "P_off", "QRS_on", "QRS_off", "T_on", "T_off"]
ELIG = set(json.loads((ROOT / "configs" / "butpdb_cohort48.json").read_text(encoding="utf-8"))["all"])


def _pk(path):
    with open(path, "rb") as fh:
        return pickle.load(fh)


def pool(subj, keep=lambda k: True):
    tp = sum(v["tp"] for k, v in subj.items() if keep(k))
    fn = sum(v["fn"] for k, v in subj.items() if keep(k))
    fp = sum(v["fp"] for k, v in subj.items() if keep(k))
    se = 100 * tp / (tp + fn)
    ppv = 100 * tp / (tp + fp) if tp + fp else 0.0
    return [se, ppv, 2 * se * ppv / (se + ppv) if se + ppv else 0.0]


def record_mean(subj, keep):
    se = [100 * v["tp"] / (v["tp"] + v["fn"]) for k, v in subj.items() if keep(k) and v["tp"] + v["fn"]]
    pp = [100 * v["tp"] / (v["tp"] + v["fp"]) for k, v in subj.items() if keep(k) and v["tp"] + v["fp"]]
    a, b = float(np.mean(se)), float(np.mean(pp))
    return [a, b, 2 * a * b / (a + b)]


def six(x):
    se = float(np.mean([x[q]["Se"] for q in SIX]))
    pp = float(np.mean([x[q]["PPV"] for q in SIX]))
    return [se, pp, 2 * se * pp / (se + pp)]


def blocks(name):
    fin = _pk(RES / "final" / f"{name}_records.pkl")
    fl = _pk(RES / "final_firstlead" / f"{name}_records.pkl")
    ext = json.loads((RES / "final_extra" / f"{name}.json").read_text(encoding="utf-8"))
    each = fin["butpdb_each_lead"]["subj"]["P_peak"]
    rec = lambda r: (lambda k: k.split(":")[-1] == r)  # noqa: E731
    out = {"but1": pool(fl["butpdb_tol150"]["subj"], lambda k: k in ELIG),
           "but_each": pool(each, lambda k: k in ELIG),
           "pw12": pool(fl["pwave_tol150"]["subj"]),
           "pw7": record_mean(fl["pwave_tol150"]["subj"], lambda k: k.split(":")[-1] in PATHO7),
           "r231": pool(fl["pwave_tol150"]["subj"], rec("231")),
           "avb231": pool(each, rec("231")),
           "avb107": pool(each, rec("107")),
           "zj150": six(ext["zj_each_lead"]),
           "zj40": six(ext["zj_each_lead_tol40"])}
    if "pwave_each_lead" in fin:
        out["pw_each"] = pool(fin["pwave_each_lead"]["subj"]["P_peak"])
    return out


def main():
    s7 = json.loads((RES / "stage7.json").read_text(encoding="utf-8"))["endpoints"]
    res = {}
    for m in MODELS:
        res[m] = blocks(m)
        if s7.get(m, {}).get("BUT_F1") is not None:      # pooled both-lead F1 equals the stored endpoints
            assert abs(res[m]["but_each"][2] - s7[m]["BUT_F1"]) < 1e-6, m
            if "pw_each" in res[m]:
                assert abs(res[m]["pw_each"][2] - s7[m]["PW_F1"]) < 1e-6, m
    out = RES / "published_comparison" / "Protocol_Matched_This_Study.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("written", out, len(res), "models")


if __name__ == "__main__":
    main()
