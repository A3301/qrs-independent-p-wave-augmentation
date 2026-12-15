### Subject-aware statistics for QRS-dissociated P waves (MIT-BIH P-wave, ±150 ms)

Se: sensitivity for dissociated P waves, variant vs Stage 1 (same architecture). McNemar: exact, on the same P waves (n10 = found only by the variant, n01 = only by Stage 1). Sign test over subjects with ≥ 1 dissociated P. CI: subject-cluster bootstrap of the Se difference.

#### all leads, all subjects

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 1040 (7) | 15.8 → 97.0 | 852 / 7 | 3.5e-242 | 1/1 (1) | -20.0 to +98.4 |
| cnn_bilstm__s2dissoc | 1040 (7) | 15.7 → 90.7 | 785 / 5 | 7.8e-226 | 1/1 (1) | -20.0 to +90.9 |
| unet_kan__s2dissoc | 1040 (7) | 16.0 → 97.0 | 850 / 7 | 1.4e-241 | 3/1 (0.62) | -23.1 to +98.3 |
| deq__s2dissoc | 1040 (7) | 15.6 → 96.7 | 848 / 4 | 1.5e-246 | 2/1 (1) | -13.5 to +98.1 |
| cnn_bilstm__s3xdb | 1040 (7) | 15.7 → 90.8 | 785 / 4 | 9.9e-228 | 3/1 (0.62) | -4.4 to +90.5 |
| unet_kan__s3xdb | 1040 (7) | 16.0 → 96.2 | 841 / 6 | 1.1e-240 | 4/1 (0.38) | -14.0 to +97.1 |
| deq__s3xdb | 1040 (7) | 15.6 → 97.4 | 855 / 4 | 1.2e-248 | 2/1 (1) | -9.6 to +98.8 |
| cnn_bilstm__s4multi | 1040 (7) | 15.7 → 95.6 | 835 / 4 | 1.1e-242 | 2/1 (1) | -14.0 to +96.6 |
| unet_kan__s4multi | 1040 (7) | 16.0 → 84.6 | 722 / 8 | 6.9e-202 | 2/1 (1) | -26.0 to +83.4 |
| deq__s4multi | 1040 (7) | 15.6 → 95.3 | 833 / 4 | 4.5e-242 | 1/1 (1) | -16.0 to +96.4 |
| unet_kan__s5ins | 1040 (7) | 16.0 → 97.4 | 850 / 3 | 3.4e-249 | 2/1 (1) | -10.0 to +98.3 |
| unet_kan__s5del | 1040 (7) | 16.0 → 15.3 | 1 / 8 | 0.039 | 1/2 (1) | -25.0 to +1.1 |
| unet_kan__s5sham | 1040 (7) | 16.0 → 15.8 | 0 / 2 | 0.5 | 0/2 (0.5) | -4.0 to +0.0 |

#### first lead only

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 520 (7) | 15.8 → 97.7 | 429 / 3 | 2.4e-123 | 3/1 (0.62) | -14.8 to +99.1 |
| cnn_bilstm__s2dissoc | 520 (7) | 15.8 → 97.3 | 427 / 3 | 9.6e-123 | 1/1 (1) | -24.0 to +98.8 |
| unet_kan__s2dissoc | 520 (7) | 16.2 → 97.3 | 427 / 5 | 2.2e-119 | 1/1 (1) | -40.0 to +98.8 |
| deq__s2dissoc | 520 (7) | 15.6 → 97.5 | 428 / 2 | 6.7e-125 | 2/1 (1) | -11.5 to +99.0 |
| cnn_bilstm__s3xdb | 520 (7) | 15.8 → 97.7 | 429 / 3 | 2.4e-123 | 2/1 (1) | -12.5 to +99.0 |
| unet_kan__s3xdb | 520 (7) | 16.2 → 97.7 | 429 / 5 | 5.7e-120 | 3/1 (0.62) | -31.8 to +99.1 |
| deq__s3xdb | 520 (7) | 15.6 → 97.5 | 428 / 2 | 6.7e-125 | 2/1 (1) | -11.5 to +99.0 |
| cnn_bilstm__s4multi | 520 (7) | 15.8 → 97.3 | 427 / 3 | 9.6e-123 | 1/1 (1) | -24.0 to +98.8 |
| unet_kan__s4multi | 520 (7) | 16.2 → 97.3 | 427 / 5 | 2.2e-119 | 1/1 (1) | -40.0 to +98.8 |
| deq__s4multi | 520 (7) | 15.6 → 97.3 | 427 / 2 | 1.3e-124 | 1/1 (1) | -16.0 to +98.8 |
| unet_kan__s5ins | 520 (7) | 16.2 → 97.7 | 427 / 3 | 9.6e-123 | 1/1 (1) | -24.0 to +98.8 |
| unet_kan__s5del | 520 (7) | 16.2 → 15.2 | 0 / 5 | 0.062 | 0/1 (1) | -40.0 to +0.0 |
| unet_kan__s5sham | 520 (7) | 16.2 → 16.0 | 0 / 1 | 1 | 0/1 (1) | -8.0 to +0.0 |

#### record 231 only

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 854 (1) | 0.0 → 99.5 | 850 / 0 | 2.7e-256 | – | – (one subject) |
| cnn_bilstm__s2dissoc | 854 (1) | 0.0 → 91.9 | 785 / 0 | 9.8e-237 | – | – (one subject) |
| unet_kan__s2dissoc | 854 (1) | 0.1 → 99.4 | 848 / 0 | 1.1e-255 | – | – (one subject) |
| deq__s2dissoc | 854 (1) | 0.0 → 99.2 | 847 / 0 | 2.1e-255 | – | – (one subject) |
| cnn_bilstm__s3xdb | 854 (1) | 0.0 → 91.3 | 780 / 0 | 3.1e-235 | – | – (one subject) |
| unet_kan__s3xdb | 854 (1) | 0.1 → 98.1 | 837 / 0 | 2.2e-252 | – | – (one subject) |
| deq__s3xdb | 854 (1) | 0.0 → 99.9 | 853 / 0 | 3.3e-257 | – | – (one subject) |
| cnn_bilstm__s4multi | 854 (1) | 0.0 → 97.7 | 834 / 0 | 1.7e-251 | – | – (one subject) |
| unet_kan__s4multi | 854 (1) | 0.1 → 84.4 | 721 / 1 | 6.6e-215 | – | – (one subject) |
| deq__s4multi | 854 (1) | 0.0 → 97.5 | 833 / 0 | 3.5e-251 | – | – (one subject) |
| unet_kan__s5ins | 854 (1) | 0.1 → 99.5 | 849 / 0 | 5.3e-256 | – | – (one subject) |
| unet_kan__s5del | 854 (1) | 0.1 → 0.0 | 0 / 1 | 1 | – | – (one subject) |
| unet_kan__s5sham | 854 (1) | 0.1 → 0.0 | 0 / 1 | 1 | – | – (one subject) |

#### record 119 only

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| cnn_bilstm__s2dissoc | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s2dissoc | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| deq__s2dissoc | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| cnn_bilstm__s3xdb | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s3xdb | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| deq__s3xdb | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| cnn_bilstm__s4multi | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s4multi | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| deq__s4multi | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s5ins | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s5del | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |
| unet_kan__s5sham | 154 (1) | 100.0 → 100.0 | 0 / 0 | 1 | – | – (one subject) |

#### all subjects except 231

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 186 (6) | 88.2 → 85.5 | 2 / 7 | 0.18 | 0/1 (1) | -26.3 to +0.0 |
| cnn_bilstm__s2dissoc | 186 (6) | 87.6 → 84.9 | 0 / 5 | 0.062 | 0/1 (1) | -25.9 to +0.0 |
| unet_kan__s2dissoc | 186 (6) | 88.7 → 86.0 | 2 / 7 | 0.18 | 2/1 (1) | -33.9 to +14.3 |
| deq__s2dissoc | 186 (6) | 87.1 → 85.5 | 1 / 4 | 0.38 | 1/1 (1) | -20.0 to +8.3 |
| cnn_bilstm__s3xdb | 186 (6) | 87.6 → 88.2 | 5 / 4 | 1 | 2/1 (1) | -11.9 to +26.7 |
| unet_kan__s3xdb | 186 (6) | 88.7 → 87.6 | 4 / 6 | 0.75 | 3/1 (0.62) | -26.8 to +25.0 |
| deq__s3xdb | 186 (6) | 87.1 → 86.0 | 2 / 4 | 0.69 | 1/1 (1) | -13.8 to +8.3 |
| cnn_bilstm__s4multi | 186 (6) | 87.6 → 86.0 | 1 / 4 | 0.38 | 1/1 (1) | -20.0 to +7.7 |
| unet_kan__s4multi | 186 (6) | 88.7 → 85.5 | 1 / 7 | 0.07 | 1/1 (1) | -35.0 to +7.1 |
| deq__s4multi | 186 (6) | 87.1 → 84.9 | 0 / 4 | 0.12 | 0/1 (1) | -21.1 to +0.0 |
| unet_kan__s5ins | 186 (6) | 88.7 → 87.6 | 1 / 3 | 0.62 | 1/1 (1) | -14.8 to +7.1 |
| unet_kan__s5del | 186 (6) | 88.7 → 85.5 | 1 / 7 | 0.07 | 1/1 (1) | -35.7 to +7.7 |
| unet_kan__s5sham | 186 (6) | 88.7 → 88.2 | 0 / 1 | 1 | 0/1 (1) | -5.4 to +0.0 |

#### near-duplicate labels removed

| variant | n P (subjects) | Se Stage 1 → variant | n10 / n01 | McNemar p | subjects up/down (sign p) | Se diff 95% CI (cluster) |
|---|---|---|---|---|---|---|
| unet__s2dissoc | 882 (6) | 0.9 → 96.8 | 852 / 6 | 5.7e-244 | 2/1 (1) | -26.8 to +99.1 |
| cnn_bilstm__s2dissoc | 882 (6) | 0.8 → 89.2 | 785 / 5 | 7.8e-226 | 1/1 (1) | -27.8 to +91.5 |
| unet_kan__s2dissoc | 882 (6) | 1.1 → 96.7 | 850 / 7 | 1.4e-241 | 3/1 (0.62) | -36.6 to +98.9 |
| deq__s2dissoc | 882 (6) | 0.7 → 96.4 | 848 / 4 | 1.5e-246 | 2/1 (1) | -21.4 to +98.8 |
| cnn_bilstm__s3xdb | 882 (6) | 0.8 → 89.3 | 785 / 4 | 9.9e-228 | 3/1 (0.62) | -13.2 to +91.1 |
| unet_kan__s3xdb | 882 (6) | 1.1 → 95.8 | 841 / 6 | 1.1e-240 | 4/1 (0.38) | -28.8 to +97.7 |
| deq__s3xdb | 882 (6) | 0.7 → 97.2 | 855 / 4 | 1.2e-248 | 2/1 (1) | -16.0 to +99.5 |
| cnn_bilstm__s4multi | 882 (6) | 0.8 → 95.0 | 835 / 4 | 1.1e-242 | 2/1 (1) | -21.1 to +97.3 |
| unet_kan__s4multi | 882 (6) | 1.1 → 82.1 | 722 / 8 | 6.9e-202 | 2/1 (1) | -37.0 to +84.0 |
| deq__s4multi | 882 (6) | 0.7 → 94.7 | 833 / 4 | 4.5e-242 | 1/1 (1) | -22.2 to +97.1 |
| unet_kan__s5ins | 882 (6) | 1.1 → 97.2 | 850 / 3 | 3.4e-249 | 2/1 (1) | -15.8 to +99.0 |
| unet_kan__s5del | 882 (6) | 1.1 → 0.3 | 1 / 8 | 0.039 | 1/2 (1) | -37.5 to +10.0 |
| unet_kan__s5sham | 882 (6) | 1.1 → 0.9 | 0 / 2 | 0.5 | 0/2 (0.5) | -5.6 to +0.0 |

#### Per subject: dissociated P waves (lead-level count) and sensitivity, Stage 1 → augmentation

| subject | n dissociated P | unet | cnn_bilstm | unet_kan | deq |
|---|---|---|---|---|---|
| 231 | 854 | 0 → 100 | 0 → 92 | 0 → 99 | 0 → 99 |
| 119 | 154 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| 222 | 14 | 50 → 14 | 43 → 7 | 57 → 7 | 29 → 0 |
| 207 | 6 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 214 | 6 | 33 → 33 | 50 → 50 | 50 → 67 | 67 → 67 |
| 101 | 4 | 25 → 25 | 0 → 0 | 0 → 25 | 0 → 25 |
| 223 | 2 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |