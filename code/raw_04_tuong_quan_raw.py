import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, ensure_output_dirs, load_processed_data


TARGET_PARAMS = [
    "active_power_p",
    "reactive_power_q",
    "apparent_power_s",
    "power_factor_pf",
    "current_phase_a",
    "current_phase_b",
    "current_phase_c",
    "voltage_imbalance",
    "current_imbalance",
    "average_current",
    "average_voltage",
    "electricity_kwh",
]


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    df = load_processed_data()
    params = [p for p in TARGET_PARAMS if p in df.columns and df[p].notna().any()]

    fig, ax = plt.subplots(figsize=(12, 9))
    if len(params) >= 2:
        corr = df[params].corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdYlGn", center=0, ax=ax, cbar_kws={"label": "Pearson r"})
        ax.set_title("Tuong quan giua cac thong so dien")
        ax.tick_params(axis="x", rotation=35)
    else:
        ax.text(0.5, 0.5, "Khong du thong so de tinh correlation", ha="center", va="center")
        ax.axis("off")

    output = CHARTS_DIR / "raw_04_tuong_quan_raw.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
