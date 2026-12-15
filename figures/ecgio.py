"""Minimal WFDB readers (format 16 signals, MIT annotation files) and the preprocessing of
src/data.py, so the figures can be drawn without the wfdb package."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

FS = 250
_SOS = butter(2, (0.5, 40.0), btype="bandpass", fs=FS, output="sos")
CLASS = {"P": 1, "QRS": 2, "T": 3}

# standard WFDB annotation code table (ecgcodes.h)
CODES = {1: "N", 2: "L", 3: "R", 4: "a", 5: "V", 6: "F", 7: "J", 8: "A", 9: "S", 10: "E", 11: "j", 12: "/",
         13: "Q", 14: "~", 16: "|", 18: "s", 19: "T", 20: "*", 21: "D", 22: '"', 23: "=", 24: "p", 25: "B",
         26: "^", 27: "t", 28: "+", 29: "u", 30: "?", 31: "!", 32: "[", 33: "]", 34: "e", 35: "n", 36: "@",
         37: "x", 38: "f", 39: "(", 40: ")", 41: "r"}


def read_header(path: Path):
    lines = [l for l in path.read_text().splitlines() if l.strip() and not l.startswith("#")]
    rec = lines[0].split()
    nsig, fs, nsamp = int(rec[1]), float(rec[2]), int(rec[3])
    sigs = []
    for l in lines[1:1 + nsig]:
        p = l.split()
        assert p[1] == "16", p
        g = p[2]
        gain = float(g.split("(")[0].split("/")[0])
        base = int(g.split("(")[1].split(")")[0]) if "(" in g else 0
        sigs.append({"file": p[0], "gain": gain, "baseline": base, "name": p[8] if len(p) > 8 else ""})
    return nsig, fs, nsamp, sigs


def read_signal(rec_path: Path):
    nsig, fs, nsamp, sigs = read_header(rec_path.with_suffix(".hea"))
    raw = np.fromfile(rec_path.with_suffix(".dat"), dtype="<i2")
    raw = raw[: nsamp * nsig].reshape(nsamp, nsig).astype(np.float64)
    phys = np.stack([(raw[:, i] - s["baseline"]) / s["gain"] for i, s in enumerate(sigs)], 1)
    return phys, fs, [s["name"] for s in sigs]


def read_ann(path: Path):
    """MIT-format annotation file -> (samples, symbols)."""
    b = np.fromfile(path, dtype="<u2")
    t, i, samples, symbols = 0, 0, [], []
    while i < len(b):
        w = int(b[i]); a = w >> 10; d = w & 0x3FF
        if a == 0 and d == 0:
            break
        if a == 59:  # SKIP: next two words hold a 32-bit interval (high word first)
            t += (int(b[i + 1]) << 16) | int(b[i + 2]); i += 3; continue
        if a == 63:  # AUX: d bytes, padded to even
            i += 1 + (d + 1) // 2; continue
        if a in (60, 61, 62):  # NUM / SUB / CHN
            i += 1; continue
        t += d
        samples.append(t); symbols.append(CODES.get(a, "?"))
        i += 1
    return np.array(samples, dtype=int), symbols


def resample(x: np.ndarray, fs_in: float) -> np.ndarray:
    if fs_in == FS:
        return x
    fr = Fraction(FS, int(round(fs_in))).limit_denominator(1000)
    return resample_poly(x, fr.numerator, fr.denominator, axis=0)


def to_fs(idx, fs_in: float) -> np.ndarray:
    return np.round(np.asarray(idx, dtype=float) * FS / fs_in).astype(int)


def clean(x: np.ndarray) -> np.ndarray:
    x = np.nan_to_num(x.astype(np.float64))
    x = sosfiltfilt(_SOS, x)
    med = np.median(x)
    q75, q25 = np.percentile(x, [75, 25])
    scale = (q75 - q25) / 1.349
    if scale < 1e-8:
        scale = np.std(x) + 1e-8
    return ((x - med) / scale).astype(np.float32)


def parse_waves(samples, symbols):
    waves = []
    n = len(symbols)
    for i, s in enumerate(symbols):
        if s in ("(", ")"):
            continue
        on = int(samples[i - 1]) if i > 0 and symbols[i - 1] == "(" else None
        off = int(samples[i + 1]) if i + 1 < n and symbols[i + 1] == ")" else None
        kind = {"p": "P", "t": "T", "u": "U"}.get(s, "QRS")
        waves.append((kind, on, int(samples[i]), off))
    return waves


def ludb_lead(data_dir: Path, rec: str, lead: str = "ii"):
    """LUDB lead exactly as data.load_ludb: cleaned signal at 250 Hz and label mask (-1 ignore)."""
    sig, fs_in, names = read_signal(data_dir / rec)
    li = names.index(lead)
    sig = resample(sig, fs_in)
    n = sig.shape[0]
    s, sym = read_ann(data_dir / f"{rec}.{lead}")
    y = np.full(n, -1, dtype=np.int8)
    if len(s):
        s0 = int(to_fs([s.min()], fs_in)[0]); s1 = int(to_fs([s.max()], fs_in)[0]) + 1
        y[s0:s1] = 0
    else:
        s0 = s1 = 0
    for kind, on, pk, off in parse_waves(s, sym):
        if kind not in CLASS:
            continue
        if on is None or off is None:
            c = int(to_fs([pk], fs_in)[0]); h = int(0.1 * FS)
            y[max(c - h, 0):c + h] = -1
            continue
        a, b = to_fs([on, off], fs_in)
        y[a:b + 1] = CLASS[kind]
    return clean(sig[:, li]), y, (s0, s1)


def butpdb_lead(db_dir: Path, rec: str, lead: int = 0):
    sig, fs_in, _ = read_signal(db_dir / rec)
    sig = resample(sig, fs_in)
    return clean(sig[:, lead]), fs_in
