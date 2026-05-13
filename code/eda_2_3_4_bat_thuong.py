import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, PARAMETER_PRIORITY, choose_main_parameter, ensure_output_dirs, load_processed_data


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    df = load_processed_data()
    main_param = choose_main_parameter(df, ["active_power_p", "electricity_kwh"])
    params = [p for p in PARAMETER_PRIORITY if p in df.columns and df[p].notna().any()]

    fig, axes = plt.subplots(2, 2, figsize=(16, 11))
    fig.suptitle("Bat thuong so bo va chat luong du lieu", fontsize=15, fontweight="bold")

    missing = (df[params].isna().mean() * 100).sort_values()
    axes[0, 0].barh(missing.index, missing.values, color="tomato")
    axes[0, 0].set_title("Missing rate theo thong so dien")
    axes[0, 0].set_xlabel("% missing")

    sns.boxplot(x=df[main_param].dropna(), ax=axes[0, 1], color="steelblue")
    axes[0, 1].set_title(f"Boxplot outlier cua {main_param}")

    labels = []
    values = []
    if "power_factor_pf" in df.columns:
        labels.append("PF < 0.8")
        values.append((df["power_factor_pf"] < 0.8).sum())
    if "current_imbalance" in df.columns:
        labels.append("Current imbalance > 10")
        values.append((df["current_imbalance"] > 10).sum())
    if "voltage_imbalance" in df.columns:
        labels.append("Voltage imbalance > 5")
        values.append((df["voltage_imbalance"] > 5).sum())

    if labels:
        axes[1, 0].bar(labels, values, color=["darkorange", "crimson", "purple"][: len(labels)])
        axes[1, 0].tick_params(axis="x", rotation=20)
        axes[1, 0].set_title("So diem vuot nguong bat thuong")
        axes[1, 0].set_ylabel("So diem")
    else:
        axes[1, 0].text(0.5, 0.5, "Khong co PF/imbalance de dem nguong", ha="center", va="center")
        axes[1, 0].axis("off")

    rolling = df[main_param].rolling(24, min_periods=1).mean()
    axes[1, 1].plot(df.index, df[main_param], color="steelblue", alpha=0.45, label=main_param)
    axes[1, 1].plot(df.index, rolling, color="crimson", linewidth=2, label="rolling mean 24h")
    axes[1, 1].set_title("Chuoi thoi gian va rolling mean")
    axes[1, 1].legend()

    output = CHARTS_DIR / "2_3_4_bat_thuong.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
