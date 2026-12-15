"""Figures 1-6 of the article (P-wave delineation with QRS-independent and synthetic ECG augmentation).

Reads the analysis outputs in results/ (per-model record files, timing flags, stage7.json, seed_replication.json)
and asserts every plotted value of a model that is also in the frozen count files (results/but_pdb,
results/figure_data) equal to the frozen value. Every figure is drawn at its printed width (15 cm), text 8-9 pt,
Arial/Helvetica only, meaning coded by marker shape / fill / line style as well as colour, and is checked
programmatically (font size >= 8 pt, nothing outside the canvas, no text overlapping other text, markers, lines,
arrows, cells or legends).

Figures 2, 3, 4 and 6 need only the files in results/. Figure 1 also needs the LUDB records, the processed LUDB cache
of src/data.py and the third-party generator (THIRD_PARTY.md); figure 5 needs the BUT PDB records. Raw data are
located through src/paths.py (default <repository>/data/raw; environment variables ECG_RAW_DIR and
ECG_PROCESSED_DIR). When BUT PDB is available, the rhythm groups are rebuilt from its README and checked against
results/but_pdb/BUT_PDB_Rhythm_Groups.json; otherwise that file is used.

Training-arm tags: "" baseline, __s7synth synthetic ECG augmentation, __s2dissoc QRS-independent augmentation,
__s8combo both combined, __s3pw P-sensitive loss, __s3xdb aug + QTDB, __s4multi aug + RDB + Multi-Expert.

Usage (from the repository root):
    python -I figures/make_figures.py            # all figures
    python -I figures/make_figures.py 2 4 6      # selected figures
Output: figures/output/figureN.pdf, figureN.png (300 dpi), figureN.tif (300 dpi, LZW).
"""
from __future__ import annotations

import json
import pickle
import re
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import logging  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # "Helvetica not found" when Arial is used
sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Polygon, Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.textpath import TextToPath  # noqa: E402
from matplotlib.transforms import blended_transform_factory as blend  # noqa: E402

sys.dont_write_bytecode = True     # no bytecode caches in src/ or figures/
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))
import aug_trace  # noqa: E402
import ecgio  # noqa: E402
import paths  # noqa: E402  (src/: data folders; ECG_RAW_DIR, ECG_PROCESSED_DIR)
import seed_replication as SR  # noqa: E402  (src/: cohort, pooled counts, endpoints)
import stage7_analysis as S7  # noqa: E402  (src/: timing-dissociated events, contrasts)
import stats as ST  # noqa: E402  (src/)

OUT = HERE / "output"
RES = REPO / "results"
ARES = RES                         # frozen count files (consistency check): results/but_pdb, results/figure_data
LUDB = paths.LUDB_DATA
BUTPDB = paths.BUTPDB
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palette
# One palette for every figure. The combined arm (synthetic ECG + QRS-independent augmentation) is the accent: deep
# violet, large filled diamonds, solid and thickest lines, bold labels, listed first in legends. Baseline (open grey
# circles, dotted), synthetic ECG augmentation (light orange squares, dashed) and QRS-independent augmentation (mid
# blue circles, dash-dot) are recessive. Validated with the Machado et al. (2009) CVD simulation and CIEDE2000:
# every pair of STAGE1, SYN, AUG, COMBO and DISS differs by dE00 >= 17 for normal vision, deuteranopia, protanopia
# and tritanopia (the earlier violet #8a4fb0 vs blue #2166c8 fell to dE00 = 4.5 under protanopia); text colours
# have contrast >= 4.5:1 on white, and every arm is also coded by marker shape, fill and line style.
INK = "#14253d"
INK2 = "#2e3a46"
GRID = "#e4e9ef"
STAGE1 = "#9aa5b1"     # baseline: open grey circles, dotted
S1_SEED = "#6b7682"    # baseline single-seed marks (darker than STAGE1 for contrast)
SYN = "#e0a050"        # synthetic ECG augmentation only: light orange squares, dashed
SYN_L = "#f8e3c4"
SYN_T = "#9a5512"      # text colour for synthetic rows (contrast 5.7:1)
AUG = "#4a8ad8"        # QRS-independent augmentation only: mid blue circles, dash-dot
AUG_L = "#d2e2f6"
AUG_T = "#2a6bbf"      # text colour for QRS-independent rows (contrast 5.3:1)
COMBO = "#5e17a6"      # synthetic ECG + QRS-independent augmentation (combined arm): ACCENT, deep violet diamonds
COMBO_L = "#dccbf0"
COMBO_M = "#8b5cc8"    # mid violet (arrow shafts of the combined arm)
COMBO_T = COMBO        # text colour for combined rows (contrast 9.8:1)
DISS = "#d1343f"
COUP = "#5b6876"
WAVE = "#14253d"
SH_P, SH_QRS, SH_T = "#cfe0f7", "#f6d5d3", "#d4ecdc"
BAND = "#eef4fc"
BAND_S = "#fdf4ea"
BAND_C = "#efe5fa"
LS_S1, LS_SYN, LS_AUG, LS_COMBO = (0, (1, 1.6)), (0, (3.5, 1.8)), (0, (4.0, 1.5, 1.0, 1.5)), "-"
# arm -> (label, colour, marker, fill of the seed-mean marker, line style, line width, mean-marker size)
HEAT = LinearSegmentedColormap.from_list("vivid_rdylbu", [(0.0, "#d73027"), (0.2, "#f46d43"), (0.37, "#fdae61"),
    (0.5, "#fee090"), (0.6, "#e6f5d0"), (0.7, "#abd9e9"), (0.8, "#74add1"), (0.9, "#4575b4"), (1.0, "#3b5ea8")])
MM = 1 / 25.4
W2 = 150.0             # IOP double-column width (mm)
FS_MIN = 8.0

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica"], "font.size": 8,
    "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "axes.edgecolor": "#8d98a4", "axes.linewidth": 0.7, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 300, "figure.dpi": 100, "legend.handletextpad": 0.5,
})
ARCH4 = [("unet", "U-Net"), ("cnn_bilstm", "CNN–BiLSTM"), ("unet_kan", "U-Net-KAN"), ("deq", "DEQ")]
ARCH5 = [("unet", "U-Net"), ("cnn_bilstm", "CNN–BiLSTM"), ("transformer", "Patch Transformer"),
         ("unet_kan", "U-Net-KAN"), ("deq", "DEQ")]
# arm names used in every figure: Baseline, Synthetic ECG aug, QRS-independent aug,
# Synthetic + QRS-independent aug; the configurations built on the augmentation are "Aug + ..."
L_S1, L_SYN, L_AUG = "Baseline", "Synthetic ECG aug", "QRS-independent aug"
L_COMBO = "Synthetic + QRS-independent aug"
ARMS = {"": (L_S1, STAGE1, "o", "white", LS_S1, 1.0, 6.2),
        "__s7synth": (L_SYN, SYN, "s", SYN_L, LS_SYN, 1.0, 5.6),
        "__s2dissoc": (L_AUG, AUG, "o", AUG_L, LS_AUG, 1.0, 6.2),
        "__s8combo": (L_COMBO, COMBO, "D", COMBO, LS_COMBO, 2.0, 7.0)}
SKIPPED: list[str] = []
CHECKED = {}           # figure -> number of plotted values asserted equal to the frozen count files


def warn(msg):
    print("WARNING:", msg)
    SKIPPED.append(msg)


def nchk(fig, k=1):
    CHECKED[fig] = CHECKED.get(fig, 0) + k


# ---------------------------------------------------------------- results/ with availability checks
_REC, _MECH = {}, {}


def records(m):
    """Per-source-record P-peak counts on the BUT PDB cohort (each lead, +-150 ms), as seed_replication.pooled."""
    if m not in _REC:
        f = RES / "final" / f"{m}_records.pkl"
        try:
            _REC[m] = ST.load_records(m)[SR.PART]["subj"][SR.PT] if f.exists() else None
        except Exception as e:  # file still being written
            print(f"  ({m}: records file not readable yet: {e!r})")
            _REC[m] = None
    return _REC[m]


def mech_rows(m):
    """results/mechanism_detail/<m>.pkl restricted to the 48-segment cohort (as seed_replication.endpoints)."""
    if m not in _MECH:
        f = RES / "mechanism_detail" / f"{m}.pkl"
        try:
            with open(f, "rb") as fh:
                _MECH[m] = [r for r in pickle.load(fh) if r["record"] not in SR.EXCL_SEG] if f.exists() else None
        except Exception as e:
            print(f"  ({m}: mechanism file not readable yet: {e!r})")
            _MECH[m] = None
    return _MECH[m]


def counts(m, ids):
    s = records(m)
    tp, fn, fp, _ = ST.subj_arrays(s, sorted(ids))
    return int(tp.sum()), int(fn.sum()), int(fp.sum())


def f1(tp, fn, fp):
    return 200 * tp / max(2 * tp + fn + fp, 1)


# ---------------------------------------------------------------- frozen count files (for the consistency check)
A_COUNTS = json.loads((ARES / "but_pdb" / "BUT_PDB_Source_Counts.json").read_text(encoding="utf8"))
A_GROUPS = json.loads((ARES / "but_pdb" / "BUT_PDB_Rhythm_Groups.json").read_text(encoding="utf8"))
A_T3 = json.loads((ARES / "but_pdb" / "Reference_Timing_Results.json").read_text(encoding="utf8"))["table3"]
A_FIG4 = pd.read_csv(ARES / "figure_data" / "Figure_4_Source_Counts.csv")
A_EVENTS = ARES / "figure_data" / "Figure_5_Source_Events.csv"   # model detections in two windows (Figure 5 input)


def a_counts(m, ids):
    d = A_COUNTS[m]["all_150"]
    return tuple(int(sum(d[i][k] for i in ids if i in d)) for k in range(3))


# rhythm groups rebuilt from the BUT PDB README (same rule as analysis/butpdb_cohort_metrics.py) and checked
SUBGROUPS = {"AV block": {"BI", "BII", "BIII"}, "Atrial ectopy": {"A", "a"},
             "Ventricular ectopy": {"V", "B", "T", "VT", "VP", "E", "F"}, "AF/AFL": {"AFIB", "AFL", "FIB"},
             "Nodal/SVTA": {"NOD", "J", "SVTA"}, "Paced/BBB/other": {"P", "L", "R", "PREX", "IVR", "NA", "VFL"}}


def rhythm_groups():
    if not (BUTPDB / "README.txt").exists():      # BUT PDB not available: frozen groups (same rule, same README)
        print("BUT PDB README not found; rhythm groups read from results/but_pdb/BUT_PDB_Rhythm_Groups.json")
        return A_GROUPS
    coh = []
    for line in (BUTPDB / "README.txt").read_text(encoding="utf8").splitlines():
        m = re.match(r"^(\d+)\s+'([^']*)'\s+(.+?)\s+(\d+)\s+\[", line)
        if m and m[1].zfill(2) not in SR.EXCL_SEG:
            coh.append((m[3].strip() + ":" + m[4], {x.strip() for x in m[2].split(",")}))
    assert {s for s, _ in coh} == SR.ELIG and len(coh) == 48
    g = {name: sorted({s for s, t in coh if t & codes}) for name, codes in SUBGROUPS.items()}
    assert g == A_GROUPS, "rhythm groups differ from results/but_pdb/BUT_PDB_Rhythm_Groups.json"
    return g


GROUPS = rhythm_groups()


# ---------------------------------------------------------------- layout and output helpers
def fig_mm(w, h):
    fig = plt.figure(figsize=(w * MM, h * MM))
    fig._mm = (w, h)
    return fig


def ax_mm(fig, x, top, w, h, **kw):
    """Axes placed in millimetres; top is measured from the upper figure edge."""
    W, H = fig._mm
    return fig.add_axes([x / W, 1 - (top + h) / H, w / W, h / H], **kw)


def fx(fig, x):
    return x / fig._mm[0]


def fy(fig, top):
    return 1 - top / fig._mm[1]


_T2P = TextToPath()


def tw_mm(s, size=8.0, weight="normal"):
    """Width of a single-line string in mm at the given size (Arial)."""
    prop = FontProperties(family=["Arial", "Helvetica"], size=size, weight=weight)
    return max(_T2P.get_text_width_height_descent(t, prop, ismath=False)[0] for t in s.split("\n")) * 25.4 / 72


def save(fig, n):
    check_layout(fig, f"figure{n}")
    for ext, kw in (("pdf", {}), ("png", {"dpi": 300}),
                    ("tif", {"dpi": 300, "pil_kwargs": {"compression": "tiff_lzw"}})):
        fig.savefig(OUT / f"figure{n}.{ext}", **kw)
    plt.close(fig)
    print(f"wrote figure{n} (.pdf/.png/.tif), {fig._mm[0]:.0f} x {fig._mm[1]:.0f} mm")


# ---------------------------------------------------------------- programmatic zero-defect check
def _dense(xy, step=1.0):
    out = [xy[:1]]
    for a, b in zip(xy[:-1], xy[1:]):
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            continue
        n = max(int(np.hypot(*(b - a)) / step), 1)
        out.append(a + (b - a) * np.linspace(0, 1, n + 1)[1:, None])
    return np.concatenate(out) if out else xy


def check_layout(fig, name):
    """Font size >= 8 pt; every text inside the canvas; no text box intersecting another text box, a marker, a line,
    an arrow, a non-background patch, an image or a legend. Artists with gid 'bg' (shading bands) are backgrounds;
    texts with gid 'cell' may sit on patches with gid 'cell' (heatmap values in their own cell)."""
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    Wp, Hp = fig.bbox.width, fig.bbox.height
    hidden = set()      # labels of ticks outside the view interval are kept by matplotlib but never drawn
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            tol = 1e-9 * max(1.0, abs(hi - lo))
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                if not (lo - tol <= tk.get_loc() <= hi + tol):
                    hidden.update({id(tk.label1), id(tk.label2)})
    texts = [t for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip() and t.get_alpha() != 0
             and id(t) not in hidden]
    problems = []
    boxes = []
    for t in texts:
        if t.get_fontsize() < FS_MIN - 1e-9:
            problems.append(f"font {t.get_fontsize():.1f} pt < 8: {t.get_text()!r}")
        bb = t.get_window_extent(rnd)
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > Wp + 0.5 or bb.y1 > Hp + 0.5:
            problems.append(f"outside canvas: {t.get_text()!r}")
        boxes.append((t, bb.expanded(1, 1).padded(-0.6)))
    # text vs text
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i][1].overlaps(boxes[j][1]):
                problems.append(f"text/text: {boxes[i][0].get_text()!r} x {boxes[j][0].get_text()!r}")
    # obstacles: point clouds (lines, markers) and rectangles (patches, images, legends)
    pts, rects = [], []
    for ax in fig.axes:
        axbb = ax.get_window_extent(rnd)
        grid = [g for g in ax.get_xgridlines() + ax.get_ygridlines() if g.get_visible() and ax.axison]
        for ln in list(ax.lines) + grid:
            if not ln.get_visible() or ln.get_gid() == "bg":
                continue
            xy = ln.get_transform().transform(np.asarray(ln.get_xydata(), float))
            if ln.get_linestyle() not in ("None", "", " ", "none") and len(xy) > 1:
                d = _dense(xy)
                if ln.get_clip_on():
                    d = d[(d[:, 0] >= axbb.x0 - 1) & (d[:, 0] <= axbb.x1 + 1) & (d[:, 1] >= axbb.y0 - 1) & (d[:, 1] <= axbb.y1 + 1)]
                pts.append((d, 0.6 * ln.get_linewidth() * fig.dpi / 72, ln))
            if ln.get_marker() not in (None, "None", "", " ", "none"):
                pts.append((xy, 0.5 * ln.get_markersize() * fig.dpi / 72, ln))
        for col in ax.collections:
            if col.get_gid() == "bg" or not col.get_visible():
                continue
            for p in col.get_paths():
                xy = col.get_transform().transform(p.vertices)
                pts.append((_dense(xy), 0.6 * float(np.max(col.get_linewidths())) * fig.dpi / 72, col))
        for p in ax.patches:
            if p.get_gid() == "bg" or not p.get_visible():
                continue
            if isinstance(p, FancyArrowPatch) or p.get_facecolor()[3] > 0:
                rects.append((p.get_window_extent(rnd), p))
            else:   # outline only: test the outline itself
                path = p.get_path()
                xy = p.get_transform().transform(path.vertices)
                pts.append((_dense(xy), 0.6 * p.get_linewidth() * fig.dpi / 72, p))
        for im in ax.images:
            rects.append((im.get_window_extent(rnd), im))
        if ax.get_legend():
            rects.append((ax.get_legend().get_window_extent(rnd), ax.get_legend()))
        for sp in ax.spines.values():
            if sp.get_visible():
                xy = sp.get_transform().transform(sp.get_path().vertices)
                pts.append((_dense(xy), 0.5, sp))
    for lg in fig.legends:
        rects.append((lg.get_window_extent(rnd), lg))
    for t, bb in boxes:
        tid = t.get_gid()
        for xy, r, art in pts:
            inside = ((xy[:, 0] > bb.x0 - r) & (xy[:, 0] < bb.x1 + r) & (xy[:, 1] > bb.y0 - r) & (xy[:, 1] < bb.y1 + r))
            if inside.any():
                problems.append(f"text/{type(art).__name__}: {t.get_text()!r}")
        for rb, art in rects:
            if tid == "cell" and getattr(art, "get_gid", lambda: None)() == "cell":
                continue
            if any(t is x for x in getattr(art, "texts", [])):     # a legend's own text
                continue
            if rb.overlaps(bb):
                problems.append(f"text/{type(art).__name__}: {t.get_text()!r}")
    # legends vs data
    for lg in list(fig.legends) + [ax.get_legend() for ax in fig.axes if ax.get_legend()]:
        lb = lg.get_window_extent(rnd)
        for xy, r, art in pts:
            if ((xy[:, 0] > lb.x0) & (xy[:, 0] < lb.x1) & (xy[:, 1] > lb.y0) & (xy[:, 1] < lb.y1)).any():
                problems.append(f"legend/{type(art).__name__}")
    if problems:
        print(f"LAYOUT DEFECTS in {name}:")
        for p in dict.fromkeys(problems):
            print("   ", p)
        raise SystemExit(f"{name}: {len(problems)} layout defect(s)")
    print(f"  layout check {name}: {len(texts)} texts, no overlap, all >= 8 pt, inside canvas")


def legend_mm(fig, handles, top, ncol, **kw):
    """Figure legend centred at the top, outside every axes."""
    kw.setdefault("columnspacing", 1.6)
    return fig.legend(handles=handles, loc="upper center", ncol=ncol, frameon=False,
                      bbox_to_anchor=(0.5, fy(fig, top)), borderaxespad=0, **kw)


def runs(mask):
    m = np.concatenate([[False], mask, [False]])
    d = np.diff(m.astype(np.int8))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


# =========================================================== Figure 1: combined training pipeline and the augmentation
FIG1 = [("168", 1), ("142", 1)]     # LUDB training records shown in b) and c) (record 168 also in the pipeline)
CROP = 1024
SYN_FOLD, SYN_SEED, SYN_DRAW = 0, 1, 2    # synthetic example: generator of fold 0, training seed 1, third draw
LH = 3.45                                 # line pitch of 8-pt text (mm)


def ludb_crop(rec, seed):
    """Training crop of LUDB record `rec` (lead II) and its QRS-independent augmentation, drawn with the random
    stream of the training code (crop position, then augmentation); the instrumented twin is checked to give the
    output of the training augmentation."""
    x, y, (s0, s1) = ecgio.ludb_lead(LUDB, rec, "ii")
    tmpl = aug_trace.p_templates(x, y)
    lo = max(0, min(s0 - CROP // 4, len(x) - CROP))
    hi = max(lo, min(s1 - 3 * CROP // 4, len(x) - CROP))
    rng = np.random.default_rng(seed)
    st = int(rng.integers(lo, hi + 1))
    xc, yc = x[st:st + CROP], y[st:st + CROP]
    xa, ya, deleted, inserted = aug_trace.augment_traced(xc, yc, tmpl, rng)
    chk = np.random.default_rng(seed)
    chk.integers(lo, hi + 1)
    xb, yb = aug_trace.augment(xc, yc, tmpl, chk)
    assert np.array_equal(xa, xb) and np.array_equal(ya, yb)
    return xc, yc, xa, ya, deleted, inserted


def synthetic_crop():
    """One crop of the synthetic ECG generator of Jimenez-Perez et al. (2024), built as in training (src/train.py):
    segment pools from the LUDB training subjects of fold SYN_FOLD, generator seed 1000 * seed + fold, the training
    cleaning applied to the composed trace. Returns the cleaned signal and its labels (0 bg, 1 P, 2 QRS, 3 T)."""
    import data as D          # src/: LUDB lead samples (data/processed) and cleaning
    import splits as SPL      # src/: configs/splits.json
    import synth_ecg          # src/: the authors' generator, unmodified
    sp = SPL.load()
    tr = {k for i, f in enumerate(sp["folds"]) if i != SYN_FOLD for k in f}
    gen = synth_ecg.build_generator([s for s in D.get("ludb") if s.subject in tr and s.span[1] - s.span[0] > 0],
                                    CROP, seed=1000 * SYN_SEED + SYN_FOLD)
    np.random.seed(SYN_SEED)            # the generator also draws from the global NumPy stream
    for _ in range(SYN_DRAW + 1):
        x, y = synth_ecg.draw(gen)
    return D.clean(x), y


def label_shading(ax, t, y, lo, hi):
    for cls, col in ((1, SH_P), (2, SH_QRS), (3, SH_T)):
        for a, b in runs(y == cls):
            ax.add_patch(Rectangle((t[a], lo), (b - a) / ecgio.FS, hi - lo, color=col, lw=0, zorder=0, gid="bg"))


def thumb(fig, x0, top, w, h, x, y, marks=None):
    """Miniature ECG crop with its label shading (and the inserted / deleted P marks of the augmentation)."""
    ax = ax_mm(fig, x0, top, w, h)
    t = np.arange(len(x)) / ecgio.FS
    lo, hi = float(x.min()), float(x.max())
    sp = hi - lo
    label_shading(ax, t, y, lo - 0.05 * sp, hi + 0.05 * sp)
    ax.plot(t, x, color=INK, lw=0.6, zorder=3)
    top_y = hi + 0.08 * sp
    if marks:
        inserted, deleted = marks
        top_y = hi + 0.42 * sp
        for a, b, _ in inserted:
            ax.plot(t[(a + b) // 2], hi + 0.27 * sp, marker="v", ms=3.6, color=AUG, mec="white", mew=0.3, zorder=5)
        for a, b in deleted:
            ax.plot(t[(a + b) // 2], hi + 0.27 * sp, marker="X", ms=3.4, color=DISS, mec="white", mew=0.3, zorder=5)
    ax.set_xlim(0, t[-1])
    ax.set_ylim(lo - 0.06 * sp, top_y)
    ax.axis("off")
    for s in ax.spines.values():
        s.set_visible(False)
    return ax


def arrow(cv, pts, col, lw=1.3, hl=2.0, hw=1.1):
    """Polyline from the edge of one box to the edge of the next; the arrowhead tip is the last point."""
    (xp, yp), (xe, ye) = pts[-2], pts[-1]
    d = np.array([xe - xp, ye - yp], float)
    d /= np.hypot(*d)
    base = np.array([xe, ye]) - d * hl
    xs = [p[0] for p in pts[:-1]] + [base[0]]
    ys = [p[1] for p in pts[:-1]] + [base[1]]
    cv.plot(xs, ys, color=col, lw=lw, solid_joinstyle="miter", solid_capstyle="butt", zorder=2)
    n = np.array([-d[1], d[0]]) * hw
    cv.add_patch(Polygon([(xe, ye), tuple(base + n), tuple(base - n)], closed=True, fc=col, ec="none", zorder=2))


def fig1():
    from matplotlib.patches import Circle
    splits = json.loads((REPO / "configs" / "splits.json").read_text())
    train = {r for f in splits["folds"] for r in f}
    crops = {}
    for rec, seed in FIG1:
        assert rec in train and rec not in splits["test"]
        crops[rec] = ludb_crop(rec, seed)
    xs_, ys_ = synthetic_crop()
    assert len(runs(ys_ == 1)) >= 3 and len(runs(ys_ == 2)) >= 3, "synthetic example without P and QRS waves"
    xc, yc, xa, ya, deleted, inserted = crops[FIG1[0][0]]

    # ---------------- panel a) geometry (mm; y measured downwards from the top edge)
    pad, hdr, th, fs_t = 2.0, 6.6, 10.5, 8.5
    B = {   # number, title, body lines, colour of edge/badge/title, fill, thumbnail width (None: fill the box)
        1: dict(title="Real crop", body=["LUDB training", "subject, 4.1 s"], col=INK2,
                edge="#8d98a4", fill="#f3f5f8", tw=25.0),
        2: dict(title="Synthetic composed crop", body=["Beats composed from P, PQ, QRS,",
                "ST, T and TP pools of the same", "subjects (Jimenez-Perez et al 2024)"],
                col=SYN_T, edge=SYN, fill="#fdf3e6", tw=None),
        3: dict(title="QRS-independent P editing", body=["Own P inserted away from the QRS",
                "P deleted, relabelled background", "Real crop edited with p = 0.5"],
                col=AUG_T, edge=AUG, fill="#edf3fc", tw=None, ind=[3.2, 3.2, 0.0]),
        4: dict(title="Segmentation", body=["U-Net, CNN–BiLSTM,", "Patch Transformer,", "U-Net-KAN or DEQ"],
                col=INK2, edge="#8d98a4", fill="#f3f5f8", tw=None),
    }
    for k, b in B.items():
        ind = b.get("ind", [0.0] * len(b["body"]))
        cw = max([tw_mm(b["title"], fs_t, "bold") + 6.2] + [tw_mm(s) + i for s, i in zip(b["body"], ind)]
                 + [b["tw"] or 0])
        b["w"] = cw + 2 * pad
    B[2]["w"] = B[3]["w"] = max(B[2]["w"], B[3]["w"])
    B[4]["w"] = max(B[4]["w"], tw_mm("P / QRS / T labels") + 2 * pad)
    for k in (1, 2, 3):
        b = B[k]
        b["h"] = hdr + th + 1.4 + len(b["body"]) * LH + 1.2
    B[4]["h"] = hdr + len(B[4]["body"]) * LH + 1.4 + 3.0 + 1.2 + LH + 1.2      # body, output label strip, caption
    fl, fr, ftop = 0.8, W2 - 0.8, 1.0                 # frame of the combined arm
    g1, g2 = 15.0, 9.5                                # gaps: split (1 -> 2/3) and merge (2/3 -> 4)
    inner = fr - fl - 2 * 1.6
    used = B[1]["w"] + B[2]["w"] + B[4]["w"] + g1 + g2
    assert used <= inner + 1e-9, f"figure 1: blocks need {used:.1f} mm, frame offers {inner:.1f} mm"
    extra = (inner - used) / 2
    g1 += extra
    g2 += extra
    x1 = fl + 1.6
    x2 = x1 + B[1]["w"] + g1
    x4 = x2 + B[2]["w"] + g2
    vgap = 4.0
    ytitle = ftop + 4.0
    y2 = ftop + 8.0
    y3 = y2 + B[2]["h"] + vgap
    ymid_23 = (y2 + y3 + B[3]["h"]) / 2
    pos = {1: (x1, ymid_23 - B[1]["h"] / 2), 2: (x2, y2), 3: (x2, y3), 4: (x4, ymid_23 - B[4]["h"] / 2)}
    ykey = y3 + B[3]["h"] + 4.2                      # arms key: two rows
    fbot = ykey + LH + 3.4
    # ---------------- panels b) and c)
    ph, gap_lab = 24.0, 9.0
    top_leg = fbot + 7.0
    top_b = top_leg + 13.5
    tops = [top_b + k * (ph + gap_lab) for k in range(len(FIG1))]
    H = tops[-1] + ph + 15.5
    fig = fig_mm(W2, H)
    cv = ax_mm(fig, 0, 0, W2, H)
    cv.set_xlim(0, W2)
    cv.set_ylim(H, 0)
    cv.axis("off")
    for s in cv.spines.values():
        s.set_visible(False)

    # frame and title of the combined arm (accent)
    cv.add_patch(FancyBboxPatch((fl, ftop), fr - fl, fbot - ftop, boxstyle="round,pad=0,rounding_size=2.2",
                                fc="#faf7fe", ec=COMBO, lw=1.6, zorder=0, gid="bg"))
    cv.text(x1, ytitle, "Training with synthetic + QRS-independent augmentation (combined arm)", ha="left",
            va="center", fontsize=8.5, fontweight="bold", color=COMBO)
    # blocks
    for k, b in B.items():
        x, y = pos[k]
        w, h = b["w"], b["h"]
        cv.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.4", fc=b["fill"],
                                    ec=b["edge"], lw=1.0, zorder=1, gid="cell"))
        cv.add_patch(Circle((x + pad + 1.9, y + 3.4), 1.9, fc=b["col"], ec="none", zorder=3, gid="cell"))
        cv.text(x + pad + 1.9, y + 3.45, str(k), ha="center", va="center", fontsize=8, fontweight="bold",
                color="white", gid="cell", zorder=4)
        cv.text(x + pad + 4.8, y + 3.45, b["title"], ha="left", va="center", fontsize=fs_t, fontweight="bold",
                color=b["col"], gid="cell", zorder=4)
        yb = y + hdr + (th + 1.4 if k < 4 else 0.0)
        ind = b.get("ind", [0.0] * len(b["body"]))
        for j, (s, i) in enumerate(zip(b["body"], ind)):
            cv.text(x + pad + i, yb + (j + 0.5) * LH, s, ha="left", va="center", fontsize=8, color=INK, gid="cell",
                    zorder=4)
        b["yb"] = yb
    # thumbnails
    (bx, by), b = pos[1], B[1]
    thumb(fig, bx + (b["w"] - b["tw"]) / 2, by + hdr, b["tw"], th, xc, yc)
    (bx, by), b = pos[2], B[2]
    thumb(fig, bx + pad, by + hdr, b["w"] - 2 * pad, th, xs_, ys_)
    (bx, by), b = pos[3], B[3]
    thumb(fig, bx + pad, by + hdr, b["w"] - 2 * pad, th, xa, ya, marks=(inserted, deleted))
    for j, (mk, col, ms) in enumerate((("v", AUG, 4.6), ("X", DISS, 4.4))):
        cv.plot(bx + pad + 1.2, b["yb"] + (j + 0.5) * LH, marker=mk, ms=ms, color=col, mec="white", mew=0.4,
                zorder=5, ls="")
    # network output: label strip (P, QRS, T per sample)
    (bx, by), b = pos[4], B[4]
    ys0 = b["yb"] + len(b["body"]) * LH + 1.4
    seq = ya[:330]
    tt = np.linspace(bx + pad, bx + b["w"] - pad, len(seq) + 1)
    cv.add_patch(Rectangle((bx + pad, ys0), b["w"] - 2 * pad, 3.0, fc="white", ec="none", zorder=2, gid="cell"))
    for cls, col in ((1, "#8fb6ea"), (2, "#e99a93"), (3, "#93cfa6")):
        for a, c in runs(seq == cls):
            cv.add_patch(Rectangle((tt[a], ys0), tt[c] - tt[a], 3.0, fc=col, ec="none", zorder=3, gid="cell"))
    cv.text(bx + pad, ys0 + 3.0 + 1.2 + LH / 2, "P / QRS / T labels", ha="left", va="center", fontsize=8,
            color=INK, gid="cell", zorder=4)
    # arrows: edge to edge
    (bx1, by1), (bx2, by2), (bx3, by3), (bx4, by4) = pos[1], pos[2], pos[3], pos[4]
    xs1 = bx1 + B[1]["w"]
    xsplit = xs1 + 3.5
    yc1 = by1 + B[1]["h"] / 2
    yc2, yc3 = by2 + B[2]["h"] / 2, by3 + B[3]["h"] / 2
    arrow(cv, [(xs1, yc1), (xsplit, yc1), (xsplit, yc2), (bx2, yc2)], INK2)
    arrow(cv, [(xs1, yc1), (xsplit, yc1), (xsplit, yc3), (bx2, yc3)], INK2)
    cv.text((xsplit + bx2) / 2, yc2 - 1.2, "p = 0.5", ha="center", va="bottom", fontsize=8, color=INK2)
    cv.text((xsplit + bx2) / 2, yc3 - 1.2, "p = 0.5", ha="center", va="bottom", fontsize=8, color=INK2)
    xe = bx2 + B[2]["w"]
    xmerge = bx4 - 3.5
    yc4 = by4 + B[4]["h"] / 2
    cv.plot([xe, xmerge, xmerge], [yc2, yc2, yc3], color=INK2, lw=1.3, solid_joinstyle="miter", zorder=2)
    cv.plot([xe, xmerge], [yc3, yc3], color=INK2, lw=1.3, solid_capstyle="butt", zorder=2)
    arrow(cv, [(xmerge, yc4), (bx4, yc4)], INK2)
    # arms key (same marks as figures 2-6); the combined arm first and in bold
    key = [("__s8combo", f"{L_COMBO}: blocks 2 and 3 on"), ("", f"{L_S1}: blocks 2 and 3 off"),
           ("__s7synth", f"{L_SYN}: block 2 on"), ("__s2dissoc", f"{L_AUG}: block 3 on, every crop real")]
    colx = [x1 + 1.0, x1 + 4.0 + (fr - fl) / 2]
    for j, (tag, txt) in enumerate(key):
        lab, col, mk, fill, *_ = ARMS[tag]
        xk, yk = colx[j % 2], ykey + (j // 2) * LH
        cv.plot(xk + 1.2, yk, marker=mk, ms=5.0 if mk != "D" else 5.2, mfc=fill, mec=col, mew=1.1, ls="", zorder=5)
        cv.text(xk + 3.4, yk, txt, ha="left", va="center", fontsize=8, color=COMBO_T if tag == "__s8combo" else INK,
                fontweight="bold" if tag == "__s8combo" else "normal")
    cv.text(W2 / 2, fbot + 1.6, "(a) Training pipeline of the combined arm", ha="center", va="top", fontsize=8,
            fontweight="bold", color=INK)

    # ---------------- panels b) and c): the augmentation on real training crops
    t = np.arange(CROP) / ecgio.FS
    axs = []
    for k, (rec, seed) in enumerate(FIG1):
        top = tops[k]
        ax = ax_mm(fig, 3.0, top, W2 - 6.0, ph, sharex=axs[0] if axs else None)
        axs.append(ax)
        xc_, yc_, xa_, ya_, del_, ins_ = crops[rec]
        lo_y, hi_y = min(xc_.min(), xa_.min()), max(xc_.max(), xa_.max())
        span = hi_y - lo_y
        y0, y1 = lo_y - 0.10 * span, hi_y + 0.30 * span
        label_shading(ax, t, ya_, y0, hi_y + 0.06 * span)
        ax.plot(t, xc_, color="#a3adb8", lw=1.5, zorder=2, solid_capstyle="round")
        ax.plot(t, xa_, color=INK, lw=0.8, zorder=3)
        mark_y = hi_y + 0.18 * span
        for a, b_, on_t in ins_:
            ax.plot([t[a], t[b_ - 1]], [hi_y + 0.08 * span] * 2, color=AUG, lw=1.5, solid_capstyle="round", zorder=4)
            ax.plot(t[(a + b_) // 2], mark_y, marker="v", ms=5, color=AUG, mec="white", mew=0.5, zorder=5)
        for a, b_ in del_:
            ax.plot([t[a], t[b_ - 1]], [hi_y + 0.08 * span] * 2, color=DISS, lw=1.5, solid_capstyle="round",
                    zorder=4)
            ax.plot(t[(a + b_) // 2], mark_y, marker="X", ms=4.8, color=DISS, mec="white", mew=0.5, zorder=5)
        n0, n1 = len(runs(yc_ == 1)), len(runs(ya_ == 1))
        last = k == len(FIG1) - 1
        sub = (f"({'bc'[k]}) LUDB training record {rec}  ·  P segments {n0} → {n1}  ·  "
               f"{len(ins_)} inserted ({sum(o for *_, o in ins_)} on a T wave), {len(del_)} deleted")
        cv.text(W2 / 2, top + ph + (11.5 if last else 2.2), sub, ha="center", va="top", fontsize=8, color=INK,
                fontweight="bold")
        ax.set_ylim(y0, y1)
        ax.set_xlim(0, t[-1])
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.grid(axis="x", color=GRID, lw=0.6, zorder=1)
        if not last:
            ax.tick_params(axis="x", labelbottom=False, length=0)
            ax.spines["bottom"].set_visible(False)
    axs[-1].set_xlabel("Time in crop (s)", labelpad=1.5)
    axs[-1].set_xticks(np.arange(0, 4.01, 0.5))
    h = [Patch(color=SH_P, label="P label"), Patch(color=SH_QRS, label="QRS label"), Patch(color=SH_T, label="T label"),
         Line2D([], [], color="#a3adb8", lw=1.8, label="Original signal"),
         Line2D([], [], color=INK, lw=1.0, label="Augmented signal"),
         Line2D([], [], color=AUG, marker="v", ms=5, lw=1.5, label="Inserted P (own same-lead template)"),
         Line2D([], [], color=DISS, marker="X", ms=4.8, lw=1.5, label="Deleted P (relabelled background)")]
    legend_mm(fig, h, top_leg, 3, handlelength=1.8)
    save(fig, 1)


# =========================================================== Figure 2: rhythm-group heatmap (P-peak F1)
S4 = {  # frozen rhythm-group F1 values (supplementary table S5; assertion only)
    "AF/AFL": dict(cnn_bilstm=91.37, cnn_bilstm__s2dissoc=89.64, deq=91.51, deq__s2dissoc=87.57, unet=91.38,
                   unet__s2dissoc=88.96, unet_kan=91.28, unet_kan__s2dissoc=90.63, wavelet=85.90),
    "AV block": dict(cnn_bilstm=75.65, cnn_bilstm__s2dissoc=87.19, deq=76.83, deq__s2dissoc=88.16, unet=76.11,
                     unet__s2dissoc=87.23, unet_kan=74.43, unet_kan__s2dissoc=90.10, wavelet=75.05),
    "Atrial ectopy": dict(cnn_bilstm=89.17, cnn_bilstm__s2dissoc=89.11, deq=87.39, deq__s2dissoc=88.94, unet=82.20,
                          unet__s2dissoc=85.37, unet_kan=83.43, unet_kan__s2dissoc=91.15, wavelet=90.42),
    "Nodal/SVTA": dict(cnn_bilstm=91.28, cnn_bilstm__s2dissoc=85.69, deq=88.97, deq__s2dissoc=86.16, unet=92.22,
                       unet__s2dissoc=88.17, unet_kan=91.59, unet_kan__s2dissoc=86.97, wavelet=81.47),
    "Paced/BBB/other": dict(cnn_bilstm=80.08, cnn_bilstm__s2dissoc=81.86, deq=80.65, deq__s2dissoc=85.70, unet=77.78,
                            unet__s2dissoc=79.21, unet_kan=77.87, unet_kan__s2dissoc=84.86, wavelet=87.36),
    "Ventricular ectopy": dict(cnn_bilstm=85.36, cnn_bilstm__s2dissoc=84.21, deq=81.78, deq__s2dissoc=84.50,
                               unet=79.98, unet__s2dissoc=82.68, unet_kan=80.52, unet_kan__s2dissoc=86.04,
                               wavelet=87.42),
}
COLS = [("AV block", "AV block"), ("Atrial ectopy", "Atrial\nectopy"), ("Ventricular ectopy", "Ventricular\nectopy"),
        ("AF/AFL", "AF / AFL"), ("Nodal/SVTA", "Nodal /\nSVTA"), ("Paced/BBB/other", "Paced /\nBBB / other")]
# rows per architecture (tag, label): baseline, synthetic, combined, QRS-independent, then the Aug + ... configurations
ROWS_F2 = {
    "unet": ["", "__s7synth", "__s8combo", "__s2dissoc"],
    "cnn_bilstm": ["", "__s7synth", "__s8combo", "__s2dissoc", "__s3pw", "__s3xdb", "__s4multi"],
    "transformer": ["", "__s7synth", "__s8combo", "__s2dissoc", "__s3xdb"],
    "unet_kan": ["", "__s7synth", "__s8combo", "__s2dissoc", "__s3pw", "__s3xdb", "__s4multi"],
    "deq": ["", "__s7synth", "__s8combo", "__s2dissoc", "__s3pw", "__s3xdb", "__s4multi"],
}
TAGLAB = {"": L_S1, "__s7synth": L_SYN, "__s8combo": L_COMBO, "__s2dissoc": L_AUG, "__s3pw": "Aug + P-sensitive loss",
          "__s3xdb": "Aug + QTDB", "__s4multi": "Aug + RDB + Multi-Expert"}


def label_style(tag):
    """Row-label style of an arm: the combined arm bold violet (accent), the single augmentations in their colours."""
    if tag == "__s8combo":
        return dict(color=COMBO_T, fontweight="bold")
    if tag == "__s2dissoc":
        return dict(color=AUG_T)
    if tag == "__s7synth":
        return dict(color=SYN_T, fontstyle="italic")
    return dict(color=INK)


def accent_tab(ax, x, yc, h, **kw):
    """Small violet tab that marks a row of the combined arm."""
    ax.add_patch(FancyBboxPatch((x, yc - h / 2), 1.0, h, boxstyle="round,pad=0,rounding_size=0.4", fc=COMBO,
                                ec="none", **kw))


def available(models, need_mech=False, fig=""):
    out = []
    for m in models:
        ok = records(m) is not None and (not need_mech or mech_rows(m) is not None)
        if ok:
            out.append(m)
        else:
            warn(f"{fig}: {m} not available yet, row skipped")
    return out


def fig2():
    blocks = [(None, [("wavelet", "Wavelet (no training)", "")])]
    for a, an in ARCH5:
        ms = available([a + tg for tg in ROWS_F2[a]], fig="Figure 2")
        items = [(m, TAGLAB[m[len(a):]], m[len(a):]) for m in ms]
        if items:
            blocks.append((an, items))
    vals = {}
    for _, items in blocks:
        for m, _, _ in items:
            for g, _ in COLS:
                v = f1(*counts(m, GROUPS[g]))
                vals[m, g] = v
                if m in A_COUNTS:
                    assert abs(v - f1(*a_counts(m, GROUPS[g]))) < 1e-9, (m, g)
                    nchk("Figure 2")
                if g in S4 and m in S4[g]:
                    assert abs(round(v, 2) - S4[g][m]) < 0.006, (g, m, v, S4[g][m])
    # ---- geometry (mm)
    pitch, hdr, bgap = 4.3, 3.9, 1.6
    labw = max(tw_mm(lab, 8, label_style(tag).get("fontweight", "normal")) for _, it in blocks for _, lab, tag in it)
    lab_r = 2.0 + labw                  # right edge of the variant labels
    x0 = lab_r + 2.6                    # first cell column (room for the accent tab)
    cw = (W2 - 1.0 - x0) / len(COLS)
    y = 15.5                            # top of the first row
    layout = []                         # (kind, text, y_centre, model, tag)
    for bi, (name, items) in enumerate(blocks):
        if bi:
            y += bgap
        if name:
            layout.append(("hdr", name, y + hdr / 2, None, None))
            y += hdr
        for m, lab, tag in items:
            layout.append(("row", lab, y + pitch / 2, m, tag))
            y += pitch
    y_end = y
    H = y_end + 15.0
    fig = fig_mm(W2, H)
    cv = ax_mm(fig, 0, 0, W2, H)
    cv.set_xlim(0, W2)
    cv.set_ylim(H, 0)
    cv.axis("off")
    vmin, vmax = 70, 100
    for kind, text, yc, m, tag in layout:
        if kind == "hdr":
            cv.text(1.0, yc + 0.15, text, ha="left", va="center", fontsize=8.5, fontweight="bold", color=INK)
            continue
        cv.text(lab_r, yc, text, ha="right", va="center", fontsize=8, **label_style(tag))
        if tag == "__s8combo":
            accent_tab(cv, lab_r + 0.7, yc, pitch * 0.86)
        for j, (g, _) in enumerate(COLS):
            v = vals[m, g]
            assert vmin <= v <= vmax, (m, g, v)
            c = HEAT((v - vmin) / (vmax - vmin))
            lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
            cv.add_patch(FancyBboxPatch((x0 + j * cw + 0.35, yc - pitch * 0.43), cw - 0.7, pitch * 0.86,
                                        boxstyle="round,pad=0,rounding_size=0.5", fc=c, ec="none", gid="cell"))
            cv.text(x0 + (j + 0.5) * cw, yc, f"{v:.0f}", ha="center", va="center", fontsize=8, gid="cell",
                    color="white" if lum < 0.45 else "#111111", fontweight="bold")
    # outline of the AV-block column (largest augmentation effect)
    first = min(yc for k, _, yc, _, _ in layout if k == "row")
    cv.add_patch(FancyBboxPatch((x0 + 0.05, first - pitch * 0.62), cw - 0.1, y_end - first + pitch * 0.62 + 0.35,
                                boxstyle="round,pad=0,rounding_size=0.8", fc="none", ec=INK, lw=1.2, ls=(0, (3, 2))))
    for j, (g, lab) in enumerate(COLS):
        cv.text(x0 + (j + 0.5) * cw, 8.6, lab, ha="center", va="bottom", fontsize=8, color=INK, fontweight="bold",
                linespacing=1.05)
        cv.text(x0 + (j + 0.5) * cw, 12.3, f"n = {len(GROUPS[g])}", ha="center", va="bottom", fontsize=8,
                color=INK2)
    # horizontal colour bar below the heatmap
    cbw = 60.0
    cbx = x0 + (W2 - 1.0 - x0 - cbw) / 2
    cax = ax_mm(fig, cbx, y_end + 4.0, cbw, 2.6)
    cax.imshow(np.linspace(vmin, vmax, 256)[None, :], aspect="auto", cmap=HEAT, extent=[vmin, vmax, 0, 1])
    cax.set_yticks([])
    cax.set_xticks([70, 80, 90, 100])
    cax.tick_params(axis="x", length=2, pad=1.5)
    for s in cax.spines.values():
        s.set_visible(False)
    fig.text(fx(fig, cbx - 2.5), fy(fig, y_end + 5.3), "P-peak F1 (%)", ha="right", va="center", fontsize=8,
             color=INK, fontweight="bold")
    save(fig, 2)


# =========================================================== Figure 3: AV-block records (dumbbells), five architectures
S2 = {  # frozen per-record counts (supplementary table S3; assertion only): detected / annotated, both leads
    "231": dict(wavelet=(379, 540), cnn_bilstm=(380, 540), cnn_bilstm__s2dissoc=(526, 540), unet=(366, 540),
                unet__s2dissoc=(532, 540), unet_kan=(377, 540), unet_kan__s2dissoc=(525, 540), deq=(380, 540),
                deq__s2dissoc=(531, 540)),
    "111": dict(wavelet=(271, 278), cnn_bilstm=(171, 278), cnn_bilstm__s2dissoc=(188, 278), unet=(206, 278),
                unet__s2dissoc=(186, 278), unet_kan=(175, 278), unet_kan__s2dissoc=(233, 278), deq=(201, 278),
                deq__s2dissoc=(208, 278)),
    "107": dict(wavelet=(51, 112), cnn_bilstm=(16, 112), cnn_bilstm__s2dissoc=(11, 112), unet=(0, 112),
                unet__s2dissoc=(13, 112), unet_kan=(1, 112), unet_kan__s2dissoc=(20, 112), deq=(1, 112),
                deq__s2dissoc=(2, 112)),
}


def se_rec(model, rec):
    k = f"MIT-BIH Arrhythmia Database:{rec}"
    tp, fn, _ = counts(model, [k])
    if model in A_COUNTS:
        assert (tp, fn) == tuple(A_COUNTS[model]["all_150"][k][:2]), (model, rec)
        nchk("Figure 3")
    return tp, tp + fn


def fig3():
    """Per AV-block record: baseline -> combined arm as the headline dumbbell (violet arrow, labelled), with the
    synthetic-only and QRS-independent-only arms as small recessive marks on a sub-line of the same architecture."""
    recs = [("231", "Record 231", "second-degree AV block", ""), ("111", "Record 111", "first-degree AV block,", "LBBB"),
            ("107", "Record 107", "complete AV block, paced", "")]
    archs = [(a, an) for a, an in ARCH5 if records(a) is not None]
    for a, an in ARCH5:
        if (a, an) not in archs:
            warn(f"Figure 3: {a} not available yet, row skipped")
    tags = ["__s7synth", "__s2dissoc", "__s8combo"]
    have = {a + tg: records(a + tg) is not None for a, _ in archs for tg in tags}
    for m, ok in have.items():
        if not ok:
            warn(f"Figure 3: {m} not available yet, mark skipped")
    labels = [an for _, an in archs]          # the wavelet method is reported in table 3, not drawn here
    left = 2.0 + max(tw_mm(s) for s in labels) + 2.0
    gap, right = 6.0, 1.5
    pw = (W2 - left - right - 2 * gap) / 3
    row = 8.6                                  # mm per row
    top = 14.0
    ph = len(labels) * row
    H = top + ph + 24.0
    fig = fig_mm(W2, H)
    xl = (-4, 104)
    dy_main, dy_syn, dy_aug = -0.20, 0.10, 0.32   # three sub-lines, so no mark can hide another
    for k, (rec, title, sub1, sub2) in enumerate(recs):
        ax = ax_mm(fig, left + k * (pw + gap), top, pw, ph)
        mm_per = pw / (xl[1] - xl[0])

        def label(lo_v, hi_v, yy, txt, **kw):
            need = (tw_mm(txt, 8, kw.get("fontweight", "normal")) + 1.6) / mm_per
            if lo_v - need >= xl[0] + 0.5:
                ax.text(lo_v - 0.9 / mm_per - 3.5, yy, txt, ha="right", va="center", fontsize=8, **kw)
            else:
                assert hi_v + need + 4 <= xl[1], (rec, txt)
                ax.text(hi_v + 0.9 / mm_per + 3.5, yy, txt, ha="left", va="center", fontsize=8, **kw)

        for m in S2[rec]:
            assert se_rec(m, rec) == S2[rec][m], (rec, m, se_rec(m, rec), S2[rec][m])
        n = se_rec(archs[0][0], rec)[1]
        for i, (a, an) in enumerate(archs):
            assert se_rec(a, rec)[1] == n
            b0 = 100 * np.divide(*se_rec(a, rec))
            v = {tg: 100 * np.divide(*se_rec(a + tg, rec)) for tg in tags if have[a + tg]}
            ym, ys, ya = i + dy_main, i + dy_syn, i + dy_aug
            # recessive marks: synthetic only, QRS-independent only
            if "__s7synth" in v:
                ax.plot(v["__s7synth"], ys, marker="s", ms=5.4, mfc=SYN_L, mec=SYN, mew=1.0, zorder=3, ls="")
            if "__s2dissoc" in v:
                ax.plot(v["__s2dissoc"], ya, marker="o", ms=3.6, color=AUG, mec="white", mew=0.4, zorder=4, ls="")
            # baseline ring above the combined-arm diamond, so it stays visible when the two values are close
            ax.plot(b0, ym, "o", ms=5.4, mfc="white", mec=STAGE1, mew=1.4, zorder=4)
            ax.plot(b0, ym, "o", ms=5.4, mfc="none", mec=STAGE1, mew=1.4, zorder=6)
            if "__s8combo" in v:
                bc = v["__s8combo"]
                if abs(bc - b0) >= 12:
                    ax.add_patch(FancyArrowPatch((b0, ym), (bc, ym), arrowstyle="-|>,head_length=3.0,head_width=2.2",
                                                 mutation_scale=1, lw=1.9, color=COMBO_M, shrinkA=4.0, shrinkB=4.8,
                                                 zorder=2))
                else:
                    ax.plot([b0, bc], [ym, ym], color=COMBO_M, lw=1.9, zorder=2, solid_capstyle="butt")
                ax.plot(bc, ym, marker="D", ms=6.2, color=COMBO, mec="white", mew=0.7, zorder=5, ls="")
                label(min(b0, bc), max(b0, bc), ym, f"{b0:.1f} → {bc:.1f}", color=COMBO_T, fontweight="bold")
            else:
                label(b0, b0, ym, f"{b0:.1f}", color=INK2)
        ax.set_xlim(*xl)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel("P-wave sensitivity (%)", labelpad=1.5)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_ylim(len(labels) - 0.45, -0.55)
        ax.set_yticks(range(len(labels)), labels if k == 0 else [""] * len(labels))
        for i in range(len(labels) - 1):
            ax.axhline(i + 0.5, color=GRID, lw=0.6, zorder=0)
        cx = left + k * (pw + gap) + pw / 2
        fig.text(fx(fig, cx), fy(fig, top + ph + 10.0), f"({'abc'[k]}) {title}", fontsize=8.5, fontweight="bold",
                 color=INK, ha="center", va="top")
        sub = sub1 + (f"\n{sub2} · n = {n} P" if sub2 else f"\nn = {n} P")
        fig.text(fx(fig, cx), fy(fig, top + ph + 14.2), sub, fontsize=8, color=INK, ha="center", va="top",
                 linespacing=1.1)
    h = [Line2D([], [], ls="-", lw=1.9, color=COMBO_M, marker="D", ms=6.2, mfc=COMBO, mec="white", mew=0.7,
                label=f"{L_S1} → {L_COMBO}"),
         Line2D([], [], ls="", marker="o", ms=5.4, mfc="white", mec=STAGE1, mew=1.4, label=L_S1),
         Line2D([], [], ls="", marker="s", ms=5.4, mfc=SYN_L, mec=SYN, mew=1.0, label=L_SYN),
         Line2D([], [], ls="", marker="o", ms=3.6, color=AUG, mec="white", mew=0.4, label=L_AUG)]
    lg = legend_mm(fig, h, 1.2, 2, columnspacing=2.4, handlelength=2.2)
    lg.get_texts()[0].set_fontweight("bold")
    lg.get_texts()[0].set_color(COMBO_T)
    save(fig, 3)


# =========================================================== Figure 4: coupled vs dissociated sensitivity
def timing_counts(m):
    """Detected / eligible reference P waves by timing class, per cohort source recording (sorted cohort keys)."""
    keys = sorted(SR.COH["all"])
    pos = {k: i for i, k in enumerate(keys)}
    out = {c: (np.zeros(len(keys)), np.zeros(len(keys))) for c in ("coupled", "dissociated")}
    for r in mech_rows(m):
        c = np.asarray(r["coupled"], bool)
        f = np.asarray(r["found"], bool)
        for cls, sel in (("coupled", c), ("dissociated", ~c)):
            out[cls][0][pos[r["subject"]]] += f[sel].sum()
            out[cls][1][pos[r["subject"]]] += sel.sum()
    fo, cc, _ = S7.events(m, "BUT")          # same definition as stage7_analysis / seed_replication
    assert out["coupled"][0].sum() == fo[cc].sum() and out["dissociated"][0].sum() == fo[~cc].sum()
    res = {}
    for cls, (tp, n) in out.items():
        idx = np.random.default_rng(0).integers(0, len(keys), (5000, len(keys)))
        num, den = tp[idx].sum(1), n[idx].sum(1)
        ok = den > 0
        lo, hi = np.percentile(100 * num[ok] / den[ok], [2.5, 97.5])
        res[cls] = dict(detected=int(tp.sum()), eligible=int(n.sum()), se=100 * tp.sum() / n.sum(), lo=lo, hi=hi)
    a = A_FIG4[A_FIG4.model == m].set_index("reference_group")
    if len(a):
        for cls in res:
            r, q = res[cls], a.loc[cls]
            assert (r["detected"], r["eligible"]) == (int(q.detected), int(q.eligible)), (m, cls)
            assert np.allclose([r["se"], r["lo"], r["hi"]], [q.sensitivity_pct, q.lower_95_pct, q.upper_95_pct],
                               rtol=0, atol=1e-9), (m, cls)
            nchk("Figure 4", 4)
    if m in A_T3:
        assert res["coupled"]["detected"] == A_T3[m]["c_hit"] and res["dissociated"]["detected"] == A_T3[m]["d_hit"]
        nchk("Figure 4", 2)
    return res


ROWS_F4 = {a: ["", "__s7synth", "__s8combo", "__s2dissoc"]
           for a, _ in ARCH5}


def fig4():
    blocks = [(None, [("wavelet", "Wavelet (no training)", "")])]
    for a, an in ARCH5:
        ms = available([a + tg for tg in ROWS_F4[a]], need_mech=True, fig="Figure 4")
        if ms:
            blocks.append((an, [(m, TAGLAB[m[len(a):]], m[len(a):]) for m in ms]))
    data = {m: timing_counts(m) for _, it in blocks for m, _, _ in it}
    n_c = {d["coupled"]["eligible"] for d in data.values()}
    n_d = {d["dissociated"]["eligible"] for d in data.values()}
    assert n_c == {10672} and n_d == {186}, (n_c, n_d)
    # ---- geometry: y in row units (1 unit = pitch mm)
    pitch, hdr, bgap = 5.0, 0.8, 0.3
    ys, hdrs, y = [], [], 0.0
    for bi, (name, items) in enumerate(blocks):
        if bi:
            y += bgap
        if name:
            hdrs.append((name, y - 0.5 + hdr / 2))
            y += hdr
        for it in items:
            ys.append((y, it))
            y += 1
    ylo, yhi = -0.55, ys[-1][0] + 0.55
    labw = max(tw_mm(lab, 8, label_style(tag).get("fontweight", "normal")) for _, it in blocks for _, lab, tag in it)
    axl = 2.0 + labw + 2.5
    rcol = tw_mm("found / total", 8, "bold") + 3.0
    axw = W2 - axl - rcol - 1.0
    top = 13.0
    axh = (yhi - ylo) * pitch
    H = top + axh + 11.5
    fig = fig_mm(W2, H)
    ax = ax_mm(fig, axl, top, axw, axh)
    tfy = blend(fig.transFigure, ax.transData)
    for yy, (m, lab, tag) in ys:
        g = data[m]
        if tag in ("__s2dissoc", "__s7synth", "__s8combo"):
            ax.add_patch(Rectangle((-2, yy - 0.5), 104, 1.0, fc={"__s2dissoc": BAND, "__s7synth": BAND_S,
                                   "__s8combo": BAND_C}[tag], ec="none", zorder=0, gid="bg"))
            if tag == "__s8combo":       # accent edge of the combined arm
                ax.add_patch(Rectangle((-2, yy - 0.5), 1.0, 1.0, fc=COMBO, ec="none", zorder=1, gid="bg"))
        for cls, col, mk, off in (("coupled", COUP, "o", -0.2), ("dissociated", DISS, "D", 0.2)):
            r = g[cls]
            ax.plot([r["lo"], r["hi"]], [yy + off] * 2, color=col, lw=1.3, alpha=0.55, solid_capstyle="round",
                    zorder=2)
            for e in (r["lo"], r["hi"]):
                ax.plot([e, e], [yy + off - 0.11, yy + off + 0.11], color=col, lw=0.9, alpha=0.75, zorder=2)
            ax.plot(r["se"], yy + off, marker=mk, ms=4.6 if mk == "o" else 4.2, color=col, mec="white", mew=0.6,
                    zorder=4)
        dd = g["dissociated"]
        st = label_style(tag)
        ax.text(1.0 + 2.0 / axw, yy, f"{dd['detected']} / {dd['eligible']}", transform=ax.get_yaxis_transform(),
                ha="left", va="center", fontsize=8, **st)
        ax.text(-2.5 / axw, yy, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8, **st)
    for name, yh in hdrs:
        ax.text(fx(fig, 1.0), yh, name, transform=tfy, ha="left", va="center", fontsize=8.5, fontweight="bold",
                color=INK)
    ax.text(1.0 + 2.0 / axw, ylo - 0.12, "Dissociated\nfound / total", transform=ax.get_yaxis_transform(),
            ha="left", va="bottom", fontsize=8, color=INK, fontweight="bold", linespacing=1.0)
    ax.set_yticks([])
    ax.set_ylim(yhi, ylo)
    ax.set_xlim(-2, 102)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("P-wave sensitivity (%), 95% source-record bootstrap interval", labelpad=1.5)
    h = [Line2D([], [], color=COUP, marker="o", ms=4.6, lw=1.3, label="QRS-coupled P (n = 10,672)"),
         Line2D([], [], color=DISS, marker="D", ms=4.2, lw=1.3, label="QRS-dissociated P (n = 186)")]
    legend_mm(fig, h, 1.5, 2, columnspacing=2.2)
    save(fig, 4)


# =========================================================== Figure 5: BUT PDB windows (U-Net-KAN)
def fig5():
    ev = pd.read_csv(A_EVENTS, dtype={"segment": str})
    panels = [("01", 40.0, 48.0, "Segment 01 · MIT-BIH 231 · second-degree AV block (2:1)"),
              ("03", 0.96, 8.96, "Segment 03 · MIT-BIH 107 · complete AV block, ventricular pacing")]
    rowdef = [("reference_coupled", "Reference, timing-coupled", INK),
              ("reference_dissociated", "Reference, timing-dissociated", DISS),
              ("baseline", f"U-Net-KAN, {L_S1.lower()}", "#7d8996"),
              ("augmented", f"U-Net-KAN, {L_AUG}", AUG)]
    tcol = {"reference_dissociated": DISS, "augmented": AUG_T}
    labw = max(tw_mm(l, 8, "bold") for _, l, _ in rowdef)
    axl = 2.0 + labw + 2.0
    axw = W2 - axl - 6.0
    eh, rh, blk = 25.0, 17.0, 58.0
    H = 2 * blk + 2.0
    fig = fig_mm(W2, H)
    for k, (seg, t0, t1, title) in enumerate(panels):
        top = 2.0 + k * blk
        s, _ = ecgio.read_ann(BUTPDB / f"{seg}.pwave")
        p = ecgio.to_fs(s, 360)
        w = np.sort(p[(p >= round(t0 * 250)) & (p < round(t1 * 250))])
        e = ev[ev.segment == seg]
        ref = np.sort(e[e["class"].str.startswith("reference")].sample_at_250_hz.values)
        assert np.array_equal(w, ref), (seg, w, ref)
        x, _ = ecgio.butpdb_lead(BUTPDB, seg, 0)
        a, b = int(round(t0 * 250)), int(round(t1 * 250))
        tt = np.arange(a, b + 1) / 250
        xs = x[a:b + 1]
        axe = ax_mm(fig, axl, top, axw, eh)
        axr = ax_mm(fig, axl, top + eh + 1.5, axw, rh, sharex=axe)
        lo, hi = xs.min(), xs.max()
        sp = hi - lo
        for tv in e[e["class"] == "reference_dissociated"].time_s.values:
            axe.axvspan(tv - 0.035, tv + 0.035, color=DISS, alpha=0.10, lw=0, zorder=0, gid="bg")
        axe.plot(tt, xs, color=INK, lw=0.8, zorder=3)
        for cls, col, mfc in (("reference_coupled", INK, "white"), ("reference_dissociated", DISS, DISS)):
            tv = e[e["class"] == cls].time_s.values
            yv = np.interp(tv, tt, xs)
            axe.plot(tv, yv + 0.17 * sp, ls="", marker="v", ms=4.4, color=col, mfc=mfc, mec=col if mfc == "white"
                     else "white", mew=0.8 if mfc == "white" else 0.5, zorder=4)
        axe.set_ylim(lo - 0.05 * sp, hi + 0.14 * sp)
        axe.axis("off")
        axe.set_xlim(t0, t1)
        for i, (cls, lab, col) in enumerate(rowdef):
            axr.axhline(i, color=GRID, lw=0.8, zorder=0)
            tv = e[e["class"] == cls].time_s.values
            axr.vlines(tv, i - 0.32, i + 0.32, color=col, lw=1.8, zorder=3, capstyle="round")
            axr.text(-2.0 / axw, i, lab, transform=axr.get_yaxis_transform(), ha="right", va="center", fontsize=8,
                     color=tcol.get(cls, INK),
                     fontweight="bold" if cls in ("reference_dissociated", "augmented") else None)
            axr.text(1 + 1.2 / axw, i, str(len(tv)), transform=axr.get_yaxis_transform(), ha="left", va="center",
                     fontsize=8, color=INK)
        axr.text(1 + 1.2 / axw, -0.62, "n", transform=axr.get_yaxis_transform(), ha="left", va="bottom", fontsize=8,
                 color=INK2, style="italic")
        axr.set_ylim(3.6, -0.6)
        axr.set_yticks([])
        axr.spines["left"].set_visible(False)
        axr.set_xlim(t0, t1)
        axr.set_xlabel("Time in segment (s)", labelpad=1.5)
        if seg == "03":
            assert len(e[e["class"].isin(["baseline", "augmented"])]) == 0
            axr.text(t0 + 0.5 * (t1 - t0), 2.5, "No U-Net-KAN P-peak detections in this window (either model)",
                     ha="center", va="center", fontsize=8, color=INK, style="italic")
        axr.set_xticks(np.arange(40, 48.01, 1) if seg == "01" else np.arange(1, 9, 1))
        fig.text(fx(fig, axl + axw / 2), fy(fig, top + eh + 1.5 + rh + 8.6), f"({'ab'[k]}) {title}", fontsize=8.5,
                 fontweight="bold", color=INK, ha="center", va="top")
    save(fig, 5)


# =========================================================== Figure 6: QRS-independent vs synthetic augmentation
def dis231(m):
    """Timing-dissociated P waves of source record 231 found by model m (stage7_analysis.events definition)."""
    fo, c, s231 = S7.events(m, "BUT")
    sel = ~c & s231
    found, n = int(fo[sel].sum()), int(sel.sum())
    assert n == 160, (m, n)
    if m in A_T3:
        assert found == A_T3[m]["hit_231"], (m, found, A_T3[m]["hit_231"])
        nchk("Figure 6")
    return 100 * found / n


def fig6(stage7=None):
    order = ["", "__s7synth", "__s8combo", "__s2dissoc"]
    conds = [(tg,) + ARMS[tg][:5] for tg in order]                    # tag, label, colour, marker, fill, line style
    off_a = {"": -0.33, "__s7synth": -0.11, "__s8combo": 0.11, "__s2dissoc": 0.33}
    lw_a = {tg: ARMS[tg][5] for tg in order}
    msz = {tg: (ARMS[tg][6], 2.8 if tg != "__s8combo" else 3.0) for tg in order}   # (seed-mean, single-seed) sizes
    sr = json.loads((RES / "seed_replication.json").read_text(encoding="utf8"))["endpoints"]
    va = {}
    for a, an in ARCH5:
        for tag, *_ in conds:
            seeds = []
            for s in (1, 2):
                m = SR.nm(a, tag, s)
                if (RES / "mechanism_detail" / f"{m}.pkl").exists() and mech_rows(m) is not None:
                    v = dis231(m)
                    if m in sr and sr[m].get("BUT_dis231_Se") is not None:
                        assert abs(sr[m]["BUT_dis231_Se"] - v) < 1e-9, m
                    seeds.append(v)
                else:
                    warn(f"Figure 6a: {m} not available yet")
            va[a, tag] = seeds
    s7 = Path(stage7) if stage7 else RES / "stage7.json"
    con = None
    if s7.exists():
        con = json.loads(s7.read_text(encoding="utf8"))["contrasts"]
        prim = json.loads((RES / "seed_replication.json").read_text(encoding="utf8"))["primary_seed_avg"]
        for a, _ in ARCH4:      # contrast A of the four original architectures = seed_replication primary_seed_avg
            x, y = con.get("A_aug_vs_stage1", {}).get(a), prim[a]
            if x is None:
                continue
            assert abs(x["diff"] - y["diff"]) < 1e-9 and np.allclose(x["CI95"], y["CI95"], atol=1e-9), a
    else:
        warn("Figure 6b: results/stage7.json not available yet, panel b skipped")
    two = con is not None
    # ---- geometry
    labw = max(tw_mm(an) for _, an in ARCH5)
    axl = 2.0 + labw + 2.5
    gap = 13.0
    pw = (W2 - axl - 4.5 - (gap if two else 0)) / (2 if two else 1)
    rowmm = 13.0
    top = 16.0
    axh = len(ARCH5) * rowmm
    H = top + axh + 15.5
    fig = fig_mm(W2, H)
    axa = ax_mm(fig, axl, top, pw, axh)
    ylim = (len(ARCH5) - 0.5, -0.5)
    for i, (a, an) in enumerate(ARCH5):
        axa.text(-2.5 / pw, i, an, transform=axa.get_yaxis_transform(), ha="right", va="center", fontsize=8,
                 color=INK)
        for tag, lab, col, mk, fill, ls in conds:
            v = va[a, tag]
            yy = i + off_a[tag]
            if len(v) == 2:
                mean = float(np.mean(v))
                axa.plot([0, mean], [yy, yy], color=col, lw=lw_a[tag], ls=ls, zorder=2 if tag == "__s8combo" else 1,
                         solid_capstyle="butt")
                axa.plot(mean, yy, marker=mk, ms=msz[tag][0], mfc=fill, mec=col if tag != "__s8combo" else "white",
                         mew=1.2 if tag != "__s8combo" else 0.7, zorder=3, ls="")
            elif v:
                warn(f"Figure 6a: {a}{tag} has one seed only; seed mark drawn, no seed mean")
            for sv in v:
                if tag == "__s8combo":   # white with violet edge: visible on the filled mean marker and on white
                    axa.plot(sv, yy, marker="o", ms=msz[tag][1], mfc="white", mec=COMBO, mew=0.6, zorder=4, ls="")
                else:
                    axa.plot(sv, yy, marker=mk, ms=msz[tag][1], color=S1_SEED if tag == "" else col,
                             mec="none", zorder=4, ls="")
    axa.set_xlim(-3, 103)
    axa.set_ylim(*ylim)
    axa.set_xticks([0, 25, 50, 75, 100])
    axa.set_yticks([])
    axa.grid(axis="x", color=GRID, lw=0.6)
    axa.set_axisbelow(True)
    axa.spines["left"].set_visible(False)
    axa.set_xlabel("Sensitivity, timing-dissociated P (%)", labelpad=1.5)
    fig.text(fx(fig, axl + pw / 2), fy(fig, top + axh + 10.0), "(a) Record 231, 160 dissociated P waves",
             fontsize=8.5, fontweight="bold", color=INK, ha="center", va="top")
    if two:
        axb = ax_mm(fig, axl + pw + gap, top, pw, axh)
        off_b = {"__s7synth": -0.24, "__s8combo": 0.0, "__s2dissoc": 0.24}
        lo_all, hi_all = [], []
        for key, tag in (("B_synth_vs_stage1", "__s7synth"), ("F_combo_vs_stage1", "__s8combo"),
                         ("A_aug_vs_stage1", "__s2dissoc")):
            _, lab, col, mk, fill, ls = [c for c in conds if c[0] == tag][0]
            if key not in con:
                warn(f"Figure 6b: contrast {key} not in stage7.json yet, skipped")
                continue
            for i, (a, _) in enumerate(ARCH5):
                if a not in con[key]:
                    warn(f"Figure 6b: contrast {key} has no {a} yet, skipped")
                    continue
                c = con[key][a]
                yy = i + off_b[tag]
                strong = tag == "__s8combo"
                axb.plot(c["CI95"], [yy, yy], color=col, lw=2.0 if strong else 1.2, ls=ls, zorder=3 if strong else 2,
                         solid_capstyle="butt")
                for e in c["CI95"]:
                    axb.plot([e, e], [yy - 0.07, yy + 0.07], color=col, lw=1.2 if strong else 0.9, zorder=2)
                axb.plot(c["diff"], yy, marker=mk, ms=msz[tag][0] - 0.6, mfc=fill if not strong else col,
                         mec=col if not strong else "white", mew=1.1 if not strong else 0.6, zorder=4, ls="")
                lo_all.append(c["CI95"][0])
                hi_all.append(c["CI95"][1])
        span = max(abs(min(lo_all)), abs(max(hi_all))) if lo_all else 4.0
        lim = np.ceil((span + 0.5) / 2) * 2
        axb.axvline(0, color=INK2, lw=0.8, zorder=1)
        axb.set_xlim(-lim, lim)
        axb.set_ylim(*ylim)
        axb.set_yticks([])
        axb.grid(axis="x", color=GRID, lw=0.6)
        axb.set_axisbelow(True)
        axb.spines["left"].set_visible(False)
        axb.set_xlabel("Change in pooled P-peak F1 vs baseline (pp)", labelpad=1.5)
        for i in range(len(ARCH5) - 1):
            axb.axhline(i + 0.5, color=GRID, lw=0.6, zorder=0)
        fig.text(fx(fig, axl + pw + gap + pw / 2), fy(fig, top + axh + 10.0), "(b) BUT PDB, 95% interval",
                 fontsize=8.5, fontweight="bold", color=INK, ha="center", va="top")
    for i in range(len(ARCH5) - 1):
        axa.axhline(i + 0.5, color=GRID, lw=0.6, zorder=0)
    arm = {c[0]: Line2D([], [], color=c[2], ls=c[5], lw=lw_a[c[0]], marker=c[3], ms=msz[c[0]][0], mfc=c[4],
                        mec=c[2] if c[0] != "__s8combo" else "white", mew=1.2 if c[0] != "__s8combo" else 0.7,
                        label=c[1]) for c in conds}
    h = [arm["__s8combo"], arm[""], arm["__s2dissoc"], arm["__s7synth"],          # columns: 2 + 2 + 2 entries
         Line2D([], [], ls="", marker="o", ms=6.6, mfc="white", mec=INK2, mew=1.0, label="Mean of seeds 1 and 2"),
         Line2D([], [], ls="", marker="o", ms=2.8, color=INK2, label="Individual seed")]
    lg = legend_mm(fig, h, 1.2, 3, handlelength=2.6, columnspacing=1.2)
    lg.get_texts()[0].set_fontweight("bold")
    lg.get_texts()[0].set_color(COMBO_T)
    save(fig, 6)


if __name__ == "__main__":
    warnings.simplefilter("error", UserWarning)      # e.g. a missing glyph falls back to another font: fail
    which = sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]
    for k in which:
        {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6}[k]()
    print("\nConsistency check (plotted values asserted equal to the frozen count files):")
    for f_, n_ in CHECKED.items():
        print(f"  {f_}: {n_} values")
    if SKIPPED:
        print("\nSkipped (not available yet):")
        for s in dict.fromkeys(SKIPPED):
            print("  -", s)
