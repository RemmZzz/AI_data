import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import ANOMALY_FILE, CHARTS_DIR, choose_main_parameter, ensure_output_dirs, load_processed_data


def robust_z_score(series):
    median = series.median()
    mad = (series - median).abs().median()
    if mad == 0 or np.isnan(mad):
        std = series.std()
        return (series - series.mean()) / std if std else series * 0
    return 0.6745 * (series - median) / mad


def main() -> None:
    ensure_output_dirs()
    df = load_processed_data()
    target = choose_main_parameter(df, ["active_power_p", "electricity_kwh"])
    result = df[[target]].copy()
    result["rolling_mean_24h"] = result[target].rolling(24, min_periods=1).mean()
    result["residual"] = result[target] - result["rolling_mean_24h"]
    result["anomaly_score"] = robust_z_score(result["residual"]).abs()
    result["is_anomaly"] = result["anomaly_score"] > 3.5

    if "power_factor_pf" in df.columns:
        result["pf_low"] = df["power_factor_pf"] < 0.8
        result["is_anomaly"] = result["is_anomaly"] | result["pf_low"]
    if "current_imbalance" in df.columns:
        result["current_imbalance_high"] = df["current_imbalance"] > 10
        result["is_anomaly"] = result["is_anomaly"] | result["current_imbalance_high"]
    if "voltage_imbalance" in df.columns:
        result["voltage_imbalance_high"] = df["voltage_imbalance"] > 5
        result["is_anomaly"] = result["is_anomaly"] | result["voltage_imbalance_high"]

    result["target_parameter"] = target
    result = result.rename(columns={target: "value"})
    result.reset_index().to_csv(ANOMALY_FILE, index=False)

    sns.set_theme(style="whitegrid")
    anomalies = result[result["is_anomaly"]]
    fig, axes = plt.subplots(2, 1, figsize=(16, 10), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    fig.suptitle("Phat hien bat thuong trong he thong dien", fontsize=16, fontweight="bold")

    axes[0].plot(result.index, result["value"], color="steelblue", linewidth=1.6, label=target)
    axes[0].plot(result.index, result["rolling_mean_24h"], color="darkorange", linewidth=1.6, label="Rolling mean 24h")
    if not anomalies.empty:
        axes[0].scatter(anomalies.index, anomalies["value"], color="red", s=42, label="Bat thuong", zorder=5)
    axes[0].set_title(f"Gia tri do va diem bat thuong - {target}")
    axes[0].set_ylabel(target)
    axes[0].legend()

    axes[1].plot(result.index, result["anomaly_score"], color="purple", linewidth=1.4)
    axes[1].axhline(3.5, color="red", linestyle="--", linewidth=1.4, label="Nguong score 3.5")
    axes[1].set_title("Anomaly score theo thoi gian")
    axes[1].set_ylabel("Score")
    axes[1].set_xlabel("Thoi gian")
    axes[1].legend()

    chart_file = CHARTS_DIR / "anomaly_detection.png"
    plt.tight_layout()
    plt.savefig(chart_file, bbox_inches="tight")
    plt.close()

    print(f"Da luu ket qua phat hien bat thuong: {ANOMALY_FILE}")
    print(f"Da luu bieu do phat hien bat thuong: {chart_file}")
    print(f"Target: {target}")
    print(f"So diem bat thuong: {int(result['is_anomaly'].sum()):,}/{len(result):,}")


if __name__ == "__main__":
    main()
