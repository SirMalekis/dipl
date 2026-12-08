"""Functional-stability series: 20 seeds x 5 topologies for base/load modes.

Runs NetSim timeseries for each seed, then computes time-domain functional
metrics from the exported CSV. This script only orchestrates the existing CLI.
"""
from __future__ import annotations

import csv
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "x64" / "Release" / "netsim.exe"
TOPO = "star,ring,full_mesh,erdos_renyi,barabasi_albert"
SEEDS = range(42, 62)
MODES = {
    "base": [
        "--lambda", "1.0", "--resources", "200", "--slots", "3",
        "--demand", "2000000", "--access", "1000000000",
        "--core", "10000000000", "--buffer", "100",
    ],
    "load": [
        "--lambda", "1.5", "--resources", "120", "--slots", "2",
        "--demand", "10000000", "--access", "100000000",
        "--core", "1000000000", "--buffer", "20",
    ],
}


def run_mode(mode: str, args: list[str]) -> None:
    out_root = ROOT / "results" / "experiments" / f"functional_{mode}"
    out_root.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        out = out_root / f"seed_{seed}"
        if (out / "timeseries_star.csv").exists():
            continue
        cmd = [
            str(EXE), "run", "--scenario", "timeseries",
            "--topologies", TOPO, "--num-nodes", "50", "--sims", "1",
            "--T", "150", "--sample-points", "300", "--qos-class", "1",
            "--seed", str(seed), "--out", str(out), *args,
        ]
        print(f"[{mode}] seed {seed}: ", " ".join(cmd[1:6]))
        res = subprocess.run(cmd, cwd=ROOT, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if res.returncode != 0:
            print(res.stdout[-2000:])
            raise SystemExit(f"netsim failed: {res.returncode}")


def load_series(path: Path) -> list[dict[str, float]]:
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def trapz(times: list[float], values: list[float]) -> float:
    if len(times) < 2:
        return values[0] if values else 0.0
    return sum(0.5 * (values[i] + values[i + 1]) * (times[i + 1] - times[i])
               for i in range(len(times) - 1))


def metrics(rows: list[dict[str, float]], q_ref: float) -> dict[str, float]:
    t = [float(r["time"]) for r in rows]
    q = [float(r["qos_ratio"]) for r in rows]
    qr = [float(r["qos_reachable_ratio"]) for r in rows]
    duration = max(t[-1] - t[0], 1e-9)
    q_min = min(q)
    q_avg = trapz(t, q) / duration
    qr_avg = trapz(t, qr) / duration
    q_crit = max(0.01, 0.5 * q_ref)
    q_rec = max(0.02, 0.9 * q_ref)
    t_ff = next((t[i] for i, x in enumerate(q) if x < q_crit), None)
    if t_ff is None:
        t_out = 0.0
        t_rec = None
    else:
        t_out = sum(duration / max(len(t) - 1, 1)
                    for x in q if x < q_crit) / duration
        t_out = min(1.0, t_out)
        t_rec = next((t[i] for i in range(len(t)) if t[i] > t_ff and q[i] >= q_rec), None)
    return {
        "q_avg": q_avg,
        "q_min": q_min,
        "q_reach_avg": qr_avg,
        "s_f": q_avg,
        "t_ff": t_ff if t_ff is not None else -1.0,
        "t_out": t_out,
        "t_rec": t_rec if t_rec is not None else -1.0,
    }


def aggregate(mode: str) -> None:
    root = ROOT / "results" / "experiments" / f"functional_{mode}"
    topologies = ["star", "ring", "full_mesh", "erdos_renyi", "barabasi_albert"]
    base_ref = {}
    for topo in topologies:
        rows = load_series(ROOT / "results" / "experiments" / "functional_base" / "seed_42" / f"timeseries_{topo}.csv")
        base_ref[topo] = float(rows[0]["qos_ratio"])
    rows_out = []
    for topo in topologies:
        samples = []
        for seed in SEEDS:
            rows = load_series(root / f"seed_{seed}" / f"timeseries_{topo}.csv")
            samples.append(metrics(rows, base_ref[topo]))
        out = {"mode": mode, "topology": topo, "n_seeds": len(samples)}
        for key in samples[0]:
            vals = [s[key] for s in samples]
            out[f"{key}_mean"] = sum(vals) / len(vals)
            out[f"{key}_ci"] = 1.96 * (sum((x - out[f"{key}_mean"]) ** 2 for x in vals)
                                       / max(len(vals) - 1, 1)) ** 0.5 / math.sqrt(len(vals))
        rows_out.append(out)
    path = root / "functional_metrics.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        writer.writeheader()
        writer.writerows(rows_out)
    print("saved", path)


if __name__ == "__main__":
    if not EXE.exists():
        raise SystemExit(f"missing {EXE}; build first")
    for mode, args in MODES.items():
        run_mode(mode, args)
    aggregate("base")
    aggregate("load")
