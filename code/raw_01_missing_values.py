import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import (
    CHARTS_DIR,
    PARAMETER_PRIORITY,
    ensure_output_dirs,
    load_raw_data,
    pivot_energy_data,
    prepare_long_data,
)


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    raw = load_raw_data()
    long_df = prepare_long_data(raw)
    wide, _ = pivot_energy_data(long_df)

    raw_missing = raw[["Time", "Name", "Original_value_float"]].isna().mean() * 100
    param_cols = [c for c in PARAMETER_PRIORITY if c in wide.columns]
    param_missing = wide[param_cols].isna().mean() * 100 if param_cols else None

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle("Missing Values Cua Database That", fontsize=15, fontweight="bold")

    axes[0].bar(raw_missing.index, raw_missing.values, color=["steelblue", "seagreen", "darkorange"])
    axes[0].set_title("Ty le missing cua 3 cot goc")
    axes[0].set_ylabel("% missing")
    axes[0].set_ylim(0, max(5, raw_missing.max() + 1))

    if param_missing is not None and len(param_missing):
        param_missing.sort_values().plot(kind="barh", ax=axes[1], color="tomato")
        axes[1].set_title("Ty le missing theo thong so dien sau pivot")
        axes[1].set_xlabel("% missing")
    else:
        axes[1].text(0.5, 0.5, "Khong co thong so dien de pivot", ha="center", va="center")
        axes[1].axis("off")

    plt.tight_layout()
    output = CHARTS_DIR / "raw_01_missing_values.png"
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
