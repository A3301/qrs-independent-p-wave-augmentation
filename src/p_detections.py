"""P-peak detections of every evaluated model on BUT PDB and on the MIT-BIH P-wave annotations, stored per lead.

The detections are the same as in coupling_detail.py (five-fold ensemble, averaged probabilities, mask_to_points) and
allow the timing-class analyses to be repeated at any matching tolerance and with merged reference marks
(dissociated_robustness.py), without running the networks again.
Output: results/p_detections/<name>__<db>.pkl = list of {record, subject, lead, det} in the order of data.get(db)
Usage: python src/p_detections.py cnn_bilstm@s8combo~2,unet [--db butpdb|pwave|both] [--threads 2]
"""
from __future__ import annotations

import argparse
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data  # noqa: E402
from coupling_detail import pwave_samples  # noqa: E402
from evaluate import predict_proba  # noqa: E402
from final_eval import load_models, out_name  # noqa: E402
from paths import RESULTS  # noqa: E402
from postprocess import mask_to_points  # noqa: E402

OUT = RESULTS / "p_detections"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("models")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--db", default="both", choices=["butpdb", "pwave", "both"])
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    OUT.mkdir(parents=True, exist_ok=True)
    dbs = ["butpdb", "pwave"] if a.db == "both" else [a.db]
    samples = {db: (data.get("butpdb") if db == "butpdb" else pwave_samples()) for db in dbs}
    for m in a.models.split(","):
        todo = [db for db in dbs if not (OUT / f"{out_name(m)}__{db}.pkl").exists()]
        if not todo:
            continue
        if m == "wavelet":
            from wavelet_baseline import delineate
            pred_fn = lambda x: delineate(x)["P_peak"]  # noqa: E731
        else:
            ms = load_models(m)[0]
            pred_fn = lambda x, ms=ms: mask_to_points(predict_proba(ms, x).argmax(0), x)["P_peak"]  # noqa: E731
        for db in todo:
            t0 = time.time()
            rows = []
            with torch.no_grad():
                for s in samples[db]:
                    rows.append({"record": s.record, "subject": s.subject, "lead": s.lead,
                                 "det": np.sort(np.asarray(pred_fn(s.x), int))})
            tmp = OUT / f"{out_name(m)}__{db}.pkl.part"
            with open(tmp, "wb") as fh:
                pickle.dump(rows, fh)
            tmp.replace(OUT / f"{out_name(m)}__{db}.pkl")
            print(f"done {m} {db} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
