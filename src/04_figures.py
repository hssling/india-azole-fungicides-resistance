"""Fig. 1 national use of crop azoles; Fig. 2 registrations by crop. Run: PYTHONPATH=src python src/04_figures.py"""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "figures"
BLUE = "#2a78d6"
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796947200")
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "ps.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=600, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.tif", dpi=1200, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(OUT / f"{name}.eps", bbox_inches="tight")
    plt.close(fig)


def use_figure():
    every = pd.read_csv(ROOT / "outputs" / "t_use.csv")
    single = pd.read_csv(ROOT / "outputs" / "t_use_single.csv")
    years = sorted(every["year"].unique())
    main = every.groupby("azole")["product_t"].sum().sort_values(ascending=False).head(6).index
    fig, axes = plt.subplots(2, 3, figsize=(6.6, 4.0), sharex=True)
    series = ((single, BLUE, "Single-active-ingredient products", 2), (every, "#9a9890", "All products naming the azole", 1.2))
    x = list(range(len(years)))
    for panel, (ax, azole) in enumerate(zip(axes.flat, main)):
        top = 0
        for table, colour, label, width in series:
            y = table[table["azole"].eq(azole)].set_index("year").reindex(years)["product_t"]
            top = max(top, y.max())
            ax.plot(x[:-1], y.iloc[:-1], color=colour, lw=width, marker="o", ms=3.5, label=label)
            ax.plot(x[-2:], y.iloc[-2:], color=colour, lw=width * 0.6, ls=(0, (3, 2)))
            ax.plot(x[-1:], y.iloc[-1:], marker="o", ms=3.5, color=colour, mfc="white", ls="none")
        ax.set_title(f"({'abcdef'[panel]}) {azole.capitalize()}", fontsize=8, loc="left")
        ax.set_ylim(0, top * 1.12)
        ax.grid(axis="y", color="#e6e6e6", lw=0.6)
        ax.set_xticks(x, [y_[2:] for y_ in years], rotation=45)
    for ax in axes[:, 0]:
        ax.set_ylabel("Tonnes of product")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "Fig1_use")


def register_figure():
    claims = pd.read_csv(ROOT / "outputs" / "t_register_claims.csv", dtype=str).fillna("")
    claims = claims[claims["crop_key"].ne("")]
    counts = claims.groupby(["azole", "crop_key"])["product_key"].nunique().unstack(fill_value=0)
    counts = counts.loc[counts.sum(axis=1).sort_values(ascending=False).index,
                        counts.sum(axis=0).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    shown = counts.where(counts.gt(0))
    image = ax.imshow(shown.values, cmap="Blues", vmin=0, aspect="auto")
    ax.set_xticks(range(len(counts.columns)), [c.replace("group:", "") for c in counts.columns], rotation=90)
    ax.set_yticks(range(len(counts.index)), [a.capitalize() for a in counts.index])
    top = counts.values.max()
    for i in range(counts.shape[0]):
        for j in range(counts.shape[1]):
            value = counts.values[i, j]
            if value:
                ax.text(j, i, str(value), ha="center", va="center", fontsize=6,
                        color="white" if value > top / 2 else "#0b0b0b")
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.colorbar(image, ax=ax, shrink=0.6, label="Registered products")
    save(fig, "Fig2_register")


if __name__ == "__main__":
    use_figure()
    register_figure()
