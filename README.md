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

## Repository contents

```
docs/internship-report.pdf   full internship report (setup, solver changes, validation)
media/images/                result snapshots
media/videos/                result animations (stored with Git LFS)
```

The videos are stored with [Git LFS](https://git-lfs.com). Run `git lfs install` before cloning to download them; without it, a clone has only small pointer files in their place.

## Acknowledgements

Prof. Atul Sharma (Department of Mechanical Engineering, IIT Bombay), for supervising the internship and allowing his thesis problem to be reproduced. The temperature-transport changes to `icoFoam` follow the OpenFOAM wiki guide by Mike Jaworski.

## Licence

[MIT](LICENSE)
