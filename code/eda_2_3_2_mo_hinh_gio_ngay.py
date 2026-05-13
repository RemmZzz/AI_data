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

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("Mo hinh tieu thu theo gio va ngay", fontsize=15, fontweight="bold")

    hourly = df.groupby("hour")[main_param].mean()
    axes[0].plot(hourly.index, hourly.values, marker="o", color="steelblue")
    axes[0].set_title("Gia tri trung binh theo hour")
    axes[0].set_xlabel("Hour")

    dow = df.groupby("day_of_week")[main_param].mean()
    axes[1].plot(dow.index, dow.values, marker="s", color="seagreen")
    axes[1].set_title("Gia tri trung binh theo day_of_week")
    axes[1].set_xlabel("day_of_week")
    axes[1].set_xticks(range(7))

    work = df.groupby("is_working_hour")[main_param].mean()
    axes[2].bar(["Ngoai gio", "Gio lam viec"], [work.get(0, 0), work.get(1, 0)], color=["darkorange", "steelblue"])
    axes[2].set_title("So sanh gio lam viec va ngoai gio")
    axes[2].set_ylabel(main_param)

    output = CHARTS_DIR / "2_3_2_mo_hinh_gio_ngay.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
