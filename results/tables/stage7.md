### Seed-averaged BUT PDB P-peak F1 contrasts (48 segments, 43 source recordings; each lead, ±150 ms; 10,000 paired source-record draws; Holm within each comparison)

| Comparison | Architecture | ΔF1 seed 1 / seed 2 | mean ΔF1 [95% CI] | p (bootstrap) | p (Holm) |
|---|---|---|---|---|---|
| QRS-independent aug vs Stage 1 | U-Net | +1.13 / +0.15 | +0.64 [-2.29, +4.30] | 0.7954 | 1.0000 |
| QRS-independent aug vs Stage 1 | CNN–BiLSTM | +0.01 / -0.30 | -0.15 [-2.42, +2.21] | 0.8428 | 1.0000 |
| QRS-independent aug vs Stage 1 | U-Net-KAN | +3.91 / -0.10 | +1.90 [-0.79, +5.09] | 0.1920 | 0.7680 |
| QRS-independent aug vs Stage 1 | DEQ | +1.24 / +0.64 | +0.94 [-1.94, +4.17] | 0.5928 | 1.0000 |
| QRS-independent aug vs Stage 1 | Patch Transformer | -1.57 / -1.94 | -1.75 [-3.06, -0.55] | 0.0038 | 0.0190 |
| Synthetic aug vs Stage 1 | U-Net | +4.66 / +3.79 | +4.23 [+0.09, +8.95] | 0.0450 | 0.1352 |
| Synthetic aug vs Stage 1 | CNN–BiLSTM | +3.80 / +3.80 | +3.80 [+0.24, +7.97] | 0.0338 | 0.1352 |
| Synthetic aug vs Stage 1 | U-Net-KAN | +3.88 / +2.50 | +3.19 [-0.63, +7.49] | 0.1110 | 0.1656 |
| Synthetic aug vs Stage 1 | DEQ | +3.57 / +2.81 | +3.19 [-0.37, +7.14] | 0.0828 | 0.1656 |
| Synthetic aug vs Stage 1 | Patch Transformer | +4.24 / +3.19 | +3.71 [+1.15, +7.25] | 0.0018 | 0.0090 |
| QRS-independent aug vs synthetic aug | U-Net | -3.54 / -3.64 | -3.59 [-7.48, -0.48] | 0.0216 | 0.0864 |
| QRS-independent aug vs synthetic aug | CNN–BiLSTM | -3.80 / -4.09 | -3.95 [-8.40, -0.44] | 0.0236 | 0.0864 |
| QRS-independent aug vs synthetic aug | U-Net-KAN | +0.03 / -2.60 | -1.29 [-4.21, +1.14] | 0.3270 | 0.3270 |
| QRS-independent aug vs synthetic aug | DEQ | -2.34 / -2.16 | -2.25 [-5.71, +0.61] | 0.1322 | 0.2644 |
| QRS-independent aug vs synthetic aug | Patch Transformer | -5.81 / -5.13 | -5.47 [-9.31, -2.46] | 0.0000 | 0.0000 |
| Aug + QTDB vs Stage 1 | CNN–BiLSTM | +5.13 / +6.28 | +5.71 [+2.04, +10.11] | 0.0018 | 0.0036 |
| Aug + QTDB vs Stage 1 | U-Net-KAN | +8.23 / +5.85 | +7.04 [+3.33, +11.41] | 0.0000 | 0.0000 |
| Aug + QTDB vs Stage 1 | DEQ | +5.49 / +5.54 | +5.51 [+2.09, +9.21] | 0.0006 | 0.0018 |
| Aug + QTDB vs Stage 1 | Patch Transformer | +3.95 / +3.05 | +3.50 [+0.37, +7.59] | 0.0268 | 0.0268 |
| Aug + RDB + Multi-Expert vs Stage 1 | CNN–BiLSTM | +1.69 / +3.13 | +2.41 [+0.14, +4.98] | 0.0342 | 0.0342 |
| Aug + RDB + Multi-Expert vs Stage 1 | U-Net-KAN | +6.26 / +3.72 | +4.99 [+2.05, +8.40] | 0.0000 | 0.0000 |
| Aug + RDB + Multi-Expert vs Stage 1 | DEQ | +3.25 / +5.52 | +4.39 [+1.57, +7.63] | 0.0008 | 0.0016 |
| Synthetic + QRS-independent aug vs Stage 1 | U-Net | +4.48 / +2.64 | +3.56 [-0.96, +8.61] | 0.1384 | 0.2768 |
| Synthetic + QRS-independent aug vs Stage 1 | CNN–BiLSTM | +3.33 / +3.76 | +3.54 [-0.22, +7.78] | 0.0672 | 0.2016 |
| Synthetic + QRS-independent aug vs Stage 1 | U-Net-KAN | +3.64 / +2.63 | +3.13 [-0.96, +7.67] | 0.1472 | 0.2768 |
| Synthetic + QRS-independent aug vs Stage 1 | DEQ | +4.17 / +3.78 | +3.97 [+0.09, +8.14] | 0.0452 | 0.1808 |
| Synthetic + QRS-independent aug vs Stage 1 | Patch Transformer | +3.71 / +2.29 | +3.00 [+0.27, +6.64] | 0.0286 | 0.1430 |
| Synthetic + QRS-independent aug vs synthetic aug | U-Net | -0.18 / -1.15 | -0.67 [-2.05, +0.65] | 0.3252 | 0.9756 |
| Synthetic + QRS-independent aug vs synthetic aug | CNN–BiLSTM | -0.48 / -0.04 | -0.26 [-1.22, +0.57] | 0.5574 | 1.0000 |
| Synthetic + QRS-independent aug vs synthetic aug | U-Net-KAN | -0.24 / +0.13 | -0.05 [-1.05, +0.92] | 0.8932 | 1.0000 |
| Synthetic + QRS-independent aug vs synthetic aug | DEQ | +0.59 / +0.97 | +0.78 [-0.19, +1.80] | 0.1254 | 0.6270 |
| Synthetic + QRS-independent aug vs synthetic aug | Patch Transformer | -0.53 / -0.90 | -0.71 [-1.66, +0.22] | 0.1286 | 0.6270 |
| Synthetic + QRS-independent aug vs QRS-independent aug | U-Net | +3.35 / +2.49 | +2.92 [-0.08, +6.61] | 0.0566 | 0.1132 |
| Synthetic + QRS-independent aug vs QRS-independent aug | CNN–BiLSTM | +3.32 / +4.05 | +3.69 [+0.45, +7.84] | 0.0228 | 0.0912 |
| Synthetic + QRS-independent aug vs QRS-independent aug | U-Net-KAN | -0.27 / +2.73 | +1.23 [-1.20, +3.96] | 0.3360 | 0.3360 |
| Synthetic + QRS-independent aug vs QRS-independent aug | DEQ | +2.93 / +3.13 | +3.03 [+0.23, +6.46] | 0.0320 | 0.0960 |
| Synthetic + QRS-independent aug vs QRS-independent aug | Patch Transformer | +5.28 / +4.23 | +4.75 [+1.93, +8.59] | 0.0000 | 0.0000 |

### Seed-averaged Zhejiang mean(P onset, P offset) F1 contrasts (each lead, ±150 ms; 334 subjects; 10,000 paired subject draws; Holm within each comparison)

| Comparison | Architecture | ΔF1 seed 1 / seed 2 | mean ΔF1 [95% CI] | p (bootstrap) | p (Holm) |
|---|---|---|---|---|---|
| QRS-independent aug vs Stage 1 | U-Net | +0.13 / -1.93 | -0.90 [-1.94, +0.14] | 0.0866 | 0.0866 |
| QRS-independent aug vs Stage 1 | CNN–BiLSTM | -2.08 / -2.13 | -2.11 [-2.96, -1.28] | 0.0000 | 0.0000 |
| QRS-independent aug vs Stage 1 | U-Net-KAN | +0.33 / -5.15 | -2.41 [-3.48, -1.34] | 0.0000 | 0.0000 |
| QRS-independent aug vs Stage 1 | DEQ | -2.19 / -1.35 | -1.77 [-2.65, -0.83] | 0.0004 | 0.0008 |
| QRS-independent aug vs Stage 1 | Patch Transformer | -3.32 / -3.62 | -3.47 [-4.22, -2.69] | 0.0000 | 0.0000 |
| Synthetic aug vs Stage 1 | U-Net | +10.60 / +7.28 | +8.94 [+6.87, +11.26] | 0.0000 | 0.0000 |
| Synthetic aug vs Stage 1 | CNN–BiLSTM | +4.46 / +5.42 | +4.94 [+3.17, +7.03] | 0.0000 | 0.0000 |
| Synthetic aug vs Stage 1 | U-Net-KAN | +8.05 / +4.17 | +6.11 [+4.17, +8.38] | 0.0000 | 0.0000 |
| Synthetic aug vs Stage 1 | DEQ | +9.03 / +9.97 | +9.50 [+7.32, +11.94] | 0.0000 | 0.0000 |
| Synthetic aug vs Stage 1 | Patch Transformer | +9.70 / +11.44 | +10.57 [+8.84, +12.52] | 0.0000 | 0.0000 |
| QRS-independent aug vs synthetic aug | U-Net | -10.47 / -9.21 | -9.84 [-12.15, -7.86] | 0.0000 | 0.0000 |
| QRS-independent aug vs synthetic aug | CNN–BiLSTM | -6.55 / -7.55 | -7.05 [-9.22, -5.21] | 0.0000 | 0.0000 |
| QRS-independent aug vs synthetic aug | U-Net-KAN | -7.72 / -9.32 | -8.52 [-10.82, -6.56] | 0.0000 | 0.0000 |
| QRS-independent aug vs synthetic aug | DEQ | -11.22 / -11.32 | -11.27 [-13.63, -9.16] | 0.0000 | 0.0000 |
| QRS-independent aug vs synthetic aug | Patch Transformer | -13.02 / -15.06 | -14.04 [-15.89, -12.35] | 0.0000 | 0.0000 |
| Aug + QTDB vs Stage 1 | CNN–BiLSTM | -3.01 / -3.57 | -3.29 [-4.60, -2.03] | 0.0000 | 0.0000 |
| Aug + QTDB vs Stage 1 | U-Net-KAN | +1.71 / -2.48 | -0.39 [-1.79, +1.04] | 0.5782 | 0.5782 |
| Aug + QTDB vs Stage 1 | DEQ | +2.30 / +1.11 | +1.71 [+0.23, +3.26] | 0.0218 | 0.0654 |
| Aug + QTDB vs Stage 1 | Patch Transformer | -0.74 / -1.77 | -1.25 [-2.31, -0.13] | 0.0310 | 0.0654 |
| Aug + RDB + Multi-Expert vs Stage 1 | CNN–BiLSTM | -2.21 / -1.59 | -1.90 [-2.59, -1.20] | 0.0000 | 0.0000 |
| Aug + RDB + Multi-Expert vs Stage 1 | U-Net-KAN | +4.70 / -0.20 | +2.25 [+1.29, +3.40] | 0.0000 | 0.0000 |
| Aug + RDB + Multi-Expert vs Stage 1 | DEQ | -0.58 / +3.77 | +1.59 [+0.58, +2.77] | 0.0012 | 0.0012 |
| Synthetic + QRS-independent aug vs Stage 1 | U-Net | +10.29 / +7.52 | +8.90 [+6.88, +11.20] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs Stage 1 | CNN–BiLSTM | +3.64 / +4.48 | +4.06 [+2.22, +6.21] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs Stage 1 | U-Net-KAN | +8.33 / +4.15 | +6.24 [+4.28, +8.55] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs Stage 1 | DEQ | +8.79 / +9.33 | +9.06 [+6.86, +11.51] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs Stage 1 | Patch Transformer | +8.91 / +10.89 | +9.90 [+8.13, +11.85] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs synthetic aug | U-Net | -0.31 / +0.24 | -0.04 [-0.28, +0.21] | 0.7664 | 0.7664 |
| Synthetic + QRS-independent aug vs synthetic aug | CNN–BiLSTM | -0.82 / -0.95 | -0.88 [-1.17, -0.60] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs synthetic aug | U-Net-KAN | +0.28 / -0.02 | +0.13 [-0.14, +0.40] | 0.3514 | 0.7028 |
| Synthetic + QRS-independent aug vs synthetic aug | DEQ | -0.23 / -0.63 | -0.43 [-0.72, -0.16] | 0.0034 | 0.0102 |
| Synthetic + QRS-independent aug vs synthetic aug | Patch Transformer | -0.79 / -0.55 | -0.67 [-0.94, -0.40] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs QRS-independent aug | U-Net | +10.16 / +9.45 | +9.80 [+7.88, +12.06] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs QRS-independent aug | CNN–BiLSTM | +5.73 / +6.61 | +6.17 [+4.31, +8.35] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs QRS-independent aug | U-Net-KAN | +8.00 / +9.29 | +8.65 [+6.70, +10.94] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs QRS-independent aug | DEQ | +10.99 / +10.69 | +10.84 [+8.71, +13.21] | 0.0000 | 0.0000 |
| Synthetic + QRS-independent aug vs QRS-independent aug | Patch Transformer | +12.22 / +14.51 | +13.37 [+11.67, +15.21] | 0.0000 | 0.0000 |

### Timing-dissociated P waves detected (seed 1 / seed 2)

| Model | BUT PDB all dissociated | record 231 Se % | other records Se % | MIT-BIH P-wave 231 (30 min) found / n | coupled Se % (BUT PDB) |
|---|---|---|---|---|---|
| U-Net  | 9/186 / 9/186 | 0.6 / 0.6 | 30.8 / 30.8 | 164/1040 / 162/1040 | 74.4 / 75.9 |
| CNN–BiLSTM  | 9/186 / 7/186 | 0.6 / 0.6 | 30.8 / 23.1 | 163/1040 / 162/1040 | 77.9 / 75.8 |
| U-Net-KAN  | 9/186 / 10/186 | 1.2 / 0.6 | 26.9 / 34.6 | 166/1040 / 166/1040 | 74.5 / 77.5 |
| DEQ  | 7/186 / 7/186 | 0.6 / 0.6 | 23.1 / 23.1 | 162/1040 / 163/1040 | 76.2 / 75.4 |
| Patch Transformer  | 152/186 / 148/186 | 89.4 / 87.5 | 34.6 / 30.8 | 858/1040 / 878/1040 | 73.7 / 75.5 |
| U-Net + QRS-independent aug | 164/186 / 164/186 | 96.9 / 96.9 | 34.6 / 34.6 | 1009/1040 / 1010/1040 | 77.1 / 75.7 |
| CNN–BiLSTM + QRS-independent aug | 154/186 / 154/186 | 91.9 / 92.5 | 26.9 / 23.1 | 943/1040 / 920/1040 | 77.7 / 74.8 |
| U-Net-KAN + QRS-independent aug | 162/186 / 160/186 | 95.6 / 95.0 | 34.6 / 30.8 | 1009/1040 / 989/1040 | 81.1 / 77.7 |
| DEQ + QRS-independent aug | 161/186 / 161/186 | 96.9 / 96.9 | 23.1 / 23.1 | 1006/1040 / 1005/1040 | 78.7 / 78.0 |
| Patch Transformer + QRS-independent aug | 160/186 / 162/186 | 95.0 / 96.9 | 30.8 / 26.9 | 1003/1040 / 1000/1040 | 73.2 / 75.7 |
| U-Net + synthetic aug (Ref. 12) | 113/186 / 99/186 | 63.7 / 55.6 | 42.3 / 38.5 | 774/1040 / 714/1040 | 83.6 / 84.3 |
| CNN–BiLSTM + synthetic aug (Ref. 12) | 115/186 / 115/186 | 65.6 / 65.0 | 38.5 / 42.3 | 669/1040 / 675/1040 | 85.9 / 83.3 |
| U-Net-KAN + synthetic aug (Ref. 12) | 118/186 / 119/186 | 67.5 / 68.1 | 38.5 / 38.5 | 810/1040 / 753/1040 | 82.7 / 84.0 |
| DEQ + synthetic aug (Ref. 12) | 101/186 / 108/186 | 56.2 / 59.4 | 42.3 / 50.0 | 690/1040 / 697/1040 | 84.9 / 82.2 |
| Patch Transformer + synthetic aug (Ref. 12) | 166/186 / 152/186 | 96.2 / 90.0 | 46.2 / 30.8 | 999/1040 / 929/1040 | 82.3 / 81.9 |
| U-Net + synthetic + QRS-independent aug | 168/186 / 166/186 | 96.9 / 96.9 | 50.0 / 42.3 | 1020/1040 / 1021/1040 | 82.8 / 80.6 |
| CNN–BiLSTM + synthetic + QRS-independent aug | 164/186 / 164/186 | 96.9 / 95.6 | 34.6 / 42.3 | 1020/1040 / 1009/1040 | 84.5 / 83.5 |
| U-Net-KAN + synthetic + QRS-independent aug | 165/186 / 166/186 | 96.9 / 96.9 | 38.5 / 42.3 | 1017/1040 / 1020/1040 | 81.4 / 83.8 |
| DEQ + synthetic + QRS-independent aug | 166/186 / 167/186 | 96.2 / 96.9 | 46.2 / 46.2 | 1023/1040 / 1023/1040 | 85.2 / 84.0 |
| Patch Transformer + synthetic + QRS-independent aug | 168/186 / 165/186 | 96.9 / 96.9 | 50.0 / 38.5 | 1020/1040 / 1025/1040 | 83.1 / 81.5 |
| CNN–BiLSTM + aug + QTDB | 151/186 / 162/186 | 87.5 / 93.8 | 42.3 / 46.2 | 944/1040 / 966/1040 | 88.8 / 88.0 |
| U-Net-KAN + aug + QTDB | 166/186 / 168/186 | 95.0 / 96.9 | 53.8 / 50.0 | 1001/1040 / 1005/1040 | 89.5 / 89.1 |
| DEQ + aug + QTDB | 164/186 / 164/186 | 96.9 / 96.9 | 34.6 / 34.6 | 1013/1040 / 1011/1040 | 87.8 / 87.6 |
| Patch Transformer + aug + QTDB | 164/186 / 164/186 | 96.9 / 96.2 | 34.6 / 38.5 | 1004/1040 / 1001/1040 | 84.4 / 85.0 |

### Paired exact McNemar per training seed, dissociated events: QRS-independent aug vs synthetic aug (Holm over architectures within each seed)

| Architecture | Seed | BUT PDB: A only / synth only | p (Holm) | MIT-BIH P-wave: A only / synth only | p (Holm) |
|---|---|---|---|---|---|
| U-Net | 1 | 55 / 4 | 0.0000 | 247 / 12 | 0.0000 |
| U-Net | 2 | 69 / 4 | 0.0000 | 307 / 11 | 0.0000 |
| CNN–BiLSTM | 1 | 44 / 5 | 0.0000 | 292 / 18 | 0.0000 |
| CNN–BiLSTM | 2 | 45 / 6 | 0.0000 | 274 / 29 | 0.0000 |
| U-Net-KAN | 1 | 47 / 3 | 0.0000 | 210 / 11 | 0.0000 |
| U-Net-KAN | 2 | 46 / 5 | 0.0000 | 253 / 17 | 0.0000 |
| DEQ | 1 | 67 / 7 | 0.0000 | 326 / 10 | 0.0000 |
| DEQ | 2 | 62 / 9 | 0.0000 | 319 / 11 | 0.0000 |
| Patch Transformer | 1 | 3 / 9 | 0.1460 | 21 / 17 | 0.6271 |
| Patch Transformer | 2 | 13 / 3 | 0.0213 | 82 / 11 | 0.0000 |

### Paired exact McNemar per training seed, dissociated events: synthetic + QRS-independent aug vs synthetic aug (Holm over architectures within each seed)

| Architecture | Seed | BUT PDB: A only / synth only | p (Holm) | MIT-BIH P-wave: A only / synth only | p (Holm) |
|---|---|---|---|---|---|
| U-Net | 1 | 56 / 1 | 0.0000 | 248 / 2 | 0.0000 |
| U-Net | 2 | 68 / 1 | 0.0000 | 307 / 0 | 0.0000 |
| CNN–BiLSTM | 1 | 50 / 1 | 0.0000 | 355 / 4 | 0.0000 |
| CNN–BiLSTM | 2 | 51 / 2 | 0.0000 | 336 / 2 | 0.0000 |
| U-Net-KAN | 1 | 48 / 1 | 0.0000 | 208 / 1 | 0.0000 |
| U-Net-KAN | 2 | 49 / 2 | 0.0000 | 272 / 5 | 0.0000 |
| DEQ | 1 | 67 / 2 | 0.0000 | 334 / 1 | 0.0000 |
| DEQ | 2 | 60 / 1 | 0.0000 | 327 / 1 | 0.0000 |
| Patch Transformer | 1 | 3 / 1 | 0.6250 | 24 / 3 | 0.0000 |
| Patch Transformer | 2 | 13 / 0 | 0.0002 | 98 / 2 | 0.0000 |

### Secondary endpoints, mean (range) over seeds 1 and 2

| Model | BUT PDB P peak F1 | BUT PDB no overlap F1 | MIT-BIH P-wave F1 | LUDB mean 6 | Zhejiang P on/off | Zhejiang mean 6 | ISP P on/off |
|---|---|---|---|---|---|---|---|
| U-Net  | 84.69 (84.23–85.16) | 85.59 (84.93–86.24) | 88.59 (88.35–88.83) | 97.27 (97.19–97.35) | 83.58 (81.93–85.24) | 91.82 (91.28–92.36) | 95.47 (95.36–95.58) |
| CNN–BiLSTM  | 85.89 (85.22–86.56) | 86.60 (85.82–87.39) | 89.75 (89.59–89.92) | 97.46 (97.44–97.48) | 86.93 (86.52–87.34) | 92.99 (92.79–93.20) | 95.92 (95.77–96.06) |
| U-Net-KAN  | 85.32 (84.36–86.28) | 86.05 (84.92–87.17) | 89.26 (88.96–89.56) | 97.56 (97.50–97.62) | 86.22 (84.29–88.16) | 92.92 (92.19–93.65) | 95.48 (95.35–95.61) |
| DEQ  | 85.13 (84.89–85.37) | 85.99 (85.85–86.13) | 89.74 (89.60–89.88) | 97.58 (97.49–97.67) | 82.93 (82.69–83.17) | 92.20 (92.18–92.22) | 96.66 (96.62–96.70) |
| Patch Transformer  | 84.50 (83.95–85.04) | 84.71 (84.10–85.32) | 89.06 (88.97–89.14) | 96.61 (96.48–96.75) | 79.70 (79.16–80.23) | 89.01 (88.61–89.41) | 96.32 (96.30–96.34) |
| U-Net + QRS-independent aug | 85.33 (85.31–85.36) | 85.39 (85.38–85.40) | 90.50 (90.14–90.85) | 96.28 (96.25–96.31) | 82.68 (82.06–83.31) | 91.85 (91.68–92.02) | 94.45 (94.34–94.56) |
| CNN–BiLSTM + QRS-independent aug | 85.74 (84.93–86.56) | 85.65 (84.72–86.59) | 91.85 (91.68–92.02) | 96.87 (96.82–96.92) | 84.83 (84.39–85.26) | 92.46 (92.12–92.80) | 95.49 (95.38–95.60) |
| U-Net-KAN + QRS-independent aug | 87.22 (86.18–88.27) | 87.41 (86.26–88.56) | 91.40 (90.91–91.89) | 96.65 (96.49–96.82) | 83.82 (83.01–84.62) | 92.14 (92.14–92.15) | 94.96 (94.77–95.14) |
| DEQ + QRS-independent aug | 86.07 (85.54–86.61) | 86.46 (86.01–86.90) | 90.37 (90.33–90.41) | 96.78 (96.66–96.89) | 81.16 (80.97–81.34) | 91.61 (91.60–91.63) | 95.57 (95.57–95.57) |
| Patch Transformer + QRS-independent aug | 82.74 (82.39–83.10) | 83.06 (82.48–83.64) | 88.20 (87.90–88.50) | 95.88 (95.63–96.13) | 76.23 (75.54–76.92) | 87.59 (86.94–88.24) | 95.29 (95.23–95.34) |
| U-Net + synthetic aug (Ref. 12) | 88.92 (88.89–88.95) | 90.11 (90.02–90.21) | 92.57 (92.16–92.97) | 96.09 (96.03–96.15) | 92.52 (92.51–92.53) | 95.89 (95.84–95.95) | 95.42 (95.42–95.42) |
| CNN–BiLSTM + synthetic aug (Ref. 12) | 89.69 (89.02–90.36) | 90.30 (89.50–91.10) | 93.33 (93.09–93.57) | 96.45 (96.38–96.51) | 91.88 (91.81–91.95) | 95.63 (95.57–95.70) | 95.61 (95.53–95.69) |
| U-Net-KAN + synthetic aug (Ref. 12) | 88.51 (88.24–88.78) | 89.56 (89.11–90.00) | 92.12 (91.84–92.41) | 96.27 (96.25–96.29) | 92.33 (92.33–92.34) | 95.80 (95.77–95.83) | 95.05 (95.01–95.09) |
| DEQ + synthetic aug (Ref. 12) | 88.32 (87.70–88.94) | 89.17 (88.32–90.01) | 92.21 (91.96–92.46) | 96.12 (95.97–96.27) | 92.43 (92.19–92.66) | 95.98 (95.75–96.21) | 95.55 (94.79–96.32) |
| Patch Transformer + synthetic aug (Ref. 12) | 88.21 (88.19–88.23) | 88.66 (88.63–88.69) | 92.01 (91.84–92.18) | 95.63 (95.46–95.81) | 90.27 (89.94–90.60) | 93.62 (93.31–93.93) | 96.27 (96.19–96.35) |
| U-Net + synthetic + QRS-independent aug | 88.25 (87.80–88.71) | 88.69 (88.07–89.32) | 93.17 (92.95–93.40) | 95.74 (95.63–95.86) | 92.49 (92.22–92.75) | 95.84 (95.71–95.97) | 94.83 (94.71–94.94) |
| CNN–BiLSTM + synthetic + QRS-independent aug | 89.43 (88.98–89.88) | 89.74 (89.41–90.07) | 93.80 (93.72–93.89) | 96.05 (95.99–96.12) | 90.99 (90.99–91.00) | 95.36 (95.29–95.44) | 94.93 (94.78–95.08) |
| U-Net-KAN + synthetic + QRS-independent aug | 88.45 (88.00–88.90) | 88.99 (88.34–89.65) | 92.82 (92.60–93.03) | 95.65 (95.58–95.72) | 92.46 (92.31–92.62) | 95.86 (95.81–95.92) | 94.52 (94.51–94.52) |
| DEQ + synthetic + QRS-independent aug | 89.10 (88.67–89.53) | 89.63 (89.06–90.21) | 92.22 (92.17–92.26) | 96.04 (96.02–96.06) | 91.99 (91.96–92.03) | 96.07 (96.03–96.10) | 95.12 (95.03–95.20) |
| Patch Transformer + synthetic + QRS-independent aug | 87.50 (87.33–87.66) | 87.80 (87.57–88.03) | 91.75 (91.39–92.11) | 95.29 (95.15–95.44) | 89.60 (89.14–90.05) | 93.31 (93.07–93.54) | 95.06 (95.03–95.08) |
| CNN–BiLSTM + aug + QTDB | 91.60 (91.51–91.68) | 92.49 (92.29–92.70) | 93.53 (93.28–93.79) | 97.21 (97.16–97.26) | 83.64 (82.95–84.33) | 91.93 (91.63–92.23) | 95.64 (95.60–95.69) |
| U-Net-KAN + aug + QTDB | 92.36 (92.13–92.59) | 93.14 (92.96–93.31) | 93.89 (93.62–94.16) | 97.16 (97.07–97.25) | 85.84 (85.68–86.00) | 93.28 (93.20–93.37) | 95.48 (95.32–95.65) |
| DEQ + aug + QTDB | 90.64 (90.43–90.86) | 91.91 (91.79–92.03) | 92.47 (92.19–92.74) | 97.28 (97.06–97.51) | 84.64 (83.81–85.47) | 92.88 (92.54–93.22) | 96.21 (96.21–96.22) |
| Patch Transformer + aug + QTDB | 88.00 (87.90–88.09) | 89.20 (89.05–89.35) | 91.02 (90.87–91.16) | 96.00 (95.90–96.11) | 78.44 (77.40–79.49) | 88.20 (87.83–88.57) | 95.50 (95.48–95.53) |
