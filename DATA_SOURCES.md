# Data sources and licences

The archive contains no ECG signals and no complete reference annotation files. The files in `results/` hold counts,
statistics, per-subject detection flags and, in `results/figure_data/Figure_5_Source_Events.csv`, the BUT PDB reference
P-peak times of the two windows shown in figure 5. Obtain the databases from their publishers and place them as shown
below (default root `data/raw/`, or the folder given by the environment variable `ECG_RAW_DIR`).

| Database | Version / source | Licence | Role | Folder under `data/raw/` |
|---|---|---|---|---|
| Lobachevsky University Electrocardiography Database (LUDB); Kalyakulina et al. 2020, https://doi.org/10.1109/access.2020.3029211 | PhysioNet, version 1.0.1, https://physionet.org/content/ludb/1.0.1/ | ODC-By 1.0 | training (159 subjects, five folds), internal test (41 subjects) | `ludb_1.0.1/extracted/lobachevsky-university-electrocardiography-database-1.0.1/` |
| QT Database (QTDB); Laguna, Mark, Goldberger and Moody 1997 | PhysioNet, version 1.0.0, https://doi.org/10.13026/C24K53 | ODC-By 1.0 | external test; training data of the Aug + QTDB arm (77 records without MIT-BIH or SVDB provenance) | `qtdb_1.0.0/extracted/qt-database-1.0.0/` |
| Brno University of Technology ECG Signal Database with Annotations of P Wave (BUT PDB); Saclova et al. 2022 | PhysioNet, version 1.0.0, https://doi.org/10.13026/hwvj-5b53 | CC BY 4.0 | external test (48 segments from 43 source recordings) | `but-pdb_1.0.0/extracted/brno-university-of-technology-ecg-signal-database-with-annotations-of-p-wave-but-pdb-1.0.0/` |
| MIT-BIH Arrhythmia Database P-Wave Annotations; Nemcova, Smisek, Vitek and Smital 2018 | PhysioNet, version 1.0.0, https://doi.org/10.13026/6d61-fn14 | ODC-By 1.0 (see the project page) | development set for the configuration choice; 30-min annotation of record 231 | `pwave_1.0.0/extracted/mit-bih-arrhythmia-database-p-wave-annotations-1.0.0/` |
| MIT-BIH Arrhythmia Database (`.atr` and `.hea` of records 100, 101, 103, 106, 117, 119, 122, 207, 214, 222, 223, 231); Moody and Mark 2001 | PhysioNet, version 1.0.0, https://physionet.org/content/mitdb/1.0.0/ | ODC-By 1.0 | reference beat annotations for the QRS timing classes of the P-wave annotations | `mitdb_atr/` |
| Zhejiang PVC/VT database, labels (P, QRS, T); Jimenez-Perez 2021 | figshare, https://doi.org/10.6084/m9.figshare.14035196.v1 | CC BY 4.0 | held-out external test (334 subjects) | `extra/ZJ_labels/{P,QRS,T}.csv` |
| Zhejiang PVC/VT database, signals (noise-reduced release); Zheng et al. 2020, https://doi.org/10.1038/s41597-020-0440-8 | figshare, https://doi.org/10.6084/m9.figshare.9249305.v1 (PVCVTECGData.zip); https://doi.org/10.6084/m9.figshare.9248786.v1 (Diagnosis.xlsx) | CC0 | held-out external test | `extra/ZJ_signals/extracted/PVCVTECGData/` |
| Resting ECG Segmentation Dataset (RDB); Liu, Zhang and Lin 2026 | figshare, https://doi.org/10.6084/m9.figshare.28892186.v4 (dataset.zip, rdb_chapman_mapping.xlsx) | CC BY 4.0 | training data of the Aug + RDB + Multi-Expert arm | `extra/RDB/extracted/{dat_csv,ann_txt}/` |
| Multi-Expert ECG delineation dataset; Avetisyan et al. 2026 | Zenodo, https://doi.org/10.5281/zenodo.24021589 | CC BY-NC 4.0 | training data of the Aug + RDB + Multi-Expert arm | `extra/MultiExpert/extracted/ecg_dataset/` |
| ISP ECG delineation dataset; Avetisyan et al. 2025 | Zenodo, https://doi.org/10.5281/zenodo.14679837 | CC BY-ND 4.0 | external test | `extra/ISP/extracted/isp_delineation_dataset/` |

PhysioNet databases: Goldberger et al. 2000, PhysioBank, PhysioToolkit, and PhysioNet, Circulation 101(23):e215-e220.

## Processing

`src/data.py` and `src/extra_data.py` read the records, resample them to 250 Hz and write lead-sample caches to
`data/processed/` (or `ECG_PROCESSED_DIR`). Multi-Expert records that also occur in ISP are excluded from training
(`configs/me_isp_overlap.json`). BUT PDB annotations were resampled to 250 Hz for matching. The BUT PDB cohort and its
rhythm groups follow the database README (`configs/butpdb_cohort48.json`, `results/but_pdb/BUT_PDB_Rhythm_Groups.json`).

## Derived files

- `results/but_pdb/`, `results/figure_data/`: counts, statistics and figure events derived from BUT PDB (CC BY 4.0)
  and from the model detections on it.
- `results/published_comparison/Published_Comparison_Table.csv`: results reported in the cited articles, with the
  evaluation protocol of each comparison; attribution follows the reference given in each row.
- All other files in `results/`: evaluation outputs of the trained models and the wavelet method.
