"""Open colouring.cc3d in CompuCell3D Player, or use run.py. The simulation to run is named in settings.py,
the model is in model.py, and the starting arrangement and the measures are in colouringSteppables.py."""
from cc3d import CompuCellSetup

from model import model
from colouringSteppables import MeasureSteppable, StartSteppable

CompuCellSetup.set_simulation_xml_description(model())
CompuCellSetup.register_steppable(steppable=StartSteppable(frequency=1))
CompuCellSetup.register_steppable(steppable=MeasureSteppable(frequency=1))
CompuCellSetup.run()
