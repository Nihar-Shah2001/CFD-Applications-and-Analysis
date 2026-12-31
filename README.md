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

This section describes the setup as the cases in this repository implement it. The original 2022 run is described [at the end of the section](#original-2022-run).

- **Solver:** `icoFoam` (transient, incompressible, laminar) has no energy equation, so `my_icoFoam` adds one, following the OpenFOAM wiki guide *How to add temperature transport to icoFoam*. After each PISO loop it solves `∂T/∂t + ∇·(φT) − ∇·(D_T ∇T) = 0` for the non-dimensional temperature θ, using the corrected face flux φ. Temperature is a passive scalar here, with no buoyancy.
- **Properties:** ν = 1/Re = 0.01. D<sub>T</sub> = ν/Pr = 0.0143, assuming Pr = 0.7 (air), because the report doesn't state a Prandtl number.
- **Domain:** 26D × 20D, with the cylinder 8.5D from the inlet, 16.5D from the outlet and 9.5D from the top and bottom (5% blockage).
- **Mesh:** 8 blocks around the cylinder, made with `blockMesh`. The cells next to the cylinder are 0.025D and grow geometrically towards the outer boundaries, giving 39,200 cells.
- **Boundary conditions:**

  | Field | Cylinder walls | Inlet | Outlet | Top / bottom |
  |---|---|---|---|---|
  | p | zero gradient | zero gradient | fixed value 0 | symmetry plane |
  | U | no slip | uniform (1 0 0) | zero gradient | symmetry plane |
  | θ, case 1 | fixed value 1 | fixed value 0 | zero gradient | symmetry plane |
  | θ, case 2 | fixed gradient 1 (unit heat flux into the fluid) | fixed value 0 | zero gradient | symmetry plane |

- **Numerics:** Euler time stepping with Δτ = 0.005, which keeps the maximum Courant number below 0.75. The schemes are Gauss linear for `div(phi,U)` and Gauss upwind for `div(phi,T)`. The linear solvers are PCG with DIC for p, symmetric Gauss-Seidel for U, and PBiCG with DILU for θ. The flow starts from rest and runs to τ = 200.
- **Outputs:** the `forceCoeffs` function object records C<sub>D</sub> and C<sub>L</sub>. A coded function object records the area-averaged Nusselt number: the mean of ∂θ/∂n at the wall for case 1, and the mean of 1/θ<sub>w</sub> for case 2.

### Original 2022 run

The original case files were lost, and the cases in this repository were rebuilt in 2026 from the internship report. The original run differed in a few ways:

- **Mesh:** the report describes 4 blocks of 100 × 100 cells (40,000 cells), graded by a factor of 100 towards the cylinder. A 4-block rectangular mesh can't leave a hole for the cylinder, so the rebuilt mesh uses the usual 8 blocks at about the same cell count.
- **Grid independence:** this was checked in non-dimensional form in 2022. It hasn't been repeated for the rebuilt mesh.
- **Temperature solver:** the 2022 run used BiCCG with DILU for T. That is the same method as PBiCG with DILU, under the solver name older OpenFOAM releases used.
- **Tools and runtime:** OpenFOAM v2112, with ParaView for post-processing and animations and Tecplot 360 for plots. The run took about 36 hours in parallel on an Intel i5 workstation with 4 GB of RAM, plus 6 hours to reconstruct the decomposed case. The rebuilt isothermal case takes about 30 minutes on 4 cores of an Apple-silicon Mac.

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

The solver and cases need OpenFOAM v2112, and they have been tested on it. To run them:

```sh
# Build the solver (Allrun also does this if my_icoFoam is missing)
cd solver/my_icoFoam && wmake

# Run a case: blockMesh, checkMesh, decomposePar, 4-core run, reconstructPar
cd ../../cases/isothermal && ./Allrun          # or ./Allrun -serial
./Allclean                                      # remove all output
```

The transient start-up and the steady periodic state are the early and late parts of the same run. The results are written to:

- `postProcessing/forceCoeffs/0/coefficient.dat`: C<sub>D</sub> and C<sub>L</sub> at every step
- `postProcessing/nusselt.dat`: the cylinder's average Nusselt number at every step
- the time directories (every 0.5): U, p and T fields for ParaView

To summarise a finished run, use the analysis script. It needs only the Python standard library; the `--plot` option also needs matplotlib.

```sh
python3 scripts/analyse.py cases/isothermal                  # statistics over τ = 150 to the end
python3 scripts/analyse.py cases/isothermal --start 100      # a different averaging window
python3 scripts/analyse.py cases/isothermal --plot history.png
```

It reports the Strouhal number (from the upward zero crossings of C<sub>L</sub>), the mean and amplitude of C<sub>D</sub>, the amplitude and rms of C<sub>L</sub>, and the mean Nusselt number.

**Check of the rebuilt isothermal case.** Shedding is fully developed by τ = 150. Over τ = 150–200, `analyse.py` gives the values below, compared with the reference thesis plot in the report (τ = 333–339):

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
scripts/analyse.py           Strouhal number, drag, lift and Nusselt number from a finished run
docs/internship-report.pdf   full internship report (setup, solver changes, validation)
media/images/                result snapshots
media/videos/                result animations (stored with Git LFS)
```

The videos are stored with [Git LFS](https://git-lfs.com). Run `git lfs install` before cloning to download them; without it, a clone has only small pointer files in their place.

## Acknowledgements

Prof. Atul Sharma (Department of Mechanical Engineering, IIT Bombay), for supervising the internship and allowing his thesis problem to be reproduced. The temperature-transport changes to `icoFoam` follow the OpenFOAM wiki guide by Mike Jaworski.

## Licence

[MIT](LICENSE), except `solver/my_icoFoam/`. That solver is a modified copy of OpenFOAM's `icoFoam`, so it is covered by OpenFOAM's licence, the [GNU GPL v3 or later](https://www.gnu.org/licenses/gpl-3.0.html), as its file headers state.
