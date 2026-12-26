"""Which simulation to run, and its values from simulations.csv."""
import csv
import os

# ---------------------------------------------------------------------------
# To run another simulation of the paper in CompuCell3D Player, change this name
# to any other in the first column of simulations.csv. run.py sets it for you.
SIMULATION = "strength-d30-01"
# ---------------------------------------------------------------------------

SIMULATION = os.environ.get("COLOURING_SIMULATION", SIMULATION)
CELL_TYPES = ["A", "B", "C", "D", "E", "F"]


def load(name):
    """The row of simulations.csv for one simulation, as numbers."""
    table = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simulations.csv")
    with open(table, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["simulation"] == name:
                return {
                    "name": name,
                    "cells": [int(n) for n in row["cells_of_each_type"].split("+")],
                    "like": float(row["like_cost"]),
                    "unlike": float(row["unlike_cost"]),
                    "seed": int(row["seed"]),
                    "types": row["starting_types"],
                    "types_after_first_mcs": row["types_given"] == "after MCS 0",
                    "final_mcs": int(os.environ.get("COLOURING_MCS", row["final_mcs"])),
                }
    raise SystemExit("simulations.csv has no simulation named " + name)


RUN = load(SIMULATION)
