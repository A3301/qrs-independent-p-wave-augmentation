"""Batched sliding-window inference: identical windows, taper and averaging as evaluate.predict_proba, but the
windows of many leads are stacked into one forward pass (faster on CPU). Used by extra_eval for multi-lead records.
`python src/batch_infer.py <model> [n_leads]` checks equality with predict_proba and reports the speed-up."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import HOP, WIN, predict_proba  # noqa: E402

BATCH = 32


@torch.no_grad()
def predict_many(models, xs):
    plans, wins = [], []
    for x in xs:
        n = len(x)
        if n <= WIN:
            L = max(16, int(np.ceil(n / 16) * 16))
            xp = np.zeros(L, np.float32)
            xp[:n] = x
            plans.append(("short", n, len(wins), None))
            wins.append(xp)
            continue
        starts = list(range(0, n - WIN + 1, HOP))
        if starts[-1] != n - WIN:
            starts.append(n - WIN)
        plans.append(("long", n, len(wins), starts))
        wins += [np.asarray(x[s:s + WIN], np.float32) for s in starts]
    groups = {}
    for k, w in enumerate(wins):
        groups.setdefault(len(w), []).append(k)
    outs = {}
    for _, idx in groups.items():
        for b in range(0, len(idx), BATCH):
            ii = idx[b:b + BATCH]
            t = torch.from_numpy(np.stack([wins[k] for k in ii]))[:, None]
            p = (sum(torch.softmax(m(t), 1) for m in models) / len(models)).numpy()
            for j, k in enumerate(ii):
                outs[k] = p[j]
    taper = np.hanning(WIN).astype(np.float32) + 1e-3
    res = []
    for kind, n, k0, starts in plans:
        if kind == "short":
            res.append(outs[k0][:, :n])
            continue
        acc = np.zeros((4, n), np.float32)
        w = np.zeros(n, np.float32)
        for j, s in enumerate(starts):
            acc[:, s:s + WIN] += outs[k0 + j] * taper
            w[s:s + WIN] += taper
        res.append(acc / w)
    return res


if __name__ == "__main__":
    import extra_data
    from final_eval import load_models
    torch.set_num_threads(2)
    ms = load_models(sys.argv[1])[0]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    S = extra_data.get("isp")[:n]
    t = time.perf_counter()
    a = [predict_proba(ms, s.x) for s in S]
    t1 = time.perf_counter() - t
    t = time.perf_counter()
    b = []
    for r in range(0, len(S), 12):
        b += predict_many(ms, [s.x for s in S[r:r + 12]])
    t2 = time.perf_counter() - t
    print(sys.argv[1], f"per-lead {t1:.1f}s batched {t2:.1f}s speed-up {t1 / t2:.2f}x",
          "max|diff|", max(float(np.abs(x - y).max()) for x, y in zip(a, b)),
          "argmax equal", all((x.argmax(0) == y.argmax(0)).all() for x, y in zip(a, b)), flush=True)
