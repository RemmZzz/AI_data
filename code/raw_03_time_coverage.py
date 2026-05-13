import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, ensure_output_dirs, load_raw_data, prepare_long_data


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    long_df = prepare_long_data(load_raw_data())

    hourly_counts = long_df.set_index("timestamp").resample("h").size()
    daily_counts = long_df.set_index("timestamp").resample("D").size()

    fig, axes = plt.subplots(2, 1, figsize=(16, 9), sharex=False)
    fig.suptitle("Do phu du lieu theo thoi gian", fontsize=15, fontweight="bold")

    axes[0].plot(hourly_counts.index, hourly_counts.values, color="steelblue", linewidth=1.8)
    axes[0].fill_between(hourly_counts.index, hourly_counts.values, alpha=0.2, color="steelblue")
    axes[0].set_title("So luong ban ghi theo gio")
    axes[0].set_ylabel("So ban ghi")

    axes[1].bar(daily_counts.index, daily_counts.values, color="seagreen", width=0.8)
    axes[1].set_title("So luong ban ghi theo ngay")
    axes[1].set_ylabel("So ban ghi")

    output = CHARTS_DIR / "raw_03_time_coverage.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
