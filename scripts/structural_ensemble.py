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
            row[f"{key}_ci"] = (1.972 * statistics.stdev(xs) / math.sqrt(len(xs))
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
