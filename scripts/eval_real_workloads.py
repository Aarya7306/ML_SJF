import csv
import json
import math
import statistics
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "workloads_real.csv"
OUT_JSON = ROOT / "results/phase6_metrics.json"
BASE = "http://127.0.0.1:8000"


def post_json(path: str, payload: dict):
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    by_workload = {}
    for r in rows:
        by_workload.setdefault(r["workload"], []).append(float(r["burst_ms"]))

    dataset_summary = {
        w: {
            "count": len(vals),
            "mean_burst_ms": round(statistics.mean(vals), 3),
            "stdev_burst_ms": round(statistics.stdev(vals), 3) if len(vals) > 1 else 0.0,
            "min_burst_ms": round(min(vals), 3),
            "max_burst_ms": round(max(vals), 3),
        }
        for w, vals in by_workload.items()
    }

    bursts = [float(r["burst_ms"]) for r in rows]
    alpha = 0.3
    ewma = bursts[0]
    windows = []
    for i in range(3, len(rows) - 1):
        b1, b2, b3 = bursts[i - 1], bursts[i - 2], bursts[i - 3]
        win = [b1, b2, b3]
        avg_b = sum(win) / 3.0
        std_b = math.sqrt(sum((x - avg_b) ** 2 for x in win) / 3.0)
        ewma = alpha * bursts[i] + (1 - alpha) * ewma
        windows.append({
            "actual_next_ms": bursts[i + 1],
            "ewma_ms": ewma,
            "avg_3": avg_b,
            "std_3": std_b,
            "cpu": float(rows[i]["cpu_utilization"]),
            "mem_mb": float(rows[i]["memory_usage_mb"]),
            "threads": int(rows[i]["thread_count"]),
            "io_wait_ms": float(rows[i]["avg_io_wait_ms"]),
            "io_count": int(rows[i]["avg_io_count"]),
        })

    report = {
        "row_count": len(rows),
        "window_count": len(windows),
        "dataset_summary": dataset_summary,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
