# Colouring a cell aggregate by preferential heterotypic adhesion

The simulations of *Computational morphogenesis shows that preferential heterotypic adhesion colours cell aggregates of three to
six types, optimally and robustly* (Chen K, Truong K). They run in [CompuCell3D](https://compucell3d.org) 4.6.0.

An aggregate of 193 cells holds two to six fixed cell types. A contact between cells of one type costs more than a contact between
cells of different types, by *d*. Nothing else differs between the types, and nothing else acts on the cells.

## Install

Download this repository (the green *Code* button, then *Download ZIP*, and unpack it) or clone it:

    git clone https://github.com/truong-laboratory/heterotypic-adhesion-colouring.git
    cd heterotypic-adhesion-colouring

Then, in its folder, with [conda](https://conda-forge.org/download/):

    conda env create -f environment.yml
    conda activate colouring

If you already have CompuCell3D 4.6.0, use its environment and skip this step.

## Watch a simulation

    python -m cc3d.player5 -i colouring/colouring.cc3d

This opens CompuCell3D Player. If the simulation does not start by itself, press Play. It runs
`strength-d30-01`, three types at d 30. To watch another, change the name in `colouring/Simulation/settings.py` to any other in the table below or in `simulations.csv`, and open the project again.

## Run simulations without the Player

    python run.py strength-d30-01 --mcs 1000    a short test, about a minute
    python run.py strength-d30-01               one simulation, about 10 to 45 minutes
    python run.py share70-d30                   every simulation of one id
    python run.py --figure 3d --jobs 4          every simulation in Figure 3d, four at a time
    python run.py --list                        all 167

Each simulation writes a folder in `results/`. A simulation that is already there is skipped, so delete the folder of a short test
before running the same one in full.

| file | what it holds |
|---|---|
| `measures.csv` | the measures of the paper every 250 MCS and at the end, for each type (A to F) and for the aggregate |
| `cells.csv`, `contacts.csv` | the type of each cell, and the area of contact of each touching pair, at the end |
| `log.txt` | what CompuCell3D printed |

`python best_colouring.py results/strength-d30-01` then finds the best colouring that the final contacts allow, as in Figure 4.

The same simulation gives the same numbers each time, since its seed and starting types are stored. `published.csv` holds the
measures behind the paper at MCS 1,000 and at the end, so `python compare.py` checks what is in `results/` against them, a short test
included.

## The simulations

A simulation is named by its id and a number, such as `strength-d30-01`. `colouring/Simulation/simulations.csv` has one row for each,
with its figure panels, the number of cells of each type, the contact costs, the seed, the last MCS, the starting types,
and whether the cells had their types from the start or were given them after the first MCS.

<!-- table -->
| id | what it varies | simulations | figure panels |
|---|---|---|---|
| `strength-d0` | three types, d 0 | 6 | 1b, 1c |
| `strength-d1.5` | three types, d 1.5 | 3 | 1b |
| `strength-d6` | three types, d 6 | 4 | 4c |
| `strength-d6.25` | three types, d 6.25 | 3 | 1b |
| `strength-d12.5` | three types, d 12.5 | 16 | 1b, 1c, 2b, 3b, 3c, 4c |
| `strength-d15` | three types, d 15 | 3 | 1b |
| `strength-d17` | three types, d 17 | 3 | 1b |
| `strength-d20` | three types, d 20 | 3 | 1b |
| `strength-d30` | three types, d 30 | 17 | 1b, 1c, 2b, 2c, 3d, 3e, 4b, 4c |
| `strength-d50` | three types, d 50 | 3 | 1b, 1c, 2c |
| `strength-d100` | three types, d 100 | 3 | 1b, 1c, 2c |
| `strength-d200` | three types, d 200 | 3 | 1b, 1c, 2c |
| `strength-d400` | three types, d 400 | 3 | 1b, 1c, 2c |
| `lowered-d2` | three types, unlike cost lowered to make d 2 | 3 | 1b, 1c |
| `lowered-d4` | three types, unlike cost lowered to make d 4 | 3 | 1b, 1c |
| `lowered-d6` | three types, unlike cost lowered to make d 6 | 3 | 1b, 1c |
| `types2-d30` | two types, d 30 | 7 | 2c, 4b |
| `types2-d50` | two types, d 50 | 3 | 2c |
| `types2-d100` | two types, d 100 | 3 | 2c |
| `types2-d200` | two types, d 200 | 3 | 2c |
| `types2-d400` | two types, d 400 | 7 | 2c, 4b |
| `types4-d12.5` | four types, d 12.5 | 7 | 2b, 4c |
| `types4-d30` | four types, d 30 | 3 | 2b |
| `types5-d12.5` | five types, d 12.5 | 7 | 2b, 4c |
| `types5-d30` | five types, d 30 | 3 | 2b |
| `types6-d12.5` | six types, d 12.5 | 7 | 2b, 4c |
| `types6-d30` | six types, d 30 | 3 | 2b |
| `share10-d12.5` | three types, one with 10% of the cells, d 12.5 | 3 | text only |
| `share40-d12.5` | three types, one with 40% of the cells, d 12.5 | 3 | 3b, 3c |
| `share50-d12.5` | three types, one with 50% of the cells, d 12.5 | 3 | 3b, 3c |
| `share60-d12.5` | three types, one with 60% of the cells, d 12.5 | 3 | 3b, 3c |
| `share70-d12.5` | three types, one with 70% of the cells, d 12.5 | 3 | 3b, 3c |
| `share10-d30` | three types, one with 10% of the cells, d 30 | 4 | 4b |
| `share40-d30` | three types, one with 40% of the cells, d 30 | 4 | 3d, 3e, 4b |
| `share50-d30` | three types, one with 50% of the cells, d 30 | 4 | 3d, 3e, 4b |
| `share60-d30` | three types, one with 60% of the cells, d 30 | 4 | 3d, 3e, 4b |
| `share70-d30` | three types, one with 70% of the cells, d 30 | 4 | 3d, 3e, 4b |
<!-- end of table -->

The diamonds of Figure 2 and Figure 3d show simulations at MCS 17,750, Figure 3e shows them as they run, and the other panels show
them at the end. Simulations marked "text only" are described in the Results and not plotted. Each simulation ended
once its arrangement had stopped changing or when its time ran out, and `final_mcs` is the MCS it reached.

To try your own, add a row to `simulations.csv` with a new name and seed, and leave
`starting_types` empty to have the types shuffled. The numbers of cells must add up to 193.

## The files

| file | what it is |
|---|---|
| `colouring/colouring.cc3d` | the CompuCell3D project |
| `colouring/Simulation/model.py` | the model: lattice, contact costs, volume, connectivity |
| `colouring/Simulation/colouringSteppables.py` | the starting arrangement and the measures |
| `colouring/Simulation/settings.py` | which simulation to run |
| `colouring/Simulation/simulations.csv` | the values of every simulation |
| `run.py`, `best_colouring.py`, `compare.py` | the command-line tools above |

## Licence

MIT, see `LICENSE`.
