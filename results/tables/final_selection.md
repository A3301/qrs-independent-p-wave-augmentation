### Final selection (development set: MIT-BIH P-wave) and confirmatory tests

Selected configuration: **unet_kan__s3xdb** (rule: max pwave P_peak F1 (each lead, +-150 ms)).

| model                      |   pwave_F1 |   params |
|:---------------------------|-----------:|---------:|
| unet_kan__s3xdb            |    94.1599 |   407828 |
| cnn_bilstm__s8combo        |    93.8856 |   224324 |
| cnn_bilstm__s3xdb__seed2   |    93.7914 |   224324 |
| cnn_bilstm__s8combo__seed2 |    93.7205 |   224324 |
| unet_kan__s3xdb__seed2     |    93.6219 |   407828 |
| cnn_bilstm__s7synth        |    93.5708 |   224324 |
| unet__s8combo              |    93.3968 |   308772 |
| cnn_bilstm__s3xdb          |    93.2774 |   224324 |
| cnn_bilstm__s7synth__seed2 |    93.0867 |   224324 |
| unet_kan__s8combo          |    93.0347 |   407828 |
| unet__s7synth              |    92.9745 |   308772 |
| unet__s8combo__seed2       |    92.9517 |   308772 |

Confirmatory tests vs cnn_bilstm (Stage 1 best baseline):

| test | F1 selected | F1 baseline | diff [95% CI] | p (bootstrap) | p (Holm) | n subjects |
|---|---|---|---|---|---|---|
| BUT PDB no-overlap P_peak (+-150 ms) | 93.29 | 87.37 | +5.93 [+2.99, +9.46] | 0.0000 | 0.0000 | 38 |
| Zhejiang mean(P_on,P_off) F1 (+-150 ms) | 86.00 | 87.34 | -1.35 [-2.63, -0.12] | 0.0290 | 0.0290 | 334 |
| Zhejiang mean(P_on,P_off) F1 (+-40 ms) [secondary] | 82.09 | 83.24 | -1.15 [-2.41, +0.03] | 0.0562 | nan | 334 |
| BUT PDB no-overlap P_peak (+-50 ms) [secondary] | 87.98 | 83.84 | +4.14 [+1.89, +6.87] | 0.0002 | nan | 38 |
