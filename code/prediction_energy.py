import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import CHARTS_DIR, PREDICTION_FILE, choose_main_parameter, ensure_output_dirs, load_processed_data


def main() -> None:
    ensure_output_dirs()
    df = load_processed_data()
    target = choose_main_parameter(df, ["electricity_kwh", "active_power_p"])
    data = df[[target]].copy()
    data["actual"] = data[target]
    data["prediction"] = data[target].shift(1).rolling(24, min_periods=1).mean()
    data["prediction"] = data["prediction"].bfill().ffill()
    data["error"] = data["actual"] - data["prediction"]
    data["abs_error"] = data["error"].abs()
    data["target_parameter"] = target
    data.reset_index()[["timestamp", "target_parameter", "actual", "prediction", "error", "abs_error"]].to_csv(PREDICTION_FILE, index=False)

    mae = data["abs_error"].mean()
    rmse = np.sqrt((data["error"] ** 2).mean())

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 1, figsize=(16, 10), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    fig.suptitle("Bieu do du doan dien nang tieu thu", fontsize=16, fontweight="bold")

    axes[0].plot(data.index, data["actual"], color="steelblue", linewidth=1.8, label="Gia tri thuc te")
    axes[0].plot(data.index, data["prediction"], color="crimson", linewidth=1.8, linestyle="--", label="Gia tri du doan")
    axes[0].set_title(f"Thuc te vs du doan - {target}")
    axes[0].set_ylabel(target)
    axes[0].legend()

    axes[1].bar(data.index, data["error"], color=np.where(data["error"] >= 0, "seagreen", "darkorange"), width=0.03)
    axes[1].axhline(0, color="black", linewidth=1)
    axes[1].set_title(f"Sai so du doan | MAE={mae:.3f}, RMSE={rmse:.3f}")
    axes[1].set_ylabel("Actual - Prediction")
    axes[1].set_xlabel("Thoi gian")

    chart_file = CHARTS_DIR / "prediction_energy.png"
    plt.tight_layout()
    plt.savefig(chart_file, bbox_inches="tight")
    plt.close()

    print(f"Da luu du bao: {PREDICTION_FILE}")
    print(f"Da luu bieu do du bao: {chart_file}")
    print(f"Target: {target}")
    print(f"MAE: {mae:.3f}")
    print(f"RMSE: {rmse:.3f}")


if __name__ == "__main__":
    main()
