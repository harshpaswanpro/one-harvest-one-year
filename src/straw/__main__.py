"""Compare the four plans and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .model import PLANS, compare

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def main():
    base = compare(C)
    trucks = {n: compare({**C, "trucks": n}) for n in (18, 24, 30, 36, 42, 48, 54, 60)}
    depots = {n: compare({**C, "depots": n}) for n in (2, 4, 6, 8, 10)}
    (ROOT / "reports/results.json").write_text(json.dumps({"base": base, "by_trucks": trucks, "by_depots": depots}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps(C))
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    for p, col, name in zip(PLANS, ("#8a8f98", "#c98a1b", "#2f6d8c", "#7a3b1d"), ("Straight to the plant", "Depots, open stacks", "Depots, covered", "Covered depots and mill waste")):
        ax.plot(list(trucks), [trucks[n][p]["days"] for n in trucks], color=col, lw=2.4, marker="o", ms=4, label=name)
    ax.set(ylim=(0, 380), xticks=list(trucks), xlabel="Trucks", ylabel="Days a year the plant can run")
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/trucks.png")
    for t, x in (("base", base), *(("trucks %d" % n, v) for n, v in trucks.items()), *(("depots %d" % n, v) for n, v in depots.items())):
        print(t, {k: {a: round(b) for a, b in v.items()} for k, v in x.items()})


if __name__ == "__main__":
    main()
