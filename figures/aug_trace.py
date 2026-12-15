"""Exact copy of src/dissoc_aug.py (p_templates, augment) plus an instrumented twin that also
returns which P waves were deleted and where templates were inserted. The twin is checked to give identical output."""
from __future__ import annotations
import numpy as np

QRS_GUARD = 10


def p_templates(x, y, min_len=8, max_len=50):
    out = []
    m = np.concatenate([[False], y == 1, [False]])
    d = np.diff(m.astype(np.int8))
    for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if min_len <= e - s <= max_len:
            seg = x[s:e].astype(np.float64)
            out.append(seg - np.linspace(seg[0], seg[-1], len(seg)))
    return out


def augment(xc, yc, templates, rng, n_max=3, p_remove=0.3):
    x = xc.astype(np.float64).copy()
    y = yc.copy()
    n = len(x)
    m = np.concatenate([[False], y == 1, [False]])
    d = np.diff(m.astype(np.int8))
    for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if s > 0 and e < n and rng.random() < p_remove:
            x[s:e] = np.linspace(x[s - 1], x[e], e - s) + rng.normal(0, 0.02, e - s)
            y[s:e] = 0
    if templates and n_max > 0:
        blocked = (y == 2) | (y < 0)
        if blocked.any():
            k = np.convolve(blocked.astype(float), np.ones(2 * QRS_GUARD + 1), mode="same") > 0
        else:
            k = blocked
        for _ in range(int(rng.integers(1, n_max + 1))):
            t = templates[int(rng.integers(len(templates)))] * rng.uniform(0.7, 1.3)
            L = len(t)
            if L >= n:
                continue
            for _try in range(10):
                pos = int(rng.integers(0, n - L))
                if not k[pos:pos + L].any() and not (y[pos:pos + L] == 1).any():
                    x[pos:pos + L] += t
                    y[pos:pos + L] = 1
                    k[max(0, pos - QRS_GUARD):pos + L + QRS_GUARD] = True
                    break
    return x.astype(np.float32), y


def augment_traced(xc, yc, templates, rng, n_max=3, p_remove=0.3):
    x = xc.astype(np.float64).copy()
    y = yc.copy()
    n = len(x)
    deleted, inserted = [], []
    m = np.concatenate([[False], y == 1, [False]])
    d = np.diff(m.astype(np.int8))
    for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if s > 0 and e < n and rng.random() < p_remove:
            x[s:e] = np.linspace(x[s - 1], x[e], e - s) + rng.normal(0, 0.02, e - s)
            y[s:e] = 0
            deleted.append((int(s), int(e)))
    if templates and n_max > 0:
        blocked = (y == 2) | (y < 0)
        if blocked.any():
            k = np.convolve(blocked.astype(float), np.ones(2 * QRS_GUARD + 1), mode="same") > 0
        else:
            k = blocked
        for _ in range(int(rng.integers(1, n_max + 1))):
            t = templates[int(rng.integers(len(templates)))] * rng.uniform(0.7, 1.3)
            L = len(t)
            if L >= n:
                continue
            for _try in range(10):
                pos = int(rng.integers(0, n - L))
                if not k[pos:pos + L].any() and not (y[pos:pos + L] == 1).any():
                    on_t = bool((yc[pos:pos + L] == 3).any())
                    x[pos:pos + L] += t
                    y[pos:pos + L] = 1
                    k[max(0, pos - QRS_GUARD):pos + L + QRS_GUARD] = True
                    inserted.append((pos, pos + L, on_t))
                    break
    return x.astype(np.float32), y, deleted, inserted
