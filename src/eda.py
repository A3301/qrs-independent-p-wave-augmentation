"""Descriptive data summary of LUDB, QTDB, BUT PDB and MIT-BIH P-wave annotations.

Outputs
    results/eda/*.csv, results/eda/eda_summary.json
    figures/eda/*.png
Usage: python src/eda.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import wfdb  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annotations import orphan_brackets, parse_waves  # noqa: E402
from paths import BUTPDB, FIGURES, LUDB, LUDB_DATA, LUDB_LEADS, PWAVE, QTDB, RESULTS, records  # noqa: E402

OUT = RESULTS / "eda"
FIG = FIGURES / "eda"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)
COLORS = {"P": "#1f77b4", "QRS": "#d62728", "T": "#2ca02c", "U": "#9467bd"}
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 150, "font.size": 9})


# --------------------------------------------------------------------------- LUDB
def ludb() -> dict:
    recs = [r.split("/")[-1] for r in records(LUDB)]
    rows, dur_rows = [], []
    for r in recs:
        h = wfdb.rdheader(str(LUDB_DATA / r))
        comments = h.comments
        rhythm = next((c.split(":", 1)[1].strip().rstrip(".") for c in comments if c.startswith("Rhythm")), "")
        age = next((c.split(":", 1)[1].strip() for c in comments if c.startswith("<age>")), "")
        sex = next((c.split(":", 1)[1].strip() for c in comments if c.startswith("<sex>")), "")
        for lead in LUDB_LEADS:
            a = wfdb.rdann(str(LUDB_DATA / r), lead)
            syms = list(a.symbol)
            waves = parse_waves(a.sample, syms)
            cnt = Counter(w.kind for w in waves)
            complete = Counter(w.kind for w in waves if w.on is not None and w.off is not None)
            rows.append({
                "record": int(r), "lead": lead, "fs": h.fs, "sig_len": h.sig_len, "rhythm": rhythm,
                "age": age, "sex": sex,
                "n_P": cnt.get("P", 0), "n_QRS": cnt.get("QRS", 0), "n_T": cnt.get("T", 0),
                "n_P_complete": complete.get("P", 0), "n_QRS_complete": complete.get("QRS", 0),
                "n_T_complete": complete.get("T", 0),
                "orphan_brackets": orphan_brackets(syms),
                "first_ann_s": a.sample.min() / h.fs if len(a.sample) else np.nan,
                "last_ann_s": a.sample.max() / h.fs if len(a.sample) else np.nan,
                "peak_symbols": "".join(sorted(set(s for s in syms if s not in "()"))),
            })
            for w in waves:
                if w.on is not None and w.off is not None:
                    dur_rows.append({"record": int(r), "lead": lead, "kind": w.kind,
                                     "dur_ms": (w.off - w.on) * 1000 / h.fs,
                                     "on_to_peak_ms": (w.peak - w.on) * 1000 / h.fs})
    df = pd.DataFrame(rows)
    dur = pd.DataFrame(dur_rows)
    df.to_csv(OUT / "ludb_record_lead_table.csv", index=False)
    dur.to_csv(OUT / "ludb_wave_durations.csv", index=False)

    # Ordering consistency within a lead: P before QRS before T in each beat (checked as monotone peaks).
    meta = pd.read_csv(LUDB / "ludb.csv")
    meta.columns = [c.strip() for c in meta.columns]
    for c in meta.columns:
        if c != "ID":  # pandas>=3 uses 'str' dtype, so do not rely on dtype == object
            meta[c] = meta[c].fillna("").astype(str).str.strip().replace({"nan": ""})
    meta.to_csv(OUT / "ludb_diagnoses_clean.csv", index=False)

    rec = df.groupby("record").agg(rhythm=("rhythm", "first"), n_QRS_min=("n_QRS", "min"),
                                    n_QRS_max=("n_QRS", "max"), n_P_min=("n_P", "min"),
                                    n_P_max=("n_P", "max"), n_T_sum=("n_T", "sum"), n_P_sum=("n_P", "sum"))
    rec["leads_without_P"] = df.assign(z=df.n_P == 0).groupby("record")["z"].sum()
    rec.to_csv(OUT / "ludb_record_table.csv")

    def nonempty(col):
        return int((meta[col] != "").sum()) if col in meta else None

    summary = {
        "n_records": len(recs),
        "fs_values": sorted(df.fs.unique().tolist()),
        "sig_len_values": sorted(df.sig_len.unique().tolist()),
        "n_leads": len(LUDB_LEADS),
        "waves_total_all_leads": {k: int(df[f"n_{k}"].sum()) for k in ["P", "QRS", "T"]},
        "waves_complete_all_leads": {k: int(df[f"n_{k}_complete"].sum()) for k in ["P", "QRS", "T"]},
        "orphan_brackets_total": int(df.orphan_brackets.sum()),
        "peak_symbols_seen": sorted(set("".join(df.peak_symbols))),
        "lead_records_without_P": int((df.n_P == 0).sum()),
        "records_without_any_P": int((rec.n_P_sum == 0).sum()),
        "records_with_qrs_count_differing_across_leads": int((rec.n_QRS_min != rec.n_QRS_max).sum()),
        "annotated_span_s": {"first_ann_median": float(df.first_ann_s.median()),
                             "first_ann_min": float(df.first_ann_s.min()),
                             "last_ann_median": float(df.last_ann_s.median()),
                             "last_ann_max": float(df.last_ann_s.max())},
        "rhythm_counts": df.drop_duplicates("record").rhythm.value_counts().to_dict(),
        "sex_counts": df.drop_duplicates("record").sex.value_counts().to_dict(),
        "records_with_pacing": nonempty("Cardiac pacing"),
        "records_with_conduction_abn": nonempty("Conduction abnormalities"),
        "records_with_extrasystole": nonempty("Extrasystolies"),
        "subgroups_relevant_to_P": {
            "AF_or_flutter": int(meta.Rhythms.str.contains("fibrillation|flutter", case=False).sum()),
            "AV_block_any": int(meta["Conduction abnormalities"].str.contains("av block|av-block", case=False).sum()),
            "AV_block_I": int(meta["Conduction abnormalities"].str.contains(r"\bI degree av", case=False).sum()),
            "AV_block_III": int(meta["Conduction abnormalities"].str.contains("iii degree", case=False).sum()),
            "atrial_extrasystole": int(meta.Extrasystolies.str.contains("atrial", case=False).sum()),
            "ventricular_extrasystole": int(meta.Extrasystolies.str.contains("ventricular", case=False).sum()),
            "pacing": nonempty("Cardiac pacing"),
        },
        "records_without_any_P_by_rhythm": df.drop_duplicates("record").set_index("record").loc[
            rec.index[rec.n_P_sum == 0], "rhythm"].value_counts().to_dict(),
        "duration_ms_median_iqr": {
            k: [float(np.percentile(g.dur_ms, q)) for q in (25, 50, 75)] for k, g in dur.groupby("kind")},
    }

    # Figures --------------------------------------------------------------
    vc = df.drop_duplicates("record").rhythm.value_counts()
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.barh(vc.index[::-1], vc.values[::-1], color="#555")
    for i, v in enumerate(vc.values[::-1]):
        ax.text(v + 1, i, str(v), va="center")
    ax.set_xlabel("records")
    ax.set_title("LUDB rhythm distribution (n=200)")
    fig.tight_layout()
    fig.savefig(FIG / "ludb_rhythm_distribution.png")
    plt.close(fig)

    fig, axs = plt.subplots(1, 3, figsize=(9, 2.8))
    for ax, k in zip(axs, ["P", "QRS", "T"]):
        d = dur[dur.kind == k].dur_ms
        ax.hist(d, bins=60, color=COLORS[k])
        ax.set_title(f"LUDB {k} duration (all leads)")
        ax.set_xlabel("ms")
    fig.tight_layout()
    fig.savefig(FIG / "ludb_wave_durations.png")
    plt.close(fig)

    for r in ["1", "8"]:  # 1 = sinus bradycardia; second chosen below by rhythm
        pass
    examples = {"sinus": df[df.rhythm == "Sinus rhythm"].record.iloc[0],
                "af": df[df.rhythm == "Atrial fibrillation"].record.iloc[0]}
    for tag, r in examples.items():
        plot_ludb_record(str(r), tag)
    summary["example_records"] = {k: int(v) for k, v in examples.items()}
    return summary


def plot_ludb_record(r: str, tag: str) -> None:
    sig, fields = wfdb.rdsamp(str(LUDB_DATA / r))
    fs = fields["fs"]
    t = np.arange(sig.shape[0]) / fs
    fig, axs = plt.subplots(12, 1, figsize=(10, 14), sharex=True)
    for i, lead in enumerate(LUDB_LEADS):
        a = wfdb.rdann(str(LUDB_DATA / r), lead)
        ax = axs[i]
        ax.plot(t, sig[:, i], lw=0.6, color="k")
        for w in parse_waves(a.sample, list(a.symbol)):
            if w.on is not None and w.off is not None:
                ax.axvspan(w.on / fs, w.off / fs, color=COLORS[w.kind], alpha=0.25, lw=0)
            ax.plot(w.peak / fs, sig[w.peak, i], "v", ms=3, color=COLORS[w.kind])
        ax.set_ylabel(lead, rotation=0, labelpad=12)
        ax.tick_params(labelsize=7)
    axs[-1].set_xlabel("s")
    axs[0].set_title(f"LUDB record {r} ({tag}); shaded: P blue, QRS red, T green")
    fig.tight_layout()
    fig.savefig(FIG / f"ludb_example_{tag}_rec{r}.png")
    plt.close(fig)


# --------------------------------------------------------------------------- QTDB
POINTS = ["P_on", "P_peak", "P_off", "QRS_on", "QRS_peak", "QRS_off", "T_on", "T_peak", "T_off"]


def wave_points(waves):
    c = Counter()
    for w in waves:
        k = w.kind
        if k == "U":
            c["U"] += 1
            continue
        c[f"{k}_peak"] += 1
        if w.on is not None:
            c[f"{k}_on"] += 1
        if w.off is not None:
            c[f"{k}_off"] += 1
    return c


def qtdb_source(name: str, comments: list[str]) -> str:
    for c in comments:
        m = re.search(r"from record (\S+)", c)
        if m:
            return f"xform:{m.group(1)}"
    return ""


def qtdb() -> dict:
    recs = records(QTDB)
    rows = []
    for r in recs:
        h = wfdb.rdheader(str(QTDB / r))
        row = {"record": r, "fs": h.fs, "sig_len": h.sig_len, "duration_min": h.sig_len / h.fs / 60,
               "leads": "/".join(h.sig_name), "source": qtdb_source(r, h.comments),
               "prefix": re.match(r"sel([a-z]*\d?)", r).group(0),
               "has_q2c": (QTDB / f"{r}.q2c").exists(), "has_atr": (QTDB / f"{r}.atr").exists()}
        a = wfdb.rdann(str(QTDB / r), "q1c")
        syms = list(a.symbol)
        waves = parse_waves(a.sample, syms)
        c = wave_points(waves)
        for p in POINTS + ["U"]:
            row[f"q1c_{p}"] = c.get(p, 0)
        row["q1c_peak_symbols"] = "".join(sorted(set(s for s in syms if s not in "()")))
        row["q1c_orphans"] = orphan_brackets(syms)
        row["q1c_span_s"] = (a.sample.max() - a.sample.min()) / h.fs if len(a.sample) else 0
        row["q1c_first_s"] = a.sample.min() / h.fs if len(a.sample) else np.nan
        if row["has_q2c"]:
            b = wfdb.rdann(str(QTDB / r), "q2c")
            c2 = wave_points(parse_waves(b.sample, list(b.symbol)))
            for p in POINTS:
                row[f"q2c_{p}"] = c2.get(p, 0)
        if row["has_atr"]:
            at = wfdb.rdann(str(QTDB / r), "atr")
            row["atr_beats"] = len(at.sample)
            row["atr_symbols"] = "".join(sorted(set(at.symbol)))
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "qtdb_record_table.csv", index=False)
    summary = {
        "n_records": len(recs),
        "fs_values": sorted(df.fs.unique().tolist()),
        "duration_min_values": sorted(df.duration_min.round(2).unique().tolist()),
        "lead_name_counts": Counter("/".join(sorted(x.split("/"))) for x in df.leads).most_common(),
        "records_with_q2c": int(df.has_q2c.sum()),
        "records_with_atr": int(df.has_atr.sum()),
        "q1c_point_totals": {p: int(df[f"q1c_{p}"].sum()) for p in POINTS + ["U"]},
        "q1c_records_with_P": int((df.q1c_P_peak > 0).sum()),
        "q1c_records_without_P": df.loc[df.q1c_P_peak == 0, "record"].tolist(),
        "q1c_beats_per_record_min_median_max": [int(df.q1c_QRS_peak.min()), float(df.q1c_QRS_peak.median()),
                                                int(df.q1c_QRS_peak.max())],
        "q1c_orphans_total": int(df.q1c_orphans.sum()),
        "q1c_peak_symbols_seen": sorted(set("".join(df.q1c_peak_symbols))),
        "prefix_counts": df.prefix.str.replace(r"\d", "#", regex=True).value_counts().to_dict(),
        "q2c_point_totals": {p: int(df[f"q2c_{p}"].fillna(0).sum()) for p in POINTS} if "q2c_P_on" in df else {},
    }
    # Example plot
    r = "sel100"
    sig, f = wfdb.rdsamp(str(QTDB / r))
    a = wfdb.rdann(str(QTDB / r), "q1c")
    fs = f["fs"]
    s0 = int(a.sample.min()) - int(0.5 * fs)
    s1 = s0 + int(6 * fs)
    t = np.arange(s0, s1) / fs
    fig, axs = plt.subplots(2, 1, figsize=(10, 4), sharex=True)
    for i in range(2):
        axs[i].plot(t, sig[s0:s1, i], lw=0.7, color="k")
        axs[i].set_ylabel(f["sig_name"][i])
    for w in parse_waves(a.sample, list(a.symbol)):
        if w.peak < s0 or w.peak > s1:
            continue
        for ax in axs:
            if w.on is not None and w.off is not None:
                ax.axvspan(w.on / fs, w.off / fs, color=COLORS[w.kind], alpha=0.25, lw=0)
            elif w.off is not None:
                ax.axvline(w.off / fs, color=COLORS[w.kind], ls="--", lw=0.8)
            ax.axvline(w.peak / fs, color=COLORS[w.kind], lw=0.6)
    axs[0].set_title("QTDB sel100, q1c annotations (T: peak + offset only)")
    axs[1].set_xlabel("s")
    fig.tight_layout()
    fig.savefig(FIG / "qtdb_example_sel100.png")
    plt.close(fig)
    return summary


# --------------------------------------------------------------------------- BUT PDB
def parse_butpdb_readme() -> pd.DataFrame:
    rows = []
    for line in (BUTPDB / "README.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^(\d+)\s+'([^']*)'\s+(.+?)\s+(\d+)\s+\[(\d+),(\d+)\]\s+(\d+)\s*$", line)
        if m:
            rows.append({"record": f"{int(m.group(1)):02d}", "pathology": m.group(2).strip().rstrip(",").strip(),
                         "source_db": m.group(3).strip(), "source_record": m.group(4),
                         "seg_start": int(m.group(5)), "seg_end": int(m.group(6)),
                         "fs_readme": int(m.group(7))})
    return pd.DataFrame(rows)


def butpdb() -> dict:
    recs = [f"{int(r):02d}" for r in records(BUTPDB)]  # RECORDS lists '1', files are '01.*'
    meta = parse_butpdb_readme()
    rows = []
    for r in recs:
        h = wfdb.rdheader(str(BUTPDB / r))
        p = wfdb.rdann(str(BUTPDB / r), "pwave")
        q = wfdb.rdann(str(BUTPDB / r), "qrs")
        rows.append({"record": r, "fs": h.fs, "sig_len": h.sig_len, "duration_s": h.sig_len / h.fs,
                     "n_sig": h.n_sig, "sig_name": str(h.sig_name), "n_pwave": len(p.sample),
                     "pwave_symbols": "".join(sorted(set(p.symbol))), "n_qrs": len(q.sample),
                     "qrs_symbols": "".join(sorted(set(q.symbol))),
                     "p_per_qrs": len(p.sample) / max(len(q.sample), 1)})
    df = pd.DataFrame(rows).merge(meta, on="record", how="left")
    df.to_csv(OUT / "butpdb_record_table.csv", index=False)
    patho = Counter()
    for s in df.pathology.fillna(""):
        for tok in [t.strip() for t in s.split(",") if t.strip()]:
            patho[tok] += 1
    summary = {
        "n_records": len(recs),
        "fs_counts": df.fs.value_counts().to_dict(),
        "duration_s_values": sorted(df.duration_s.round(1).unique().tolist()),
        "fs_matches_readme": bool((df.fs == df.fs_readme).all()),
        "source_db_counts": df.source_db.value_counts().to_dict(),
        "n_pwave_total": int(df.n_pwave.sum()),
        "n_qrs_total": int(df.n_qrs.sum()),
        "pwave_symbols": sorted(set("".join(df.pwave_symbols))),
        "qrs_symbols": sorted(set("".join(df.qrs_symbols))),
        "records_without_P": df.loc[df.n_pwave == 0, "record"].tolist(),
        "pathology_token_counts": dict(patho.most_common()),
        "records_more_P_than_QRS": df.loc[df.n_pwave > df.n_qrs, "record"].tolist(),
    }
    for r in ["03", "44"]:
        plot_peak_only(BUTPDB, r, "pwave", "qrs", f"butpdb_example_{r}",
                       f"BUT PDB {r} ({df.set_index('record').pathology.get(r, '')})")
    return summary, df


def plot_peak_only(db, r, pext, qext, fname, title, start_s=None, span_s=8):
    sig, f = wfdb.rdsamp(str(db / r))
    fs = f["fs"]
    p = wfdb.rdann(str(db / r), pext)
    q = wfdb.rdann(str(db / r), qext) if qext else None
    s0 = int(start_s * fs) if start_s is not None else max(int(p.sample.min()) - int(fs), 0)
    s1 = min(s0 + int(span_s * fs), sig.shape[0])
    t = np.arange(s0, s1) / fs
    fig, axs = plt.subplots(sig.shape[1], 1, figsize=(10, 2 * sig.shape[1]), sharex=True)
    axs = np.atleast_1d(axs)
    for i, ax in enumerate(axs):
        ax.plot(t, sig[s0:s1, i], lw=0.7, color="k")
        ax.set_ylabel(f["sig_name"][i] or f"ch{i}")
        for s in p.sample[(p.sample >= s0) & (p.sample < s1)]:
            ax.axvline(s / fs, color=COLORS["P"], lw=0.9)
        if q is not None:
            for s in q.sample[(q.sample >= s0) & (q.sample < s1)]:
                ax.axvline(s / fs, color=COLORS["QRS"], lw=0.6, ls=":")
    axs[0].set_title(title + "  (blue: P peak, red dotted: QRS)")
    axs[-1].set_xlabel("s")
    fig.tight_layout()
    fig.savefig(FIG / f"{fname}.png")
    plt.close(fig)


# --------------------------------------------------------------------------- MIT-BIH P-wave
def pwave(but_df: pd.DataFrame) -> dict:
    recs = records(PWAVE)
    rows = []
    for r in recs:
        h = wfdb.rdheader(str(PWAVE / r))
        p = wfdb.rdann(str(PWAVE / r), "pwave")
        rr = np.diff(p.sample) / h.fs
        rows.append({"record": r, "fs": h.fs, "sig_len": h.sig_len, "duration_min": h.sig_len / h.fs / 60,
                     "leads": "/".join(h.sig_name), "n_pwave": len(p.sample),
                     "pwave_symbols": "".join(sorted(set(p.symbol))),
                     "first_p_s": p.sample.min() / h.fs, "last_p_s": p.sample.max() / h.fs,
                     "max_gap_s": float(rr.max()) if len(rr) else np.nan,
                     "header_comments": " | ".join(h.comments)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "pwave_record_table.csv", index=False)

    # Overlap with BUT PDB segments that come from the same MIT-BIH record
    ov = []
    mit = but_df[but_df.source_db == "MIT-BIH Arrhythmia Database"]
    for _, b in mit.iterrows():
        if b.source_record in recs:
            p = wfdb.rdann(str(PWAVE / b.source_record), "pwave")
            n_in = int(((p.sample >= b.seg_start) & (p.sample < b.seg_end)).sum())
            ov.append({"butpdb_record": b.record, "mitdb_record": b.source_record,
                       "seg_start": b.seg_start, "seg_end": b.seg_end, "pwave_ann_in_segment": n_in,
                       "butpdb_n_pwave": int(b.n_pwave)})
    ov = pd.DataFrame(ov)
    ov.to_csv(OUT / "butpdb_pwave_overlap.csv", index=False)
    summary = {
        "n_records": len(recs),
        "records": recs,
        "fs_values": sorted(df.fs.unique().tolist()),
        "duration_min_values": sorted(df.duration_min.round(2).unique().tolist()),
        "leads": df.leads.value_counts().to_dict(),
        "n_pwave_total": int(df.n_pwave.sum()),
        "pwave_symbols": sorted(set("".join(df.pwave_symbols))),
        "beat_annotations_atr_present": any((PWAVE / f"{r}.atr").exists() for r in recs),
        "butpdb_segments_from_same_mitdb_records": len(ov),
        "butpdb_segments_overlapping_pwave_annotations": int((ov.pwave_ann_in_segment > 0).sum()) if len(ov) else 0,
    }
    plot_peak_only(PWAVE, "207", "pwave", None, "pwave_example_207", "MIT-BIH P-wave annotations, record 207",
                   start_s=float(df.set_index("record").first_p_s["207"]) - 1)
    return summary


def main() -> None:
    summary = {"LUDB": ludb(), "QTDB": qtdb()}
    s_but, but_df = butpdb()
    summary["BUT_PDB"] = s_but
    summary["PWAVE"] = pwave(but_df)
    (OUT / "eda_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
