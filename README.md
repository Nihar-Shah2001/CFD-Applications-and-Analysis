# Flow over a Heated Square Cylinder (OpenFOAM)

CFD study from my summer research internship at the CFD Lab, IIT Bombay (June 2022), under Prof. Atul Sharma. I simulated 2-D laminar flow past a heated square cylinder at Re = 100 in OpenFOAM, and validated the results against the reference thesis results from Prof. Sharma's group.

![Steady periodic state: velocity vectors, pressure with streamlines, vorticity, temperature, and the lift, drag and Nusselt number over time](media/images/steady-periodic.png)

## Problem

Unconfined flow over a square cylinder of side D at Re = 100, non-dimensionalised with ρ = 1, U = 1 and D = 1 (so ν = 0.01). Heat transfer from the cylinder is solved alongside the flow in two thermal cases:

| Case | Cylinder wall condition | Runs |
|---|---|---|
| 1 | Constant wall temperature (isothermal) | transient start-up, steady periodic state |
| 2 | Constant heat flux | transient start-up, steady periodic state |

## Method

- **Solver:** `icoFoam` (transient, incompressible, laminar) has no energy equation, so I built `my_icoFoam`. It adds a temperature field and solves `∂T/∂t + ∇·(φT) − ∇·(D_T ∇T) = 0` after each PISO loop, following the OpenFOAM wiki's *How to add temperature transport to icoFoam* guide. The discretisation is Gauss upwind for `div(phi,T)` and the solver is BiCCG with DILU for T.
- **Mesh:** 4 blocks of 100 × 100 cells (40,000 cells), graded towards the cylinder walls, on the domain from the reference thesis. Grid independence was checked in non-dimensional form.
- **Boundary conditions:**

  | Field | Cylinder walls | Inlet | Outlet | Top / bottom |
  |---|---|---|---|---|
  | p | zero gradient | zero gradient | fixed value 0 | symmetry plane |
  | U | no slip | uniform (1 0 0) | zero gradient | symmetry plane |
  | T | uniform 1 | uniform 0 | zero gradient | symmetry plane |

- **Tools:** OpenFOAM v2112, ParaView for post-processing and animations, Tecplot 360 for plots. The run took about 36 hours in parallel on an Intel i5 workstation with 4 GB RAM, plus 6 hours to reconstruct the decomposed case.

## Results

- In the steady periodic state the wake sheds a regular von Kármán vortex street. C<sub>L</sub> completes one cycle for every two cycles of C<sub>D</sub> and Nu, as expected for alternating vortex shedding.
- The Strouhal number from the C<sub>L</sub> history matched the reference thesis to within 5%.
- The transient runs follow the flow from rest as the wake develops and vortex shedding begins, until it settles into the steady periodic state.

| | |
|---|---|
| Steady periodic state | [media/videos/steady-periodic.mp4](media/videos/steady-periodic.mp4) (27 MB) |
| Transient start-up | [media/videos/transient.mp4](media/videos/transient.mp4) (53 MB) |

![Transient start-up: velocity, pressure, vorticity and temperature fields](media/images/transient.png)

## Running the simulations

The original case files were lost, so the solver and cases in this repository were rebuilt in 2026 from the report and tested on OpenFOAM v2112. To run them:

```sh
# Build the solver (Allrun also does this if my_icoFoam is missing)
cd solver/my_icoFoam && wmake

# Run a case: blockMesh, checkMesh, decomposePar, 4-core run, reconstructPar
cd ../../cases/isothermal && ./Allrun          # or ./Allrun -serial
./Allclean                                      # remove all output
```

Each case runs from rest to τ = 200, with Δτ = 0.005. The transient start-up and the steady periodic state are the early and late parts of the same run. The results are written to:

- `postProcessing/forceCoeffs/0/coefficient.dat`: C<sub>D</sub> and C<sub>L</sub> at every step
- `postProcessing/nusselt.dat`: the cylinder's average Nusselt number at every step
- the time directories (every 0.5): U, p and T fields for ParaView

The rebuilt cases differ from the original description in four places:

- **Mesh:** a 4-block rectangular mesh can't leave a hole for the cylinder, so these cases use the usual 8 blocks around it. The cells next to the cylinder are 0.025D and grow outwards, giving 39,200 cells in total, close to the original 40,000.
- **Domain:** the dimensions (26D × 20D, with 8.5D upstream and 16.5D downstream) were read off the report's mesh figure.
- **Prandtl number:** the report doesn't give one, so Pr = 0.7 (air) is assumed, giving D<sub>T</sub> = ν/Pr.
- **Heat-flux boundary condition:** in non-dimensional form, the constant-heat-flux wall has a temperature gradient of 1 into the fluid.

**Check of the rebuilt isothermal case.** One full run took 30 minutes on 4 cores of an Apple-silicon Mac. Shedding is fully developed by τ = 150. Over τ = 150–200 the run gives the values below, compared with the reference thesis plot in the report (τ = 333–339):

| | Rebuilt case | Reference plot |
|---|---|---|
| Strouhal number | 0.149 | ≈ 0.149 (C<sub>L</sub> period ≈ 6.7) |
| Mean C<sub>D</sub> | 1.51 | ≈ 1.50 (between 1.48 and 1.51) |
| C<sub>L</sub> amplitude | 0.27 | ≈ 0.25 |
| Mean Nu (Pr = 0.7) | 4.42 | not plotted |

The constant-heat-flux case uses the same mesh and flow settings. It has been tested on a short run only.

## Repository contents

```
cases/isothermal/            case 1: constant wall temperature
cases/constant-heat-flux/    case 2: constant heat flux
solver/my_icoFoam/           icoFoam with temperature transport (OpenFOAM v2112)
docs/internship-report.pdf   full internship report (setup, solver changes, validation)
media/images/                result snapshots
media/videos/                result animations (stored with Git LFS)
```

The videos are stored with [Git LFS](https://git-lfs.com). Run `git lfs install` before cloning to download them; without it, a clone has only small pointer files in their place.

## Acknowledgements

Prof. Atul Sharma (Department of Mechanical Engineering, IIT Bombay), for supervising the internship and allowing his thesis problem to be reproduced. The temperature-transport changes to `icoFoam` follow the OpenFOAM wiki guide by Mike Jaworski.

## Licence

[MIT](LICENSE), except `solver/my_icoFoam/`. That solver is a modified copy of OpenFOAM's `icoFoam`, so it is covered by OpenFOAM's licence, the [GNU GPL v3 or later](https://www.gnu.org/licenses/gpl-3.0.html), as its file headers state.
