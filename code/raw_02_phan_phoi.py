import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, PARAMETER_PRIORITY, ensure_output_dirs, load_processed_data


TARGET_PARAMS = [
    "active_power_p",
    "reactive_power_q",
    "apparent_power_s",
    "power_factor_pf",
    "current_phase_a",
    "current_phase_b",
    "current_phase_c",
    "average_current",
    "average_voltage",
    "electricity_kwh",
]


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    df = load_processed_data()
    params = [p for p in TARGET_PARAMS if p in df.columns and df[p].notna().any()]
    params = sorted(params, key=lambda c: df[c].notna().sum(), reverse=True)[:8]
    if not params:
        params = [p for p in PARAMETER_PRIORITY if p in df.columns][:8]

    ncols = 2
    nrows = max(1, math.ceil(len(params) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(15, 4.5 * nrows))
    axes = axes.flatten() if hasattr(axes, "flatten") else [axes]
    fig.suptitle("Phan Phoi Gia Tri Do Theo Thong So Dien", fontsize=15, fontweight="bold")

    for ax, param in zip(axes, params):
        sns.histplot(df[param].dropna(), bins=50, kde=True, ax=ax, color="steelblue")
        ax.set_title(param)
        ax.set_xlabel("Gia tri do")
    for ax in axes[len(params):]:
        ax.axis("off")

    output = CHARTS_DIR / "raw_02_phan_phoi.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
