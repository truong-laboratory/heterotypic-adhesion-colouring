"""Run simulations of the paper from the command line, without the graphical Player.

    python run.py --list                      every simulation, by id
    python run.py strength-d30-01             one simulation
    python run.py strength-d30 share70-d30    every simulation of these ids
    python run.py --figure 3d                 every simulation that a figure panel shows
    python run.py --all --jobs 4              all of them, four at a time
    python run.py strength-d30-01 --mcs 1000  a short test

Results go to results/<simulation>/ (see README.md). One that is already finished is skipped.
"""
import argparse
import csv
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "colouring", "colouring.cc3d")
TABLE = os.path.join(HERE, "colouring", "Simulation", "simulations.csv")


def run(row, out, mcs):
    import cc3d
    name, folder = row["simulation"], os.path.join(out, row["simulation"])
    if os.path.exists(os.path.join(folder, "contacts.csv")):
        return name + ": already done"
    os.makedirs(folder, exist_ok=True)
    env = dict(os.environ, COLOURING_SIMULATION=name)
    if mcs is not None:
        env["COLOURING_MCS"] = str(mcs)
    script = os.path.join(os.path.dirname(cc3d.__file__), "run_script.py")
    began = time.time()
    with open(os.path.join(folder, "log.txt"), "w") as log:
        subprocess.run([sys.executable, script, "-i", PROJECT, "-o", folder, "--current-dir", folder],
                       stdout=log, stderr=subprocess.STDOUT, env=env, cwd=folder)
    if not os.path.exists(os.path.join(folder, "contacts.csv")):
        return name + ": FAILED, see " + os.path.join(folder, "log.txt")
    return "%s: done in %.0f s" % (name, time.time() - began)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("simulations", nargs="*", help="ids, with or without the number at the end")
    p.add_argument("--figure", help="a figure panel, such as 1b")
    p.add_argument("--all", action="store_true")
    p.add_argument("--list", action="store_true")
    p.add_argument("--jobs", type=int, default=1, help="simulations at a time")
    p.add_argument("--mcs", type=int, help="stop early, for a test")
    p.add_argument("--out", default=os.path.join(HERE, "results"))
    a = p.parse_args()

    with open(TABLE, newline="", encoding="utf-8") as f:
        table = list(csv.DictReader(f))
    known = {r["simulation"] for r in table} | {r["simulation_id"] for r in table}
    for name in a.simulations:
        if name not in known:
            p.error("no simulation is named %s; see --list" % name)
    chosen = [r for r in table if a.all or r["simulation"] in a.simulations or r["simulation_id"] in a.simulations
              or (a.figure and a.figure in r["figures"].split())]
    if a.list:
        for r in chosen or table:
            print("%-24s figures %-18s cells %-20s d %-5s seed %s" % (r["simulation"], r["figures"] or "-", r["cells_of_each_type"], r["d"], r["seed"]))
        return
    if not chosen:
        p.error("name a simulation, or use --figure, --all or --list")
    with ThreadPoolExecutor(max(1, a.jobs)) as pool:
        for line in pool.map(lambda r: run(r, os.path.abspath(a.out), a.mcs), chosen):
            print(line, flush=True)


if __name__ == "__main__":
    main()
