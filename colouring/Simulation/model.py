"""Preferential heterotypic adhesion in a cellular Potts model.

Cells of two to six fixed types differ only in what their contacts cost. A contact
between cells of one type costs more than a contact between cells of different types.
"""
from cc3d.core.XMLUtils import ElementCC3D

from settings import CELL_TYPES, RUN

MEDIUM_COST = 12.0          # contact cost between a cell and the medium


def model():
    root = ElementCC3D("CompuCell3D", {"Version": "4.6.0"})

    potts = root.ElementCC3D("Potts")
    potts.ElementCC3D("Dimensions", {"x": 120, "y": 120, "z": 1})
    potts.ElementCC3D("Steps", {}, RUN["final_mcs"] + 1)
    potts.ElementCC3D("Temperature", {}, 25)
    potts.ElementCC3D("NeighborOrder", {}, 2)
    potts.ElementCC3D("RandomSeed", {}, RUN["seed"])

    types = root.ElementCC3D("Plugin", {"Name": "CellType"})
    types.ElementCC3D("CellType", {"TypeId": 0, "TypeName": "Medium"})
    for i, name in enumerate(CELL_TYPES):
        types.ElementCC3D("CellType", {"TypeId": i + 1, "TypeName": name})

    volume = root.ElementCC3D("Plugin", {"Name": "Volume"})
    volume.ElementCC3D("TargetVolume", {}, 25)
    volume.ElementCC3D("LambdaVolume", {}, 2)

    # the mechanism: like contacts cost more than unlike ones
    contact = root.ElementCC3D("Plugin", {"Name": "Contact"})
    contact.ElementCC3D("Energy", {"Type1": "Medium", "Type2": "Medium"}, 0.0)
    for i, a in enumerate(CELL_TYPES):
        contact.ElementCC3D("Energy", {"Type1": "Medium", "Type2": a}, MEDIUM_COST)
        for b in CELL_TYPES[i:]:
            contact.ElementCC3D("Energy", {"Type1": a, "Type2": b}, RUN["like"] if a == b else RUN["unlike"])
    contact.ElementCC3D("NeighborOrder", {}, 2)

    # each cell stays in one piece
    connected = root.ElementCC3D("Plugin", {"Name": "ConnectivityGlobal"})
    for name in CELL_TYPES:
        connected.ElementCC3D("Penalty", {"Type": name}, 10000)

    for name in ("CenterOfMass", "NeighborTracker", "PixelTracker"):
        root.ElementCC3D("Plugin", {"Name": name})

    # a loose round aggregate, of 193 cells, which StartSteppable gives their types
    blob = root.ElementCC3D("Steppable", {"Type": "BlobInitializer"}).ElementCC3D("Region")
    blob.ElementCC3D("Center", {"x": 60, "y": 60, "z": 0})
    blob.ElementCC3D("Radius", {}, 47)
    blob.ElementCC3D("Gap", {}, 2)
    blob.ElementCC3D("Width", {}, 4)
    blob.ElementCC3D("Types", {}, "A")
    return root
