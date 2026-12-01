"""Create two presentation charts for single-dispense coverage at age 55+."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

from plot_sample_coverage_by_payer import AGE_PANELS, COVERED_COLOR, INK, UNCOVERED_COLOR
from sample_coverage_by_age_and_payer import SAMPLE_DIR, coverage_totals

COMPANIES = ("Aetna", "Anthem", "Cigna Health", "Humana", "UnitedHealthcare")
OTHER_BAR_COLOR = "#CCD4DB"
OUTPUT_DIR = Path(__file__).resolve().parents[1]


def plot_coverage(ranked, highlight_index, highlight_color, output):
    names, shares = zip(*ranked)
    positions = range(len(ranked))
    colors = [OTHER_BAR_COLOR] * len(ranked)
    colors[highlight_index] = highlight_color

    fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.25, h_pad=0.22)
    ax.barh(positions, shares, height=0.59, color=colors)
    ax.set_yticks(positions, names, fontsize=14, color=INK)
    ax.set_ylim(len(ranked) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.tick_params(axis="y", length=0, pad=10)
    ax.xaxis.set_visible(False)
    for spine in ax.spines.values():
        spine.set_visible(False)

    for index, share in enumerate(shares):
        ax.annotate(f"{share:.2%}", (share, index), xytext=(7, 0),
                    textcoords="offset points", va="center", color=INK,
                    fontsize=13, fontweight="bold" if index == highlight_index else "normal")
    ax.get_yticklabels()[highlight_index].set_fontweight("bold")
    fig.savefig(output, dpi=360, facecolor="white")
    plt.close(fig)


def main():
    groups, payer_names = coverage_totals(
        SAMPLE_DIR, AGE_PANELS, (18, 55), single_dispense_only=True,
    )
    older = AGE_PANELS[-1]
    shares = {
        payer_names[payer]: float(total.coverage / total.cost)
        for (age, payer), total in groups.items()
        if age == older and payer_names.get(payer) in COMPANIES
        and total.cost and total.coverage is not None
    }
    ranked = sorted(((name, shares[name]) for name in COMPANIES),
                    key=lambda item: item[1], reverse=True)
    font_manager.findfont("Arial", fallback_to_default=False)
    with plt.rc_context({"font.family": "Arial"}):
        plot_coverage(ranked, 0, COVERED_COLOR,
                      OUTPUT_DIR / "sample_coverage_55_highest.png")
        plot_coverage(ranked, len(ranked) - 1, UNCOVERED_COLOR,
                      OUTPUT_DIR / "sample_coverage_55_lowest.png")


if __name__ == "__main__":
    main()
