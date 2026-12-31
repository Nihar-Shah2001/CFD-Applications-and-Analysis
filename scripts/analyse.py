#!/usr/bin/env python3
"""Summarise a finished run: Strouhal number, drag, lift and Nusselt number.

Reads the output written by the cases' function objects:

    <case>/postProcessing/forceCoeffs/0/coefficient.dat   Cd and Cl per step
    <case>/postProcessing/nusselt.dat                     average Nu per step

and reports statistics over a time window in the steady periodic state.

Usage:
    python3 scripts/analyse.py cases/isothermal
    python3 scripts/analyse.py cases/isothermal --start 150 --end 200
    python3 scripts/analyse.py cases/isothermal --plot history.png

Only the standard library is needed. --plot needs matplotlib.
"""

import argparse
import sys
from pathlib import Path


def read_coefficients(path):
    """Return (time, Cd, Cl) lists, using the column names in the header."""
    header = None
    t, cd, cl = [], [], []
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                names = line[1:].split()
                if names and names[0] == "Time":
                    header = names
                continue
            if header is None:
                sys.exit(f"{path}: no '# Time ...' header line found")
            values = line.split()
            if len(values) != len(header):
                continue  # a partly written last line
            row = dict(zip(header, values))
            t.append(float(row["Time"]))
            cd.append(float(row["Cd"]))
            cl.append(float(row["Cl"]))
    return t, cd, cl


def read_nusselt(path):
    """Return (time, Nu) lists from the two-column nusselt.dat."""
    t, nu = [], []
    with open(path) as f:
        for line in f:
            values = line.split()
            if len(values) == 2:
                t.append(float(values[0]))
                nu.append(float(values[1]))
    return t, nu


def window(t, y, start, end):
    pairs = [(ti, yi) for ti, yi in zip(t, y) if start <= ti <= end]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def upward_crossings(t, y):
    """Times at which y crosses zero going upwards, interpolated linearly."""
    return [
        t[i] - (t[i] - t[i - 1]) * y[i] / (y[i] - y[i - 1])
        for i in range(1, len(y))
        if y[i - 1] < 0 <= y[i]
    ]


def mean(y):
    return sum(y) / len(y)


def amplitude(y):
    return (max(y) - min(y)) / 2


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("case", type=Path, help="case directory, e.g. cases/isothermal")
    parser.add_argument("--start", type=float, default=150,
                        help="start of the averaging window (default 150)")
    parser.add_argument("--end", type=float, default=float("inf"),
                        help="end of the averaging window (default: end of run)")
    parser.add_argument("--plot", type=Path, metavar="FILE",
                        help="also save a plot of Cd, Cl and Nu over the whole run")
    args = parser.parse_args()

    coeff_file = args.case / "postProcessing/forceCoeffs/0/coefficient.dat"
    nu_file = args.case / "postProcessing/nusselt.dat"
    for f in (coeff_file, nu_file):
        if not f.is_file():
            sys.exit(f"{f} not found: has the case been run?")

    t, cd, cl = read_coefficients(coeff_file)
    t_nu, nu = read_nusselt(nu_file)

    tw, clw = window(t, cl, args.start, args.end)
    _, cdw = window(t, cd, args.start, args.end)
    _, nuw = window(t_nu, nu, args.start, args.end)
    if not clw:
        sys.exit(f"no data between t = {args.start} and {args.end}; "
                 f"the run ends at t = {t[-1]}")

    crossings = upward_crossings(tw, clw)
    if len(crossings) < 2:
        sys.exit("fewer than two lift cycles in the window: "
                 "is the flow shedding yet? Try a later or longer window.")
    cycles = len(crossings) - 1
    period = (crossings[-1] - crossings[0]) / cycles

    print(f"Case:             {args.case}")
    print(f"Window:           t = {tw[0]:g} to {tw[-1]:g} ({cycles} lift cycles)")
    print(f"Strouhal number:  {1 / period:.4f}  (period {period:.3f})")
    print(f"Cd mean:          {mean(cdw):.4f}  (amplitude {amplitude(cdw):.4f})")
    print(f"Cl amplitude:     {max(abs(c) for c in clw):.4f}  "
          f"(rms {mean([c * c for c in clw]) ** 0.5:.4f})")
    if nuw:
        print(f"Nu mean:          {mean(nuw):.4f}  (amplitude {amplitude(nuw):.4f})")

    if args.plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            sys.exit("--plot needs matplotlib: pip install matplotlib")

        fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 7))
        for ax, x, y, label in (
            (axes[0], t, cd, "$C_D$"),
            (axes[1], t, cl, "$C_L$"),
            (axes[2], t_nu, nu, "Nu"),
        ):
            ax.plot(x, y, linewidth=0.8)
            ax.set_ylabel(label)
            ax.axvspan(tw[0], tw[-1], alpha=0.1)
            ax.grid(alpha=0.3)
        axes[0].set_ylim(min(cdw) - 0.2, max(cdw) + 0.2)  # skip the start-up spike
        axes[2].set_ylim(min(nuw) - 1, max(nuw) + 1)
        axes[-1].set_xlabel(r"$\tau$")
        axes[0].set_title(f"{args.case.absolute().name}: St = {1 / period:.3f}, shaded = averaging window")
        fig.tight_layout()
        fig.savefig(args.plot, dpi=150)
        print(f"Plot saved to {args.plot}")


if __name__ == "__main__":
    main()
