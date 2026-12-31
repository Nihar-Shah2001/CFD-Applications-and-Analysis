# Flow over a Heated Square Cylinder (OpenFOAM)

CFD study from my summer research internship at the CFD Lab, IIT Bombay (June 2022), under Prof. Atul Sharma. I simulated 2-D laminar flow past a heated square cylinder at Re = 100 in OpenFOAM, and validated the results against the reference thesis results from Prof. Sharma's group.

![Steady periodic state: velocity vectors, pressure with streamlines, vorticity, temperature, and the lift, drag and Nusselt number over time](media/images/steady-periodic.png)

## Repository contents

```
cases/isothermal/            case 1: constant wall temperature
cases/constant-heat-flux/    case 2: constant heat flux
solver/my_icoFoam/           icoFoam with temperature transport (OpenFOAM v2112)
scripts/analyse.py           Strouhal number, drag, lift and Nusselt number from a finished run
docs/internship-report.pdf   full internship report (setup, solver changes, validation)
media/images/                result snapshots
media/videos/                result animations (stored with Git LFS)
media/results/               force and Nusselt histories and summaries from the cases above
```

The videos are stored with [Git LFS](https://git-lfs.com). Run `git lfs install` before cloning to download them; without it, a clone has only small pointer files in their place.

## Problem

Unconfined flow over a square cylinder of side D at Re = 100, non-dimensionalised with ρ = 1, U = 1 and D = 1 (so ν = 0.01). Heat transfer from the cylinder is solved alongside the flow in two thermal cases. The full setup is in the internship report [1], and the same problem is studied in [2].

| Case | Cylinder wall condition | Runs |
|---|---|---|
| 1 | Constant wall temperature (isothermal) | transient start-up, steady periodic state |
| 2 | Constant heat flux | transient start-up, steady periodic state |

## Method

- **Solver:** `icoFoam` (transient, incompressible, laminar) has no energy equation, so `my_icoFoam` adds one, following the OpenFOAM wiki guide [*How to add temperature to icoFoam*](https://openfoamwiki.net/index.php/How_to_add_temperature_to_icoFoam) [3]. After each PISO loop it solves the transport equation for the temperature T:

  $$\frac{\partial T}{\partial t} + \nabla \cdot (\phi\,T) - \nabla \cdot (D_T \nabla T) = 0$$

  Here φ is the corrected face flux from the PISO loop. In these cases T is the non-dimensional temperature θ, a passive scalar with no buoyancy.
- **Properties:** ν = 1/Re = 0.01. D<sub>T</sub> = ν/Pr = 0.0143, with Pr = 0.7 (air).
- **Domain:** 26D × 20D, with the cylinder 8.5D from the inlet, 16.5D from the outlet and 9.5D from the top and bottom (5% blockage).
- **Mesh:** 4 blocks of 100 × 100 cells (40,000 cells) meet at the cylinder centre. Each block is graded geometrically by a factor of about 100, finest at the centre. The grading is split into two segments with the same growth rate, so that a cell face lies exactly on each cylinder wall. `topoSet` and `subsetMesh` then remove the 5,538 cells inside the cylinder, leaving 34,462 cells. Cells next to the walls are about 0.03D. Grid independence was checked in non-dimensional form.
- **Boundary conditions:**

  | Field | Cylinder walls | Inlet | Outlet | Top / bottom |
  |---|---|---|---|---|
  | p | zero gradient | zero gradient | fixed value 0 | symmetry plane |
  | U | no slip | uniform (1 0 0) | zero gradient | symmetry plane |
  | θ, case 1 | fixed value 1 | fixed value 0 | zero gradient | symmetry plane |
  | θ, case 2 | fixed gradient 1 (unit heat flux into the fluid) | fixed value 0 | zero gradient | symmetry plane |

- **Numerics:** Euler time stepping with Δτ = 0.002, which keeps the maximum Courant number below 0.71. The schemes are Gauss linear for `div(phi,U)` and Gauss upwind for `div(phi,T)`. The linear solvers are PCG with DIC for p, symmetric Gauss-Seidel for U, and PBiCG with DILU for θ (named BiCCG in older OpenFOAM releases). The flow starts from rest and runs to τ = 200.
- **Outputs:** the `forceCoeffs` function object records C<sub>D</sub> and C<sub>L</sub>. A coded function object records the area-averaged Nusselt number: the mean of ∂θ/∂n at the wall for case 1, and the mean of 1/θ<sub>w</sub> for case 2.
- **Tools:** OpenFOAM v2112 [4], with ParaView for post-processing and animations and Tecplot 360 for plots. The internship run took about 36 hours in parallel on an Intel i5 workstation with 4 GB of RAM, plus 6 hours to reconstruct the decomposed case.

## Running the simulations

The solver and cases need OpenFOAM v2112: see the [OpenFOAM installation guide](https://www.openfoam.com/download/). In an OpenFOAM shell:

```sh
# Build the solver (Allrun also does this if my_icoFoam is missing)
cd solver/my_icoFoam && wmake

# Run a case: blockMesh, topoSet, subsetMesh, checkMesh, decomposePar,
# 4-core run, reconstructPar
cd ../../cases/isothermal && ./Allrun          # or ./Allrun -serial
./Allclean                                      # remove all output
```

The initial conditions are kept in `0.orig/`. `Allrun` copies them to `0/` once the mesh is final. The transient start-up and the steady periodic state are the early and late parts of the same run. The results are written to:

- `postProcessing/forceCoeffs/0/coefficient.dat`: C<sub>D</sub> and C<sub>L</sub> at every step
- `postProcessing/nusselt.dat`: the cylinder's average Nusselt number at every step
- the time directories (every 0.5): U, p and T fields for ParaView

To summarise a finished run, use the analysis script. It needs only [Python 3](https://www.python.org/downloads/) and its standard library; the `--plot` option also needs [matplotlib](https://matplotlib.org/stable/install/index.html).

```sh
python3 scripts/analyse.py cases/isothermal                  # statistics over τ = 150 to the end
python3 scripts/analyse.py cases/isothermal --start 100      # a different averaging window
python3 scripts/analyse.py cases/isothermal --plot history.png
```

It reports the Strouhal number (from the upward zero crossings of C<sub>L</sub>), the mean and amplitude of C<sub>D</sub>, the amplitude and rms of C<sub>L</sub>, and the mean Nusselt number.

## Results

- In the steady periodic state the wake sheds a regular von Kármán vortex street. C<sub>L</sub> completes one cycle for every two cycles of C<sub>D</sub> and Nu, as expected for alternating vortex shedding.
- The internship report [1] states that the Strouhal number from its C<sub>L</sub> history matched the reference thesis to within 5%.
- The transient runs follow the flow from rest as the wake develops and vortex shedding begins, until it settles into the steady periodic state.

| | |
|---|---|
| Steady periodic state | [media/videos/steady-periodic.mp4](media/videos/steady-periodic.mp4) (27 MB) |
| Transient start-up | [media/videos/transient.mp4](media/videos/transient.mp4) (53 MB) |

![Transient start-up: velocity, pressure, vorticity and temperature fields](media/images/transient.png)

### Results of these cases

Both cases were run to τ = 200 with `Allrun` on 4 cores of an Apple-silicon Mac. `scripts/analyse.py` averages over τ = 150 to 200, when the flow is well into the steady periodic state:

| Quantity | Case 1 (isothermal) | Case 2 (constant heat flux) | Report reference plot [1] |
|---|---|---|---|
| Strouhal number | 0.150 | 0.150 | not stated |
| C<sub>D</sub> mean (amplitude) | 1.516 (±0.008) | 1.516 (±0.008) | about 1.48 to 1.51 |
| C<sub>L</sub> amplitude (rms) | 0.269 (0.190) | 0.269 (0.190) | about 0.25 |
| Nu mean | 4.457 | 4.794 | not plotted |
| Run time | 3.3 h | 3.4 h | |

Shedding starts at about τ = 60 and reaches a constant amplitude by about τ = 130. Compared with the report's plot, the mean C<sub>D</sub> is about 1% higher and the C<sub>L</sub> amplitude about 8% higher. The thermal boundary condition does not affect the flow here, because θ is a passive scalar, so the two cases' C<sub>D</sub> and C<sub>L</sub> histories are identical; only Nu differs. The constant heat flux gives a mean Nu about 8% higher than the constant wall temperature. The run times are longer than a run alone would take, because the two cases ran at the same time on the same cores.

![Case 1: drag, lift and Nusselt number against τ](media/results/isothermal-history.png)

![Case 2: drag, lift and Nusselt number against τ](media/results/constant-heat-flux-history.png)

The full summaries are in [media/results/isothermal-summary.txt](media/results/isothermal-summary.txt) and [media/results/constant-heat-flux-summary.txt](media/results/constant-heat-flux-summary.txt).

## Acknowledgements

Prof. Atul Sharma (Department of Mechanical Engineering, IIT Bombay), for supervising the internship and allowing his thesis problem to be reproduced. The temperature-transport changes to `icoFoam` follow the OpenFOAM wiki guide by Mike Jaworski [3].

## Licence

[MIT](LICENSE), except `solver/my_icoFoam/`. That solver is a modified copy of OpenFOAM's `icoFoam`, so it is covered by OpenFOAM's licence, the [GNU GPL v3 or later](https://www.gnu.org/licenses/gpl-3.0.html), as its file headers state.

## References

1. N. Shah, *Computational Fluid Dynamics: Application and Analysis*, summer internship report, IIT Bombay and Nirma University, July 2022. [docs/internship-report.pdf](docs/internship-report.pdf)
2. A. Sharma and V. Eswaran, "Heat and fluid flow across a square cylinder in the two-dimensional laminar flow regime", *Numerical Heat Transfer, Part A: Applications*, 2004. [doi:10.1080/10407780490278562](https://doi.org/10.1080/10407780490278562)
3. M. Jaworski, "How to add temperature to icoFoam", OpenFOAM wiki, 2008. [openfoamwiki.net](https://openfoamwiki.net/index.php/How_to_add_temperature_to_icoFoam)
4. OpenCFD Ltd, *OpenFOAM v2112*, December 2021. [openfoam.com](https://www.openfoam.com)
