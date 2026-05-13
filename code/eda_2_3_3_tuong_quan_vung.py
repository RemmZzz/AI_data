import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import (
    CHARTS_DIR,
    choose_main_parameter,
    ensure_output_dirs,
    load_hourly_long_data,
    load_processed_data,
)


CORR_PARAMS = [
    "active_power_p",
    "reactive_power_q",
    "apparent_power_s",
    "power_factor_pf",
    "average_current",
    "average_voltage",
    "electricity_kwh",
]


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    wide = load_processed_data()
    hourly = load_hourly_long_data()
    main_param = choose_main_parameter(wide, ["electricity_kwh", "active_power_p"])
    data = hourly[hourly["parameter"] == main_param].copy()

    top_areas = data["area_name"].value_counts().head(10).index
    data = data[data["area_name"].isin(top_areas)]

    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    fig.suptitle("So sanh giua cac khu vuc va dong ho that", fontsize=15, fontweight="bold")

    area_mean = data.groupby("area_name")["value"].mean().sort_values()
    axes[0, 0].barh(area_mean.index, area_mean.values, color="steelblue")
    axes[0, 0].set_title(f"Mean {main_param} theo area_name")

    sns.boxplot(data=data, y="area_name", x="value", ax=axes[0, 1], color="seagreen")
    axes[0, 1].set_title(f"Phan phoi {main_param} theo area_name")

    meter_mean = data.groupby("meter_id")["value"].mean().sort_values(ascending=False).head(10).sort_values()
    axes[1, 0].barh(meter_mean.index, meter_mean.values, color="darkorange")
    axes[1, 0].set_title(f"Top meter theo mean {main_param}")

    corr_params = [p for p in CORR_PARAMS if p in wide.columns and wide[p].notna().any()]
    if len(corr_params) >= 2:
        sns.heatmap(wide[corr_params].corr(), annot=True, fmt=".2f", cmap="RdYlGn", center=0, ax=axes[1, 1])
        axes[1, 1].set_title("Correlation giua thong so dien")
    else:
        axes[1, 1].text(0.5, 0.5, "Khong du thong so de tinh correlation", ha="center", va="center")
        axes[1, 1].axis("off")

    output = CHARTS_DIR / "2_3_3_tuong_quan_vung.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
