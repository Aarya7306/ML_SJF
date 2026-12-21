import csv
import os
import tempfile
import time
from pathlib import Path
import psutil

OUT_CSV = Path(__file__).resolve().parent / "workloads_real.csv"
PROC = psutil.Process(os.getpid())


def sample_row(workload: str, phase: int, burst_ms: float, io_wait_ms: float, io_count: int):
    cpu = psutil.cpu_percent(interval=None)
    mem_mb = PROC.memory_info().rss / (1024 * 1024)
    threads = PROC.num_threads()
    return {
        "workload": workload,
        "phase": phase,
        "burst_ms": round(burst_ms, 3),
        "cpu_utilization": round(cpu, 2),
        "memory_usage_mb": round(mem_mb, 2),
        "thread_count": threads,
        "avg_io_wait_ms": round(io_wait_ms, 3),
        "avg_io_count": io_count,
    }


def run_cpu_burst():
    t0 = time.perf_counter()
    acc = 0
    for i in range(1, 250_000):
        acc += (i * 2654435761) % 97
    return (time.perf_counter() - t0) * 1000.0, acc


def run_mem_burst():
    t0 = time.perf_counter()
    buf = bytearray(24 * 1024 * 1024)
    for idx in range(0, len(buf), 4096):
        buf[idx] = (idx // 4096) % 251
    total = sum(buf[::65536])
    return (time.perf_counter() - t0) * 1000.0, total


def run_mixed_io_burst(tmpdir: str):
    path = os.path.join(tmpdir, "sample.bin")
    t0 = time.perf_counter()
    t_io0 = time.perf_counter()
    with open(path, "wb") as f:
        f.write(os.urandom(512 * 1024))
        f.flush()
        os.fsync(f.fileno())
    with open(path, "rb") as f:
        data = f.read()
    io_ms = (time.perf_counter() - t_io0) * 1000.0
    chk = sum(data[::1024])
    return (time.perf_counter() - t0) * 1000.0, io_ms, chk


def main():
    psutil.cpu_percent(interval=None)
    rows = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for phase in range(1, 41):
            b_ms, _ = run_cpu_burst()
            rows.append(sample_row("cpu_bound", phase, b_ms, 0.0, 0))

            m_ms, _ = run_mem_burst()
            rows.append(sample_row("memory_bound", phase, m_ms, 0.0, 0))

            x_ms, io_ms, _ = run_mixed_io_burst(tmpdir)
            rows.append(sample_row("mixed_io", phase, x_ms, io_ms, 2))

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_CSV}")


if __name__ == "__main__":
    main()
