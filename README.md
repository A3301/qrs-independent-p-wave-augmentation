# qrs-independent-p-wave-augmentation

Research code and data for combining QRS-independent P-wave augmentation with synthetic ECG augmentation in ECG
delineation (version 1.0.0).

The archive accompanies the article "Combining QRS-independent P-wave augmentation with synthetic ECG augmentation for
deep learning delineation in atrioventricular block and other pathological rhythms" by Ali Akdagli, Ali Yildiz,
Huseyin Yanik and Ahmet Celik (Mersin University). It contains the training and evaluation code, the analysis code,
the per-model evaluation outputs, the statistical source tables and the figure code. With the public databases listed
in `DATA_SOURCES.md` it reproduces every number, table and figure of the article and its supplementary material.

## Contents

| Folder / file | Content |
|---|---|
| `src/` | data loading, splits, models, augmentation, training, evaluation, statistics and the analysis scripts |
| `analysis/` | BUT PDB cohort metrics from source-record counts; reduction of the per-model record files |
| `figures/` | `make_figures.py` (figures 1-6) and its helpers; output goes to `figures/output/` |
| `configs/` | LUDB subject splits, chosen learning rates, BUT PDB cohort definition, Multi-Expert / ISP overlap list |
| `results/` | evaluation outputs of every trained model and the analysis outputs (source tables) |
| `DATA_SOURCES.md` | databases, versions, DOIs, licences and the expected folder layout |
| `THIRD_PARTY.md` | third-party code used by the synthetic ECG augmentation and how to obtain it |
| `LICENSE`, `LICENSES/GPL-3.0.txt` | MIT licence of the code; GPL-3.0 text for `src/synth_ecg.py` |
| `requirements.txt` | pinned Python packages (Python 3.12.10) |
| `CITATION.cff`, `.zenodo.json` | citation metadata |
| `SHA256SUMS.txt` | checksums of every file of the archive |

Model checkpoints and the raw databases are not part of the archive (see "Checkpoints" and `DATA_SOURCES.md`).

## Training arms and tags

Every trained model is named `<architecture><tag>`, with `__seed2` appended for training seed 2 (for example
`unet_kan__s8combo__seed2`). Architectures: `unet` (U-Net), `cnn_bilstm` (CNN-BiLSTM), `transformer` (Patch
Transformer), `unet_kan` (U-Net-KAN), `deq` (DEQ); further baselines `convkan`, `deq_unrolled` and `explicit_stack`.
The wavelet method is `wavelet`. The tags are short code identifiers; the `s<n>` prefix only records the order in which
the options were added to the code.

| Tag | Arm in the article | `src/train.py` options | Architectures | Training seeds |
|---|---|---|---|---|
| (none) | Baseline | `--lr <chosen> --tag lr<chosen>` | all eight | 1; 2 for the five main architectures |
| `__s2dissoc` | QRS-independent aug | `--dissoc 0.5` | five main | 1, 2 |
| `__s7synth` | Synthetic ECG aug | `--synth 0.5` | five main | 1, 2 |
| `__s8combo` | Synthetic + QRS-independent aug | `--synth 0.5 --dissoc 0.5` | five main | 1, 2 |
| `__s3pw` | P-sensitive loss | `--dissoc 0.5 --p_weight 3 --p_dice 0.5` | cnn_bilstm, unet_kan, deq | 1 |
| `__s3xdb` | Aug + QTDB | `--dissoc 0.5 --xdb_qtdb 4` | cnn_bilstm, unet_kan, deq, transformer | 1, 2 |
| `__s4multi` | Aug + RDB + Multi-Expert | `--dissoc 0.5 --multi 1` | cnn_bilstm, unet_kan, deq | 1, 2 |
| `__s5ins` | Components: insertion only | `--dissoc 0.5 --dissoc_mode insert` | unet_kan | 1 |
| `__s5del` | Components: deletion only | `--dissoc 0.5 --dissoc_mode delete` | unet_kan | 1 |
| `__s5sham` | Components: QRS-coupled control | `--dissoc 0.5 --dissoc_mode sham` | unet_kan | 1 |

Labels kept in the generated outputs so that they stay identical to the reported values:

- "Stage 1" (and keys such as `A_aug_vs_stage1`, `s1`) denotes the baseline arm.
- "Plan C" / `planC` denotes Aug + QTDB, and "Plan D" / `planD` denotes Aug + RDB + Multi-Expert.
- "synthetic aug (Ref. 12)" denotes the synthetic ECG augmentation of Jimenez-Perez et al. (2024).
- `stage7_analysis.py`, `stage7.json` and `stage7.md` are the names of the main analysis script and its outputs.
- In command lines, `final_eval.py` and the other evaluation scripts take `<arch>@<tag>~<seed>`
  (e.g. `cnn_bilstm@s2dissoc~2`); output files use `<arch>__<tag>__seed<seed>`.

## Reproduction

Run every command from the repository root. Each step reads the outputs of the previous steps; the deposited
`results/` folder already holds all outputs, so the analysis (step 5) and figure (step 6) steps can be run directly.

### 1. Environment

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Windows; .venv/bin/python on Linux/macOS
```

The results were produced with Python 3.12.10 on CPU (PyTorch CPU build).

### 2. Data

Download the databases listed in `DATA_SOURCES.md` from their publishers and unpack them in the layout given there
(default `data/raw/`; the environment variables `ECG_RAW_DIR` and `ECG_PROCESSED_DIR` point to other folders). Then
build the 250 Hz lead-sample caches in `data/processed/`:

```
python src/data.py                 # LUDB, QTDB, BUT PDB, MIT-BIH P-wave annotations
python src/extra_data.py           # RDB, Multi-Expert, ISP, Zhejiang
python src/splits.py               # prints the LUDB split of configs/splits.json
python src/label_alignment_audit.py
```

The synthetic ECG augmentation (`__s7synth`, `__s8combo`, figure 1) also needs the third-party generator described in
`THIRD_PARTY.md` under `third_party/`.

### 3. Training

Five-fold cross-validation on the 159 LUDB training subjects (`configs/splits.json`); one model per fold. The learning
rate of each architecture was chosen from {1e-3, 3e-3} on validation fold 0 and is stored in `configs/chosen_lr.json`;
the per-fold validation results are in `results/cv/`.

```
# baseline, e.g. U-Net (chosen learning rate 1e-3), folds 0-4, training seeds 1 and 2
python src/train.py --model unet --fold 0 --seed 1 --lr 1e-3 --tag lr1e-3 --threads 3
# training arms: tag without the leading "__" and the options of the arm table, e.g.
python src/train.py --model unet_kan --fold 0 --seed 1 --lr 3e-3 --tag s8combo --synth 0.5 --dissoc 0.5 --threads 3
```

All runs used 40 epochs of 60 steps, batch size 32 and the defaults of `src/train.py`. Checkpoints are written to
`experiments/checkpoints/<tag>_<arch>_f<fold>_s<seed>.pt`.

### 4. Evaluation

```
python src/final_eval.py --models unet,cnn_bilstm,unet_kan@s8combo,unet_kan@s8combo~2,...   # results/final/
python src/extra_eval.py unet,cnn_bilstm,unet_kan@s8combo,...                              # results/final_extra/ (Zhejiang, ISP)
python src/first_lead_eval.py wavelet,unet,...                                            # results/final_firstlead/
python src/coupling_detail.py wavelet,unet,...                                            # results/mechanism_detail/
python src/coupling_detail.py wavelet,unet,... --db pwave                                 # results/mechanism_detail_pwave/
python src/wavelet_baseline.py                                                            # results/baselines/, results/final/wavelet_records.pkl
python src/p_tol_secondary.py                                                             # results/p_tol50.json
python src/p_detections.py wavelet,unet,unet@s8combo~2,... --db both                    # results/p_detections/
```

The deposited per-model record files (`*_records.pkl`) are reduced to the parts read by the analyses
(`analysis/reduce_result_records.py`); their values are unchanged.

### 5. Analysis (source tables)

```
python src/stage7_analysis.py          # results/stage7.json, results/tables/stage7.md
python src/seed_replication.py         # results/seed_replication.json, results/tables/seed_replication.md
python src/aug_ablation.py             # results/aug_ablation.json, results/tables/aug_ablation.md
python src/record107.py                # results/record107.json, results/tables/record107.md
python src/dissociated_robustness.py   # results/dissociated_robustness.json (from results/p_detections/)
python src/protocol_matched_comparison.py   # results/published_comparison/Protocol_Matched_This_Study.json
python src/final_selection.py          # results/tables/final_selection.json, results/tables/final_selection.md
python src/coupling_statistics.py      # results/tables/coupling_statistics.md (BUT PDB)
python src/coupling_statistics.py pwave   # results/tables/coupling_statistics_pwave.md
python analysis/butpdb_cohort_metrics.py results/but_pdb   # BUT_PDB_Metrics.csv, *_Contrasts.json
```

The analysis outputs (`results/*.json`, `results/tables/*.md`, `results/but_pdb/*`) are the source tables of the
article: the results reported in its tables and text are read from them. On Windows, add `-X utf8` (e.g. `python -X utf8
src/stage7_analysis.py`) so that the console can print the Unicode table text.

### 6. Figures

```
python figures/make_figures.py            # all figures
python figures/make_figures.py 2 3 4 6    # figures that need only results/
```

Figures 2, 3, 4 and 6 are drawn from `results/` alone. Figure 1 also needs the LUDB records, `data/processed/ludb_fs250.pkl`
and the third-party generator, and figure 5 the BUT PDB records. The script checks every plotted value of the
models in the frozen count files (`results/but_pdb/`, `results/figure_data/`) and the layout of every figure.

## Article tables and figures

| Item | Script | Result file |
|---|---|---|
| Table 1 | (literature) | - |
| Table 2 | `src/data.py`, `src/extra_data.py`, `src/splits.py`, `src/label_alignment_audit.py` | `configs/splits.json`, `configs/me_isp_overlap.json`, `results/label_alignment_audit.json` |
| Table 3 | `analysis/butpdb_cohort_metrics.py`, `src/final_eval.py`, `src/wavelet_baseline.py` | `results/but_pdb/BUT_PDB_Metrics.csv` (rows `all`, 150 ms), `results/final/<model>.json` (`pwave_each_lead`, P_peak), `results/baselines/wavelet_neurokit_dwt.json` |
| Table 4 | `src/stage7_analysis.py` | `results/stage7.json` (`endpoints`: `BUT_*`, `PW_*`), `results/tables/stage7.md` |
| Table 5 | `src/stage7_analysis.py` | `results/stage7.json` (`endpoints`, `mcnemar`, `mcnemar_combo`), `results/tables/stage7.md` |
| Table 6 | `src/stage7_analysis.py` | `results/stage7.json` (`contrasts`, `zhejiang`), `results/tables/stage7.md` |
| Table 7 | `src/protocol_matched_comparison.py` (this study), `analysis/butpdb_cohort_metrics.py` | `results/published_comparison/Protocol_Matched_This_Study.json`, `results/published_comparison/Published_Comparison_Table.csv` (published rows) |
| Figure 1 | `figures/make_figures.py` (with `src/synth_ecg.py`, `figures/aug_trace.py`) | `figures/output/figure1.*` |
| Figure 2 | `figures/make_figures.py` | `results/final/<model>_records.pkl`, `results/but_pdb/BUT_PDB_Rhythm_Groups.json` |
| Figure 3 | `figures/make_figures.py` | `results/final/<model>_records.pkl`, `results/but_pdb/BUT_PDB_Source_Counts.json` |
| Figure 4 | `figures/make_figures.py` | `results/mechanism_detail/<model>.pkl`, `results/figure_data/Figure_4_Source_Counts.csv` |
| Figure 5 | `figures/make_figures.py` | `results/figure_data/Figure_5_Source_Events.csv`, BUT PDB records |
| Figure 6 | `figures/make_figures.py` | `results/stage7.json`, `results/seed_replication.json` |
| Table S1 | contrast definitions in `src/stage7_analysis.py`, `src/seed_replication.py`, `src/aug_ablation.py`, `src/final_selection.py` | - |
| Table S2 | `analysis/butpdb_cohort_metrics.py`, `src/final_eval.py` | `results/but_pdb/BUT_PDB_Arm_Contrasts.json`, `results/but_pdb/BUT_PDB_Metrics.csv`, `results/final/<arch>__s3pw.json` |
| Table S3 | `src/final_eval.py`, `figures/make_figures.py` (figure 3) | `results/final/<model>_records.pkl`, `results/but_pdb/BUT_PDB_Source_Counts.json` |
| Table S4 | `analysis/butpdb_cohort_metrics.py`, `src/p_tol_secondary.py`, `src/dissociated_robustness.py` (synthetic and combined arms, `f1_tol50`) | `results/but_pdb/BUT_PDB_Metrics.csv` (rows `all`/`no_overlap`, 50 ms), `results/p_tol50.json`, `results/final/<model>.json` |
| Table S5 | `figures/make_figures.py` (figure 2) | `results/final/<model>_records.pkl`, `results/but_pdb/BUT_PDB_Rhythm_Groups.json` |
| Table S6 | `src/dissociated_robustness.py` (`per_subject`), `src/coupling_statistics.py pwave` | `results/tables/coupling_statistics_pwave.md`, `results/mechanism_detail_pwave/<model>.pkl` |
| Table S7 | `src/dissociated_robustness.py` (`per_subject`), `src/coupling_statistics.py` | `results/tables/coupling_statistics.md`, `results/mechanism_detail/<model>.pkl` |
| Table S8 | `src/seed_replication.py`, `src/stage7_analysis.py` | `results/seed_replication.json`, `results/stage7.json`, `results/tables/seed_replication.md` |
| Table S9 | `src/aug_ablation.py` | `results/aug_ablation.json`, `results/tables/aug_ablation.md` |
| Table S10 | `src/record107.py` | `results/record107.json`, `results/tables/record107.md` |
| Table S11 | `src/final_eval.py` | `results/but_pdb/BUT_PDB_Rhythm_Subgroup_Counts.csv`, `results/final/<model>_records.pkl` |
| Table S12 | `src/stage7_analysis.py` | `results/stage7.json` (`per_lead_231`), `results/tables/stage7.md` |
| Table S13 | `src/dissociated_robustness.py` | `results/dissociated_robustness.json` (`references`, `models`) |
| Table S14 | `src/dissociated_robustness.py` | `results/dissociated_robustness.json` (`bootstrap`, `mcnemar_first_lead`) |
| Table S15 | `src/final_selection.py` | `results/tables/final_selection.json`, `results/tables/final_selection.md` |
| Table S16 | as Table 7 | as Table 7 |

`figures/numbers_from_results.py` reads the seed-dependent values of `results/stage7.json` and
`results/seed_replication.json` by architecture, arm and seed.

## Results folder

| Path | Content |
|---|---|
| `results/cv/` | per-fold training and validation logs (arguments, parameters, run time, validation F1) |
| `results/final/` | five-fold ensemble results on LUDB test, QTDB, BUT PDB and the MIT-BIH P-wave annotations (`<model>.json`) and per-subject counts (`<model>_records.pkl`) |
| `results/final_extra/` | Zhejiang and ISP results |
| `results/final_firstlead/` | first-lead P-peak results on BUT PDB and the MIT-BIH P-wave annotations; per-subject counts (`<model>_records.pkl`) of the models in table 7 |
| `results/p_detections/` | P-peak detections of every lead of BUT PDB and the MIT-BIH P-wave annotations for the baseline, QRS-independent, synthetic and combined arms (both seeds) and the wavelet method |
| `results/mechanism_detail/`, `results/mechanism_detail_pwave/` | per-P-wave detection and timing flags (BUT PDB, MIT-BIH P-wave annotations) |
| `results/baselines/` | wavelet method |
| `results/but_pdb/` | source-record counts of the 48-segment BUT PDB cohort and the metrics derived from them |
| `results/figure_data/` | frozen counts and event times plotted in figures 4 and 5 |
| `results/published_comparison/` | published P-wave detectors by database and evaluation protocol (tables 7 and S14) |
| `results/tables/` | analysis source tables (Markdown) |

`results/but_pdb/BUT_PDB_Source_Counts.json` (6.0 MB, the only file above 5 MB) is needed by
`analysis/butpdb_cohort_metrics.py` and by the consistency checks of figures 2 and 3. The files in `results/` cover
exactly the models reported in the article.

## Renamed files

| File in this archive | Working name |
|---|---|
| `src/coupling_statistics.py` | `revision_coupling.py` |
| `results/tables/coupling_statistics.md`, `coupling_statistics_pwave.md` | `revision_coupling.md`, `revision_coupling_pwave.md` |
| `figures/make_figures.py` | `make_figs_mep.py` |
| `figures/numbers_from_results.py` | `mep_numbers.py` |
| `analysis/butpdb_cohort_metrics.py` | `cohort48_metrics.py` |
| `results/published_comparison/Published_Comparison_Table.csv` | `Supplementary_Table_S5.csv` |
| `results/but_pdb/BUT_PDB_Rhythm_Subgroup_Counts.csv` | `Rhythm_Subgroup_Counts.csv` |

The renamed scripts were run from a copy of this archive and reproduce the deposited outputs.

## Checkpoints

The trained checkpoints (`experiments/checkpoints/`) are not included because of their size; they are available from
the corresponding author on request. Retraining with the commands above regenerates them; multithreaded CPU arithmetic
can introduce small numerical differences between runs.

## Licence

The code is released under the MIT licence (`LICENSE`), except `src/synth_ecg.py`, which contains a function copied
from GPL-3.0 code and is released under GPL-3.0-or-later (`LICENSES/GPL-3.0.txt`, `THIRD_PARTY.md`). The result files
(counts, statistics and tables in `results/`) are released under CC BY 4.0. The databases remain under the licences of
their publishers (`DATA_SOURCES.md`).

## Citation

Please cite the article and this archive (`CITATION.cff`).
