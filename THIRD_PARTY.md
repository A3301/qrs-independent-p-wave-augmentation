# Third-party code

## Synthetic ECG augmentation (arms `__s7synth`, `__s8combo`; figure 1)

`src/synth_ecg.py` draws synthetic training crops with the "switch and compose" generator of Jimenez-Perez et al.
(2024), Generalising electrocardiogram detection and delineation: training convolutional neural networks with synthetic
data augmentation, Front. Cardiovasc. Med. 11:1341786, https://doi.org/10.3389/fcvm.2024.1341786.

The generator is not redistributed here. Obtain it as follows (both repositories are licensed under GPL-3.0):

1. DelineatorSwitchAndCompose, https://github.com/guillermo-jimenez/DelineatorSwitchAndCompose,
   commit `783531f1c5697fa3992ead97e5f6ad0567a4deaa`, placed at `third_party/DelineatorSwitchAndCompose/`.
   `src/synth_ecg.py` loads `src/data.py` of this repository unmodified, with its default rule set.
2. sak, https://github.com/guillermo-jimenez/sak, commit `90abd224fec256a81bf8304e44572af3bfdc4202`. The generator
   needs only a few functions of this library; `src/synth_ecg.py` expects them in a minimal package
   `third_party/sak_shim/sak/` whose function bodies are verbatim copies from that commit:

   | File | Functions (copied from) |
   |---|---|
   | `third_party/sak_shim/sak/__init__.py` | `import sak.signal`, `import sak.data`, `import sak.data.augmentation` |
   | `third_party/sak_shim/sak/signal/__init__.py` | `flatten_along_axis`, `amplitude`, `abs_max`, `on_off_correction`, `signed_maxima`, `zero_crossings` (`sak/signal/__ops.py`) |
   | `third_party/sak_shim/sak/data/__init__.py` | `ball_scaling` (`sak/data/__ops.py`), plus `import sak.data.augmentation` |
   | `third_party/sak_shim/sak/data/augmentation/__init__.py` | `mixup` (`sak/data/augmentation/__ops.py`) |

   Each file keeps the imports its functions need (`numpy`, `typing`). The optional dependency `fleetfmt` of the
   generator is replaced by an empty module in `src/synth_ecg.py`, because only the unsupervised dataset class uses it.

Licence of `src/synth_ecg.py`: its function `_smooth` is copied verbatim from `train_multi.py` (`smooth`) of
DelineatorSwitchAndCompose, and the module runs the GPL-3.0 generator. The file is therefore licensed under
GPL-3.0-or-later (`LICENSES/GPL-3.0.txt`); the rest of the archive is MIT-licensed. Training without the synthetic
ECG augmentation and all analysis and figure scripts except figure 1 run without the third-party code.

## Wavelet method

The wavelet method (`src/wavelet_baseline.py`) calls `neurokit2.ecg_delineate(method="dwt")` of NeuroKit2
(MIT licence), installed from `requirements.txt`.

## Python packages

The packages in `requirements.txt` are installed from PyPI (PyTorch from the PyTorch package index) under their own
licences: NumPy, SciPy, pandas, Matplotlib, Pillow, psutil, PyWavelets and tabulate (BSD-style or similar permissive
licences), PyTorch (BSD-3-Clause), wfdb (MIT) and NeuroKit2 (MIT).
