"""The starting arrangement, and the measures of the paper."""
import csv
import os
import random

from cc3d.core.PySteppables import SteppableBasePy

from settings import CELL_TYPES, RUN

SAMPLE_EVERY = 250          # MCS between two rows of measures.csv
SMALLEST_CONTACT = 0.05     # pieces are joined by contacts of at least this share of the smaller cell's surface


class StartSteppable(SteppableBasePy):
    """Gives the 193 cells their types, which were drawn at random for each simulation.

    In most simulations the cells have their types from the start. In some, all are of type A through the first MCS (MCS 0)
    and are given their types after it. The column types_given of simulations.csv says which.
    """

    def start(self):
        if not RUN["types_after_first_mcs"]:
            self.give_types()

    def step(self, mcs):
        if mcs == 0 and RUN["types_after_first_mcs"]:
            self.give_types()

    def give_types(self):
        cells = sorted(self.cell_list, key=lambda cell: cell.id)
        types = list(RUN["types"])
        if not types:                                   # a new row of simulations.csv may leave starting_types empty
            types = [name for name, number in zip(CELL_TYPES, RUN["cells"]) for _ in range(number)]
            random.Random(RUN["seed"]).shuffle(types)
        if len(types) != len(cells):
            raise ValueError("the aggregate has %d cells, and simulations.csv gives types to %d" % (len(cells), len(types)))
        for cell, name in zip(cells, types):
            cell.type = CELL_TYPES.index(name) + 1


class MeasureSteppable(SteppableBasePy):
    """Writes the measures of the paper to measures.csv, and the final contacts to cells.csv and contacts.csv."""

    def start(self):
        self.rows = []

    def step(self, mcs):
        if mcs % SAMPLE_EVERY == 0 or mcs == RUN["final_mcs"]:
            self.rows.append(self.measure(mcs))
            self.write("measures.csv", self.rows)
        if mcs == RUN["final_mcs"]:
            types, contacts, _ = self.contact_graph()
            self.write("cells.csv", [{"cell": c, "type": CELL_TYPES[t - 1]} for c, t in sorted(types.items())])
            self.write("contacts.csv", [{"cell_1": a, "cell_2": b, "area": area} for (a, b), area in sorted(contacts.items())])

    def contact_graph(self):
        """The type of every cell, the contact area of every touching pair, and each cell's area of contact with the medium."""
        types, contacts, medium = {}, {}, {}
        for cell in self.cell_list:
            types[cell.id], medium[cell.id] = cell.type, 0.0
            for neighbour, area in self.get_cell_neighbor_data_list(cell):
                if neighbour is None:
                    medium[cell.id] += area
                elif cell.id < neighbour.id:
                    contacts[cell.id, neighbour.id] = float(area)
        return types, contacts, medium

    def measure(self, mcs):
        types, contacts, medium = self.contact_graph()
        cells, total = len(types), sum(contacts.values())
        surface = dict(medium)
        for (a, b), area in contacts.items():
            surface[a] += area
            surface[b] += area
        like = {pair: area for pair, area in contacts.items() if types[pair[0]] == types[pair[1]]}
        touch_like = {cell for pair in like for cell in pair}
        firm = [(a, b) for (a, b), area in like.items() if area >= SMALLEST_CONTACT * min(surface[a], surface[b])]

        row = {"mcs": mcs}
        for t, number in enumerate(RUN["cells"], start=1):
            name = CELL_TYPES[t - 1]
            own = [cell for cell in types if types[cell] == t]
            share = sum(area for (a, _), area in like.items() if types[a] == t) / total if total else 0.0
            chance = number * (number - 1) / (cells * (cells - 1))
            row["like_adjacency_" + name] = share / chance
            row["no_like_neighbour_" + name] = sum(cell not in touch_like for cell in own) / number
            row["pieces_per_cell_" + name] = pieces(own, firm) / number
            row["medium_exposure_" + name] = sum(medium[cell] for cell in own) / sum(surface[cell] for cell in own)
        row["no_like_neighbour"] = 1 - len(touch_like) / cells
        row["aggregate_pieces"] = pieces(types, contacts)
        row["like_contact_share"] = sum(like.values()) / total if total else 0.0
        return row

    def write(self, name, rows):
        """Into the output folder of the simulation. Player has none unless its settings ask it to save output."""
        if self.output_dir is None or not rows:
            return
        os.makedirs(self.output_dir, exist_ok=True)
        with open(os.path.join(self.output_dir, name), "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def pieces(cells, pairs):
    """The number of groups of cells joined by the given pairs."""
    group = {cell: cell for cell in cells}

    def root(cell):
        while group[cell] != cell:
            cell = group[cell]
        return cell

    for a, b in pairs:
        if a in group and b in group:
            group[root(a)] = root(b)
    return sum(group[cell] == cell for cell in group)
