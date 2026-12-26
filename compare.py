"""Compares every finished simulation in results/ with the measures behind the paper (published.csv).

    python compare.py [--out results]
"""
import argparse
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=os.path.join(HERE, "results"))
    a = p.parse_args()
    same = compared = 0
    with open(os.path.join(HERE, "published.csv"), newline="", encoding="utf-8") as f:
        for want in csv.DictReader(f):
            path = os.path.join(a.out, want["simulation"], "measures.csv")
            if not os.path.exists(path):
                continue
            with open(path, newline="", encoding="utf-8") as g:
                got = {row["mcs"]: row for row in csv.DictReader(g)}.get(want["mcs"])
            if got is None:
                continue                                 # a short test that did not reach this MCS
            compared += 1
            wrong = [k for k, v in want.items() if k not in ("simulation", "mcs") and v != "" and abs(float(v) - float(got[k])) > 1e-6]
            same += not wrong
            if wrong:
                print("%s differs at MCS %s in %s" % (want["simulation"], want["mcs"], ", ".join(wrong)))
    print("%d of %d compared readings are the same as in the paper" % (same, compared))


if __name__ == "__main__":
    main()
