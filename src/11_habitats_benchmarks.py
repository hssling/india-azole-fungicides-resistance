"""Post hoc, exploratory (DEV-11): registrations on the crops where resistant A. fumigatus was isolated; benchmarked items."""
from pathlib import Path

import pandas as pd

from caz.posthoc import benchmarks, habitats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    def csv(p):
        return pd.read_csv(ROOT / p, dtype=str).fillna("")
    h = habitats(csv("data/habitat_isolations.csv"), csv("outputs/t_register_claims.csv"),
                 pd.read_csv(OUT / "t_change.csv"), csv("data/study24/census_pairs.csv"))
    b = benchmarks(csv("data/governance_matrix.csv"))
    h.to_csv(OUT / "t_posthoc_habitats.csv", index=False)
    b.to_csv(OUT / "t_posthoc_benchmarks.csv", index=False)
    print(h.to_string(index=False))
    print(b.to_string(index=False))


if __name__ == "__main__":
    main()
