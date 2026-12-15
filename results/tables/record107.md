### Complete AV block with ventricular pacing (BUT PDB record 03, from MIT-BIH 107; 56 annotated P waves per lead, 2 leads)

All annotated P waves are non-conducted (complete block). Se: share detected within ±150 ms. McNemar: exact, same P waves, against the Stage-1 model of the same architecture and seed.

| Model | Se lead 1 | Se lead 2 | Se both leads (n = 112) | vs Stage 1: n10 / n01, p |
|---|---|---|---|---|
| Wavelet (Stage 1) | 91.1 | 0.0 | 45.5 | – |
| U-Net (Stage 1) | 0.0 | 0.0 | 0.0 | – |
| CNN–BiLSTM (Stage 1) | 26.8 | 1.8 | 14.3 | – |
| Transformer (Stage 1) | 0.0 | 0.0 | 0.0 | – |
| U-Net-KAN (Stage 1) | 1.8 | 0.0 | 0.9 | – |
| DEQ (Stage 1) | 1.8 | 0.0 | 0.9 | – |
| U-Net + augmentation | 0.0 | 23.2 | 11.6 | 13 / 0, 0.00024 |
| CNN–BiLSTM + augmentation | 7.1 | 12.5 | 9.8 | 7 / 12, 0.36 |
| U-Net-KAN + augmentation | 10.7 | 25.0 | 17.9 | 20 / 1, 2.1e-05 |
| DEQ + augmentation | 1.8 | 1.8 | 1.8 | 2 / 1, 1 |
| U-Net-KAN + insertion only | 5.4 | 35.7 | 20.5 | 23 / 1, 3e-06 |
| U-Net-KAN + deletion only | 28.6 | 0.0 | 14.3 | 15 / 0, 6.1e-05 |
| U-Net-KAN + QRS-coupled sham | 5.4 | 0.0 | 2.7 | 3 / 1, 0.62 |
| CNN–BiLSTM + aug + QTDB (Plan C) | 57.1 | 100.0 | 78.6 | 72 / 0, 4.2e-22 |
| U-Net-KAN + aug + QTDB (Plan C) | 55.4 | 92.9 | 74.1 | 82 / 0, 4.1e-25 |
| DEQ + aug + QTDB (Plan C) | 51.8 | 94.6 | 73.2 | 81 / 0, 8.3e-25 |
| CNN–BiLSTM + aug + multi-source (Plan D) | 8.9 | 23.2 | 16.1 | 13 / 11, 0.84 |
| U-Net-KAN + aug + multi-source (Plan D) | 16.1 | 87.5 | 51.8 | 58 / 1, 2.1e-16 |
| DEQ + aug + multi-source (Plan D) | 0.0 | 33.9 | 17.0 | 19 / 1, 4e-05 |
| CNN–BiLSTM + aug + C + D | 57.1 | 94.6 | 75.9 | 69 / 0, 3.4e-21 |
| U-Net-KAN + aug + C + D | 53.6 | 98.2 | 75.9 | 84 / 0, 1e-25 |
| U-Net-KAN (Stage 1), seed 2 | 0.0 | 0.0 | 0.0 | – |
| U-Net-KAN + augmentation, seed 2 | 0.0 | 46.4 | 23.2 | 26 / 0, 3e-08 |
| U-Net-KAN + aug + multi-source (Plan D), seed 2 | 7.1 | 64.3 | 35.7 | 40 / 0, 1.8e-12 |
| Transformer + aug + QTDB (Plan C) | 1.8 | 19.6 | 10.7 | 12 / 0, 0.00049 |
| U-Net + synthetic + QRS-independent aug | 53.6 | 1.8 | 27.7 | 31 / 0, 9.3e-10 |
| CNN–BiLSTM + synthetic + QRS-independent aug | 44.6 | 5.4 | 25.0 | 13 / 1, 0.0018 |
| Transformer + synthetic + QRS-independent aug | 80.4 | 0.0 | 40.2 | 45 / 0, 5.7e-14 |
| U-Net-KAN + synthetic + QRS-independent aug | 51.8 | 8.9 | 30.4 | 33 / 0, 2.3e-10 |
| DEQ + synthetic + QRS-independent aug | 51.8 | 14.3 | 33.0 | 36 / 0, 2.9e-11 |
