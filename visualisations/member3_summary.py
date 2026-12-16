"""Summarise completed experiment batches from the repo root, without connecting to a DB."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument("scope", choices=["mongo", "both"])
args = parser.parse_args()
engines = ["mongo"] if args.scope == "mongo" else ["mongo", "pg"]
root = Path.cwd()
out = root / "results" / ("mongodb-summary" if args.scope == "mongo" else "final-summary")
keys = ["db", "model", "size", "principal", "state", "test"]
parts = []
for path in sorted((root / "results/raw").glob("*.csv")):
    frame = pd.read_csv(path, dtype={"size": str})
    frame = frame[frame.db.isin(engines)].copy()
    if len(frame):
        frame["source"] = path.name
        parts.append(frame)
if not parts:
    raise SystemExit("No selected raw observations. Check the repository root and results/raw.")
d = pd.concat(parts, ignore_index=True)
pilot_cases = pd.read_csv(root / "benchmarks/pilot-cases.csv")
plan = []
for db in engines:
    for model in ["baseline", "hybrid"]:
        for case in pilot_cases.itertuples():
            plan.append([db, model, "pilot", case.principal, case.state, case.id, 1])
        for size in ["1000", "10000", "50000"]:
            for principal in ["S00001", "L001"]:
                for test in ["P01", "P02"]:
                    plan.append([db, model, size, principal, "original", test, 30])
coverage = pd.DataFrame(plan, columns=keys + ["planned"]).merge(
    d.groupby(keys).size().rename("observed").reset_index(), how="outer", on=keys)
bad = coverage[coverage.planned != coverage.observed]
overlap = d[d.duplicated(keys + ["run"], keep=False)]
errors = d[~d.outcome.isin(["match", "mismatch"])]
if len(bad) or len(overlap) or len(errors):
    print(bad.to_string(index=False))
    print("Overlapping observations:", len(overlap), "Execution errors:", len(errors))
    print(pd.concat([overlap, errors])[keys + ["run","source"]].to_string(index=False))
    raise SystemExit("Review the batch with its owner before reporting.")
out.mkdir(parents=True, exist_ok=True)
coverage.to_csv(out / "coverage.csv", index=False)
pilot = d[d["size"] == "pilot"]
pilot.to_csv(out / "pilot.csv", index=False)
print("Pilot cases by policy outcome")
print(pilot.groupby(["db","model","outcome"]).size().to_string())
perf = d[d["size"] != "pilot"].copy()
perf["size"] = perf["size"].astype(int)
summary = perf.groupby(keys).agg(n=("run","size"), mean_ms=("latency_ms","mean"),
    median_ms=("latency_ms","median"), p95_ms=("latency_ms",lambda x:x.quantile(.95)),
    mean_records=("count","mean"), mismatches=("outcome",lambda x:(x=="mismatch").sum())).reset_index()
summary.to_csv(out / "latency.csv",index=False)
print("Measured observations by dataset")
print(summary.groupby(["db","size","model"]).n.sum().to_string())
matched = summary[(summary.test=="P01") & (summary.mismatches==0)]
pairs = matched.pivot(index=["db","size","principal"], columns="model", values="mean_ms")
pairs = pairs.reindex(columns=["baseline","hybrid"]).dropna()
pairs["overhead_pct"] = 100*(pairs.hybrid-pairs.baseline)/pairs.baseline
pairs.to_csv(out/"lookup-overhead.csv")
print("Matched P01 mean latency (ms) and overhead (%)")
print(pairs.round(3).to_string())
for (test, principal), subset in summary.groupby(["test","principal"]):
    fig, ax = plt.subplots(figsize=(7,4))
    for (db, model), points in subset.groupby(["db","model"]):
        points = points.sort_values("size")
        ax.plot(points["size"],points.median_ms,marker="o",label=f"{db} {model}")
    ax.set(xlabel="Students",ylabel="Median latency (ms)",title=f"{principal} · {test}")
    ax.set_xticks([1000,10000,50000])
    ax.legend()
    fig.tight_layout()
    fig.savefig(out/f"{principal}-{test}.png", dpi=160)
    plt.close(fig)
print("Saved tables and graphs in", out)
