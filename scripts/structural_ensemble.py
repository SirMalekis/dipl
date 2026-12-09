"""Structural ensemble: N seeds x 5 topologies.

Runs `netsim run --scenario structure` for each seed and aggregates the
graph-level metrics. Used for table 3.2 (mean +/- 95% CI).
"""
from __future__ import annotations

import csv
import math
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "x64" / "Release" / "netsim.exe"
TOPO = "star,ring,full_mesh,erdos_renyi,barabasi_albert"
SEEDS = range(42, 242)
METRICS = [
    "edges", "avg_degree", "max_degree", "degree_cv", "clustering",
    "avg_path_length", "diameter", "assortativity", "expected_avg_degree",
]


def t_critical(df: int) -> float:
    if df <= 0:
        return float("nan")
    table = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365,
             2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
             2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069,
             2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]
    if df <= 30:
        return table[df]
    z = 1.959964
    return z + (z**3 + z) / (4 * df) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df * df)


def main() -> None:
    out_root = ROOT / "results" / "experiments" / "structural_ensemble"
    out_root.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        out = out_root / f"seed_{seed}"
        if (out / "topology_structure.csv").exists():
            continue
        subprocess.run(
            [str(EXE), "run", "--scenario", "structure", "--topologies", TOPO,
             "--num-nodes", "50", "--seed", str(seed), "--out", str(out)],
            cwd=ROOT, check=True, stdout=subprocess.DEVNULL,
        )
    rows = []
    for topo in TOPO.split(","):
        values = []
        for seed in SEEDS:
            with (out_root / f"seed_{seed}" / "topology_structure.csv").open(
                    encoding="utf-8-sig") as f:
                by_topo = {r["topology"]: r for r in csv.DictReader(f)}
            values.append(by_topo[topo])
        row = {"topology": topo, "n_seeds": len(values)}
        for key in METRICS:
            xs = [float(v[key]) for v in values if v[key] not in ("", "nan")]
            mean = statistics.mean(xs)
            row[f"{key}_mean"] = mean
            row[f"{key}_ci"] = (t_critical(len(xs) - 1) * statistics.stdev(xs) / math.sqrt(len(xs))
                                if len(xs) > 1 else 0.0)
        rows.append(row)
    path = out_root / "structure_ensemble.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("saved", path)


if __name__ == "__main__":
    if not EXE.exists():
        raise SystemExit(f"missing {EXE}; build first")
    main()
