# SPDX-License-Identifier: GPL-3.0-or-later
# This file is licensed under GPL-3.0-or-later (not MIT): `_smooth` is copied verbatim from train_multi.py of
# DelineatorSwitchAndCompose (GPL-3.0), and the module loads that repository and functions of the `sak` library
# (GPL-3.0) at run time. See THIRD_PARTY.md and LICENSES/GPL-3.0.txt.
"""Synthetic-ECG augmentation (Jimenez-Perez et al. 2024, Front Cardiovasc Med 11:1341786).

The generator is the authors' own `Dataset` class from DelineatorSwitchAndCompose/src/data.py
(commit 783531f1c5697fa3992ead97e5f6ad0567a4deaa), imported unmodified with its default rule
probabilities (AV block 0.1, AF 0.1, VT 0.1, ectopics 0.1, sinus arrest 0.1, ...). The helper
functions it calls from the authors' `sak` library are expected in third_party/sak_shim (THIRD_PARTY.md).

Segment pools and amplitude distributions follow the authors' pipeline (train_multi.py and
Notebooks/SignalComposerManual.ipynb):
  * every complete beat P-PQ-QRS-ST-T-TP of a training lead is cropped into its six segments;
  * the amplitude of a segment is the peak-to-peak value of its on/off-corrected trace divided by the
    largest QRS peak-to-peak value of the same registry (record and lead);
  * log-normal distributions are fitted to these amplitudes (QRS: fitted to a and 2 - a);
  * each segment is smoothed (Hamming window, 5 samples), on/off corrected and scaled to |max| = 1.
Pools are built from the training subjects of the current fold only, so no validation or test
subject contributes to the synthetic data (as in the original work).

Real and synthetic crops are mixed with equal weight: the authors draw 10 synthetic : 1 real window
with loss weights 1 : 10 (UniformMultiDataset, draws [10, 1], weights [1, 10]); with uniform loss
weights the equivalent is replacing a training crop by a synthetic one with probability 0.5.
"""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import numpy as np
import scipy.stats

ROOT = Path(__file__).resolve().parents[1]
TP_DIR = ROOT / "third_party"
sys.path.insert(0, str(TP_DIR / "sak_shim"))
sys.modules.setdefault("fleetfmt", types.ModuleType("fleetfmt"))   # only used by DatasetUnsupervised
import sak  # noqa: E402,F401  (shim)
import sak.signal  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "ref12_data", TP_DIR / "DelineatorSwitchAndCompose" / "src" / "data.py")
ref12 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ref12)

SEGS = ["P", "PQ", "QRS", "ST", "T", "TP"]


def _smooth(x: np.ndarray, window_size: int = 5) -> np.ndarray:
    """Verbatim from train_multi.py `smooth`."""
    x = np.pad(np.copy(x), (window_size, window_size), "edge")
    window = np.hamming(window_size) / (window_size // 2)
    x = np.convolve(x, window, mode="same")
    return x[window_size:-window_size]


def _runs(y: np.ndarray):
    """(label, start, end_exclusive) for every run of equal labels."""
    edges = np.flatnonzero(np.diff(y)) + 1
    starts = np.r_[0, edges]
    ends = np.r_[edges, len(y)]
    return [(int(y[s]), int(s), int(e)) for s, e in zip(starts, ends)]


def beat_segments(x: np.ndarray, y: np.ndarray):
    """Six-segment beats P, PQ, QRS, ST, T, TP from a label mask (0 bg, 1 P, 2 QRS, 3 T, -1 ignore).
    A beat is kept when P, QRS, T and the next P follow in this order with only background between them."""
    waves = [r for r in _runs(y) if r[0] != 0]
    out = []
    for i in range(len(waves) - 3):
        (lp, p0, p1), (lq, q0, q1), (lt, t0, t1), (ln, n0, _) = waves[i:i + 4]
        if (lp, lq, lt, ln) != (1, 2, 3, 1):
            continue
        if np.any(y[p0:n0] < 0):
            continue
        out.append({"P": x[p0:p1], "PQ": x[p1:q0], "QRS": x[q0:q1], "ST": x[q1:t0],
                    "T": x[t0:t1], "TP": x[t1:n0]})
    return out


def build_generator(samples, n: int, seed: int):
    """samples: LeadSample objects of the training fold (LUDB). Returns the authors' Dataset object."""
    pools = {s: {} for s in SEGS}
    amps = {s: [] for s in SEGS}
    for smp in samples:
        if smp.y is None:
            continue
        beats = beat_segments(smp.x.astype(np.float64), smp.y.astype(np.int16))
        beats = [b for b in beats if all(b[s].size >= 3 for s in SEGS)]
        if not beats:
            continue
        reg = f"{smp.record}-{smp.lead}"
        qrs_amp = max(float(np.ptp(sak.signal.on_off_correction(b["QRS"]))) for b in beats)
        if qrs_amp <= 0:
            continue
        for j, b in enumerate(beats):
            key = f"{reg}###{j}"
            seg = {s: sak.signal.on_off_correction(_smooth(b[s], 5)) for s in SEGS}
            if len(sak.signal.zero_crossings(seg["QRS"])) < 2:   # the generator needs two QRS crossings
                continue
            for s in SEGS:
                amps[s].append(float(np.ptp(sak.signal.on_off_correction(b[s]) / qrs_amp)))
                pools[s][key] = (seg[s] / (np.max(np.abs(seg[s])) + np.finfo(float).eps)).astype(np.float64)
    dist = {}
    for s in SEGS:
        a = np.asarray(amps[s], dtype=float)
        a = a[a > 0]
        if s == "QRS":
            a = np.hstack((a, 2 - a))
        dist[s] = scipy.stats.lognorm(*scipy.stats.lognorm.fit(a))
    gen = ref12.Dataset(pools["P"], pools["QRS"], pools["T"], pools["PQ"], pools["ST"], pools["TP"],
                        dist["P"], dist["QRS"], dist["T"], dist["PQ"], dist["ST"], dist["TP"],
                        N=n, scaling_metric=sak.signal.abs_max, seed=seed)
    gen.n_beats = len(pools["P"])
    return gen


def draw(gen) -> tuple[np.ndarray, np.ndarray]:
    """One synthetic crop: raw signal (float64) and int8 labels (0 bg, 1 P, 2 QRS, 3 T)."""
    for _ in range(20):
        try:
            out = gen[0]
        except (IndexError, ValueError):   # rare degenerate draws of the rule sampler; redraw
            continue
        x = out["x"][0].astype(np.float64)
        m = out["y"].astype(bool)
        if x.size != gen.N or not np.all(np.isfinite(x)):
            continue
        y = np.zeros(gen.N, dtype=np.int8)
        y[m[2]] = 3
        y[m[1]] = 2
        y[m[0]] = 1
        return x, y
    raise RuntimeError("synthetic generator produced no valid crop in 20 consecutive draws")
