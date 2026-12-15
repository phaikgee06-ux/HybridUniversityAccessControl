"""Run the PostgreSQL part of the team protocol (Setups A and B) with benchmarks/run.py.

This script does not measure anything itself. For every case it starts
benchmarks/run.py exactly as benchmarks/session.py would (one authenticated
principal per run, connection string passed through PG_DSN), so the PostgreSQL
results are produced by the same code as the MongoDB results.

Between runs it only performs the documented setup steps, as the setup
administrator 'postgres', using the SQL files in this folder:
    switch_to_a.sql / switch_to_b.sql      (Setup A = RLS off, Setup B = RLS on)
    pilot_reassign.sql / pilot_restore.sql (pilot teaching-assignment states)
and load_dataset.py (same validated CSV data as MongoDB).

Phases (run from the repository root):
    uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase pilot
    uv run --with "psycopg[binary]" python postgresql/run_pg_batch.py --phase perf --size 1000
    (then --size 10000 and --size 50000)

Every run.py output file is listed in results/postgresql/run_log.csv.
Passwords are asked once (hidden) and never written to disk.
"""
import argparse
import csv
import datetime
import os
import subprocess
import sys
from getpass import getpass
from pathlib import Path

import psycopg
from psycopg.conninfo import make_conninfo

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "postgresql"
sys.path.insert(0, str(ROOT / "benchmarks"))
from run import cases                                   # noqa: E402  (team's case definitions)
sys.path.insert(0, str(HERE))
from load_dataset import load                           # noqa: E402

OBJECT = "public.academic_records"                      # same object for Setup A and Setup B
MODELS = [("baseline", "switch_to_a.sql", "A"), ("hybrid", "switch_to_b.sql", "B")]
LOGIN = {"admin": "uni_admin", "L001": "L001", "L002": "L002", "S00001": "S00001"}
LOG = ROOT / "results" / "postgresql" / "run_log.csv"


def dsn(port, user, pw):
    return make_conninfo(host="localhost", port=port, dbname="university_db", user=user, password=pw)


def psql(port, pw, script):
    env = dict(os.environ, PGPASSWORD=pw)
    subprocess.run(["psql", "-h", "localhost", "-p", port, "-U", "postgres", "-d", "university_db",
                    "-v", "ON_ERROR_STOP=1", "-q", "-f", str(HERE / script)], env=env, check=True)


def run_case(port, pws, model, setup, size, user, state, phase):
    env = dict(os.environ, PG_DSN=dsn(port, LOGIN[user], pws[LOGIN[user]]))
    cmd = [sys.executable, str(ROOT / "benchmarks" / "run.py"), "--db", "pg", "--model", model,
           "--size", size, "--user", user, "--state", state, "--object", OBJECT]
    print(f"\n--- Setup {setup} ({model}) | size {size} | {user} | {state} ---", flush=True)
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    out = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else ""
    LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp", "phase", "setup", "model", "size", "principal", "state",
                        "exit_code", "raw_file"])
        w.writerow([datetime.datetime.now().isoformat(timespec="seconds"), phase, setup, model, size,
                    user, state, res.returncode, Path(out).name if out else ""])
    if res.returncode != 0:
        print(res.stdout + res.stderr)
        raise SystemExit(f"run.py failed for Setup {setup} {size} {user} {state}. Stopping.")
    print(f"saved: results/raw/{Path(out).name}")
    with open(out, newline="") as f:
        rows = list(csv.DictReader(f))
    outcomes = {}
    for r in rows:
        outcomes.setdefault(r["test"], []).append(r["outcome"])
    for test, o in outcomes.items():
        summary = ", ".join(f"{k}={o.count(k)}" for k in sorted(set(o)))
        print(f"  {test}: {len(o)} measured run(s) | {summary}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--phase", choices=["pilot", "perf"], required=True)
    p.add_argument("--size", choices=["1000", "10000", "50000"])
    p.add_argument("--port", default="5432")
    a = p.parse_args()
    if a.phase == "perf" and not a.size:
        p.error("--phase perf needs --size 1000, 10000 or 50000")
    size = "pilot" if a.phase == "pilot" else a.size

    users = ["admin", "S00001", "L001", "L002"] if a.phase == "pilot" else ["L001", "S00001"]
    pws = {"postgres": getpass("Password for setup administrator 'postgres' (hidden): ")}
    for u in users:
        pws[LOGIN[u]] = getpass(f"Password for test user '{LOGIN[u]}' (hidden): ")

    # Check every login before changing anything.
    for login, pw in pws.items():
        with psycopg.connect(dsn(a.port, login, pw)) as c:
            c.execute("SELECT 1")
    print("All logins OK.")

    with psycopg.connect(dsn(a.port, "postgres", pws["postgres"]), autocommit=True) as conn:
        print(conn.execute("SELECT version()").fetchone()[0])
        load(conn, size)

    states = ["original", "reassigned"] if a.phase == "pilot" else ["original"]
    for model, script, setup in MODELS:
        psql(a.port, pws["postgres"], script)
        for state in states:
            if a.phase == "pilot":
                psql(a.port, pws["postgres"], "pilot_reassign.sql" if state == "reassigned" else "pilot_restore.sql")
            for user in users:
                if cases(size, state, user):
                    run_case(a.port, pws, model, setup, size, user, state, a.phase)
        if a.phase == "pilot":
            psql(a.port, pws["postgres"], "pilot_restore.sql")
    print(f"\nPhase '{a.phase}' size {size} finished. Log: results/postgresql/run_log.csv")


if __name__ == "__main__":
    main()
