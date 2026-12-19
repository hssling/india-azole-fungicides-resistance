"""Post hoc, exploratory checks (DEV-8): register-to-consumption coverage x explicit-MRL pairs; governance sensitivity."""
from pathlib import Path

import pandas as pd

from caz.posthoc import coverage, sensitivity

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    claims = pd.read_csv(OUT / "t_register_claims.csv", dtype=str).fillna("")
    cov = coverage(claims, pd.read_csv(OUT / "t_change.csv"), pd.read_csv(OUT / "t_change_single.csv"),
                   pd.read_csv(ROOT / "data/study24/census_pairs.csv", dtype=str).fillna(""))
    sen = sensitivity(pd.read_csv(ROOT / "data/governance_matrix.csv", dtype=str).fillna(""))
    cov.to_csv(OUT / "t_posthoc_coverage.csv", index=False)
    sen.to_csv(OUT / "t_posthoc_sensitivity.csv", index=False)
    print(cov.drop(columns="members").to_string(index=False))
    print(sen.to_string(index=False))


if __name__ == "__main__":
    main()
