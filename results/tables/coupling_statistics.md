### Subject-aware statistics for QRS-dissociated P waves (BUT PDB, ±150 ms)

Se: sensitivity for dissociated P waves, variant vs Stage 1 (same architecture). McNemar: exact, on the same P waves (n10 = found only by the variant, n01 = only by Stage 1). Sign test over subjects with ≥ 1 dissociated P. CI: subject-cluster bootstrap of the Se difference.

#### all leads, all subjects

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 188 (12) | 4.8 → 87.2 | 156 / 1 | 1.7e-45 | 3/1 (0.62) | -6.2 to +92.5 |
| cnn_bilstm__s2dissoc | 188 (12) | 4.8 → 81.9 | 147 / 2 | 3.1e-41 | 2/2 (1) | -12.5 to +87.5 |
| unet_kan__s2dissoc | 188 (12) | 4.8 → 86.2 | 155 / 2 | 1.4e-43 | 4/2 (0.69) | -7.7 to +90.9 |
| deq__s2dissoc | 188 (12) | 3.7 → 85.6 | 155 / 1 | 3.4e-45 | 2/1 (1) | -7.1 to +92.5 |
| cnn_bilstm__s3xdb | 188 (12) | 4.8 → 80.3 | 143 / 1 | 1.3e-41 | 5/1 (0.22) | +0.0 to +83.9 |
| unet_kan__s3xdb | 188 (12) | 4.8 → 88.3 | 159 / 2 | 8.9e-45 | 6/1 (0.12) | +7.7 to +91.1 |
| deq__s3xdb | 188 (12) | 3.7 → 87.2 | 158 / 1 | 4.4e-46 | 5/1 (0.22) | +0.0 to +93.0 |
| cnn_bilstm__s4multi | 188 (12) | 4.8 → 85.1 | 153 / 2 | 5.3e-43 | 1/2 (1) | -15.4 to +91.6 |
| unet_kan__s4multi | 188 (12) | 4.8 → 75.5 | 135 / 2 | 1.1e-37 | 5/1 (0.22) | +2.9 to +78.0 |
| deq__s4multi | 188 (12) | 3.7 → 85.6 | 156 / 2 | 6.9e-44 | 4/2 (0.69) | -7.1 to +92.0 |
| unet_kan__s5ins | 188 (12) | 4.8 → 86.7 | 154 / 0 | 8.8e-47 | 4/0 (0.12) | +4.2 to +90.6 |
| unet_kan__s5del | 188 (12) | 4.8 → 4.3 | 1 / 2 | 1 | 1/2 (1) | -7.1 to +7.1 |
| unet_kan__s5sham | 188 (12) | 4.8 → 4.8 | 1 / 1 | 1 | 1/1 (1) | -0.6 to +9.4 |

#### first lead only

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 94 (12) | 4.3 → 87.2 | 79 / 1 | 1.3e-22 | 3/1 (0.62) | -8.3 to +92.8 |
| cnn_bilstm__s2dissoc | 94 (12) | 4.3 → 86.2 | 78 / 1 | 2.6e-22 | 2/1 (1) | -14.3 to +92.5 |
| unet_kan__s2dissoc | 94 (12) | 3.2 → 87.2 | 80 / 1 | 6.8e-23 | 4/1 (0.38) | -6.7 to +93.2 |
| deq__s2dissoc | 94 (12) | 2.1 → 85.1 | 78 / 0 | 6.6e-24 | 2/0 (0.5) | +0.0 to +92.8 |
| cnn_bilstm__s3xdb | 94 (12) | 4.3 → 86.2 | 78 / 1 | 2.6e-22 | 2/1 (1) | -14.3 to +92.5 |
| unet_kan__s3xdb | 94 (12) | 3.2 → 88.3 | 81 / 1 | 3.4e-23 | 5/1 (0.22) | +0.0 to +93.6 |
| deq__s3xdb | 94 (12) | 2.1 → 86.2 | 79 / 0 | 3.3e-24 | 3/0 (0.25) | +0.0 to +93.2 |
| cnn_bilstm__s4multi | 94 (12) | 4.3 → 85.1 | 77 / 1 | 5.2e-22 | 1/1 (1) | -18.8 to +92.4 |
| unet_kan__s4multi | 94 (12) | 3.2 → 86.2 | 79 / 1 | 1.3e-22 | 3/1 (0.62) | -8.3 to +92.8 |
| deq__s4multi | 94 (12) | 2.1 → 86.2 | 79 / 0 | 3.3e-24 | 3/0 (0.25) | +0.0 to +93.2 |
| unet_kan__s5ins | 94 (12) | 3.2 → 87.2 | 79 / 0 | 3.3e-24 | 3/0 (0.25) | +0.0 to +93.2 |
| unet_kan__s5del | 94 (12) | 3.2 → 3.2 | 1 / 1 | 1 | 1/1 (1) | -14.3 to +14.3 |
| unet_kan__s5sham | 94 (12) | 3.2 → 4.3 | 1 / 0 | 1 | 1/0 (1) | +0.0 to +18.8 |

#### record 231 only

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 160 (1) | 0.6 → 96.9 | 154 / 0 | 8.8e-47 | – | – (one subject) |
| cnn_bilstm__s2dissoc | 160 (1) | 0.6 → 91.9 | 146 / 0 | 2.2e-44 | – | – (one subject) |
| unet_kan__s2dissoc | 160 (1) | 1.2 → 95.6 | 151 / 0 | 7e-46 | – | – (one subject) |
| deq__s2dissoc | 160 (1) | 0.6 → 96.9 | 154 / 0 | 8.8e-47 | – | – (one subject) |
| cnn_bilstm__s3xdb | 160 (1) | 0.6 → 87.5 | 139 / 0 | 2.9e-42 | – | – (one subject) |
| unet_kan__s3xdb | 160 (1) | 1.2 → 95.0 | 151 / 1 | 5.4e-44 | – | – (one subject) |
| deq__s3xdb | 160 (1) | 0.6 → 96.9 | 154 / 0 | 8.8e-47 | – | – (one subject) |
| cnn_bilstm__s4multi | 160 (1) | 0.6 → 96.2 | 153 / 0 | 1.8e-46 | – | – (one subject) |
| unet_kan__s4multi | 160 (1) | 1.2 → 81.9 | 130 / 1 | 9.7e-38 | – | – (one subject) |
| deq__s4multi | 160 (1) | 0.6 → 96.2 | 153 / 0 | 1.8e-46 | – | – (one subject) |
| unet_kan__s5ins | 160 (1) | 1.2 → 95.0 | 150 / 0 | 1.4e-45 | – | – (one subject) |
| unet_kan__s5del | 160 (1) | 1.2 → 0.6 | 0 / 1 | 1 | – | – (one subject) |
| unet_kan__s5sham | 160 (1) | 1.2 → 0.6 | 0 / 1 | 1 | – | – (one subject) |

#### all subjects except 231

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 28 (11) | 28.6 → 32.1 | 2 / 1 | 1 | 2/1 (1) | -9.1 to +14.3 |
| cnn_bilstm__s2dissoc | 28 (11) | 28.6 → 25.0 | 1 / 2 | 1 | 1/2 (1) | -16.7 to +9.1 |
| unet_kan__s2dissoc | 28 (11) | 25.0 → 32.1 | 4 / 2 | 0.69 | 3/2 (1) | -13.6 to +23.3 |
| deq__s2dissoc | 28 (11) | 21.4 → 21.4 | 1 / 1 | 1 | 1/1 (1) | -10.7 to +10.7 |
| cnn_bilstm__s3xdb | 28 (11) | 28.6 → 39.3 | 4 / 1 | 0.38 | 4/1 (0.38) | -3.8 to +25.0 |
| unet_kan__s3xdb | 28 (11) | 25.0 → 50.0 | 8 / 1 | 0.039 | 5/1 (0.22) | +0.0 to +45.8 |
| deq__s3xdb | 28 (11) | 21.4 → 32.1 | 4 / 1 | 0.38 | 4/1 (0.38) | -3.6 to +27.3 |
| cnn_bilstm__s4multi | 28 (11) | 28.6 → 21.4 | 0 / 2 | 0.5 | 0/2 (0.5) | -19.2 to +0.0 |
| unet_kan__s4multi | 28 (11) | 25.0 → 39.3 | 5 / 1 | 0.22 | 4/1 (0.38) | -4.2 to +28.6 |
| deq__s4multi | 28 (11) | 21.4 → 25.0 | 3 / 2 | 1 | 3/2 (1) | -12.5 to +20.8 |
| unet_kan__s5ins | 28 (11) | 25.0 → 39.3 | 4 / 0 | 0.12 | 3/0 (0.25) | +0.0 to +26.5 |
| unet_kan__s5del | 28 (11) | 25.0 → 25.0 | 1 / 1 | 1 | 1/1 (1) | -10.7 to +10.7 |
| unet_kan__s5sham | 28 (11) | 25.0 → 28.6 | 1 / 0 | 1 | 1/0 (1) | +0.0 to +12.5 |

#### near-duplicate labels removed

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 174 (10) | 2.9 → 89.7 | 152 / 1 | 2.7e-44 | 3/1 (0.62) | -5.0 to +96.6 |
| cnn_bilstm__s2dissoc | 174 (10) | 3.4 → 84.5 | 143 / 2 | 4.7e-40 | 2/2 (1) | -15.4 to +91.4 |
| unet_kan__s2dissoc | 174 (10) | 2.9 → 89.1 | 151 / 1 | 5.4e-44 | 4/1 (0.38) | +0.0 to +95.1 |
| deq__s2dissoc | 174 (10) | 1.7 → 87.9 | 151 / 1 | 5.4e-44 | 2/1 (1) | -8.3 to +96.6 |
| cnn_bilstm__s3xdb | 174 (10) | 3.4 → 82.8 | 139 / 1 | 2e-40 | 5/1 (0.22) | +0.0 to +87.4 |
| unet_kan__s3xdb | 174 (10) | 2.9 → 90.8 | 155 / 2 | 1.4e-43 | 6/1 (0.12) | +10.0 to +95.3 |
| deq__s3xdb | 174 (10) | 1.7 → 90.2 | 154 / 0 | 8.8e-47 | 5/0 (0.062) | +6.7 to +97.2 |
| cnn_bilstm__s4multi | 174 (10) | 3.4 → 87.9 | 149 / 2 | 8e-42 | 1/2 (1) | -18.2 to +95.5 |
| unet_kan__s4multi | 174 (10) | 2.9 → 77.0 | 131 / 2 | 1.6e-36 | 5/1 (0.22) | +3.3 to +81.0 |
| deq__s4multi | 174 (10) | 1.7 → 88.5 | 152 / 1 | 2.7e-44 | 4/1 (0.38) | -3.3 to +96.4 |
| unet_kan__s5ins | 174 (10) | 2.9 → 89.1 | 150 / 0 | 1.4e-45 | 4/0 (0.12) | +5.0 to +94.6 |
| unet_kan__s5del | 174 (10) | 2.9 → 2.3 | 1 / 2 | 1 | 1/2 (1) | -8.3 to +8.3 |
| unet_kan__s5sham | 174 (10) | 2.9 → 2.9 | 1 / 1 | 1 | 1/1 (1) | -0.6 to +10.7 |

#### Per subject: dissociated P waves (lead-level count) and sensitivity, Stage 1 → augmentation

| subject | n dissociated P | unet | cnn_bilstm | unet_kan | deq |
|---|---|---|---|---|---|
| 231 | 160 | 1 → 97 | 1 → 92 | 1 → 96 | 1 → 97 |
| 207 | 6 | 0 → 17 | 0 → 0 | 0 → 33 | 0 → 0 |
| 118 | 4 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 102 | 2 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| 56 | 2 | 50 → 50 | 0 → 0 | 50 → 0 | 50 → 50 |
| 62 | 2 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 106 | 2 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| 107 | 2 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 108 | 2 | 0 → 50 | 0 → 50 | 0 → 50 | 0 → 50 |
| 208 | 2 | 50 → 50 | 50 → 50 | 0 → 50 | 0 → 0 |
| 222 | 2 | 100 → 50 | 100 → 50 | 100 → 50 | 50 → 0 |
| 801 | 2 | 0 → 0 | 50 → 0 | 0 → 0 | 0 → 0 |