# Phase 6 — Experiment Validation and Documentation

## 1. Reproducibility
- `collect_workloads.py`: Collects 120 live VM samples (`cpu_bound`, `memory_bound`, `mixed_io` across 40 phases) into `workloads_real.csv`.
- `scripts/eval_real_workloads.py`: Computes per-workload burst summaries and 116 sliding-window feature records into `results/phase6_metrics.json`.

## 2. Dataset Summary (`workloads_real.csv`, 120 rows)
| Workload | Samples | Mean Burst (ms) | Std Dev (ms) | Min (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| `cpu_bound` | 40 | 15.841 | 3.182 | 13.040 | 27.053 |
| `memory_bound` | 40 | 3.487 | 1.618 | 2.375 | 9.453 |
| `mixed_io` | 40 | 6.274 | 2.094 | 4.234 | 15.613 |

## 3. Prediction Evaluation (116 real-workload windows)
| Model | MAE (ms) | RMSE (ms) |
|---|---:|---:|
| `ewma` | 5.0125 | 5.6325 |
| `ensemble` | 6.8594 | 7.0306 |
| `random_forest` | 6.8789 | 7.2618 |
| `xgboost` | 8.7670 | 9.1310 |

## 4. Scheduling Comparison (12 processes)
| Algorithm | AvgWait | AvgTAT | AvgResp | MaxWait | Switches |
|---|---:|---:|---:|---:|---:|
| `sjf` | 23.587 | 31.507 | 23.587 | 62.805 | 11 |
| `adaptive_ml_sjf` | 36.836 | 44.757 | 36.836 | 83.762 | 11 |
| `fcfs` | 37.179 | 45.099 | 37.179 | 67.543 | 11 |
| `ml_sjf` | 37.947 | 45.868 | 37.947 | 83.762 | 11 |

## 5. Key Findings & Limitations
- **EWMA vs. ML models:** Local recency beat offline-trained tree and ensemble models on short, alternating VM bursts.
- **ML-SJF vs. SJF:** Burst-prediction error distorted dispatch ordering; `adaptive_ml_sjf` slightly lowered average wait compared with `ml_sjf` while keeping the same `MaxWait` (83.762) and `Switches` (11).
- **Caveats:** Non-blocking `psutil.cpu_percent(interval=None)` depends on call cadence, and single-thread bursts reflect VM host contention.
