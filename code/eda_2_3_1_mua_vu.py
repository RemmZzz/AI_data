import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, choose_main_parameter, ensure_output_dirs, load_processed_data


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    df = load_processed_data()
    main_param = choose_main_parameter(df, ["electricity_kwh", "active_power_p"])

    panels = 3 if df.index.month.nunique() > 1 else 2
    fig, axes = plt.subplots(1, panels, figsize=(6 * panels, 5))
    if panels == 1:
        axes = [axes]
    fig.suptitle("Phan tich tinh mua vu / chu ky theo du lieu that", fontsize=15, fontweight="bold")

    hourly = df.groupby("hour")[main_param].mean()
    axes[0].plot(hourly.index, hourly.values, marker="o", color="steelblue")
    axes[0].set_title(f"Trung binh theo hour - {main_param}")
    axes[0].set_xlabel("Hour")

    dow = df.groupby("day_of_week")[main_param].mean()
    axes[1].plot(dow.index, dow.values, marker="s", color="seagreen")
    axes[1].set_title("Trung binh theo day_of_week")
    axes[1].set_xlabel("day_of_week")
    axes[1].set_xticks(range(7))

    if panels == 3:
        monthly = df.groupby("month")[main_param].mean()
        axes[2].bar(monthly.index, monthly.values, color="darkorange")
        axes[2].set_title("Trung binh theo month")
        axes[2].set_xlabel("Month")

    output = CHARTS_DIR / "2_3_1_mua_vu.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
