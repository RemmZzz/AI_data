import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import (
    CHARTS_DIR,
    choose_main_parameter,
    ensure_output_dirs,
    load_processed_data,
    load_raw_data,
)


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    raw = load_raw_data()
    processed = load_processed_data()
    main_param = choose_main_parameter(processed, ["active_power_p", "electricity_kwh"])

    raw_missing = raw[["Time", "Name", "Original_value_float"]].isna().mean().mean() * 100
    processed_missing = processed[[main_param]].isna().mean().iloc[0] * 100

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("So sanh du lieu truoc va sau xu ly", fontsize=15, fontweight="bold")

    axes[0].bar(["Raw data", "Processed data"], [len(raw), len(processed)], color=["tomato", "seagreen"])
    axes[0].set_title("So dong raw vs processed")
    axes[0].set_ylabel("So dong")

    axes[1].bar(["Raw avg missing", f"{main_param} missing"], [raw_missing, processed_missing], color=["tomato", "seagreen"])
    axes[1].set_title("Ty le missing truoc/sau")
    axes[1].set_ylabel("% missing")

    sns.histplot(processed[main_param].dropna(), bins=60, kde=True, ax=axes[2], color="steelblue")
    axes[2].set_title(f"Phan phoi thong so chinh: {main_param}")

    output = CHARTS_DIR / "raw_05_truoc_sau_xu_ly.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
