import subprocess
import sys

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from common_energy import ANOMALY_FILE, CHARTS_DIR, PROJECT_DIR, ensure_output_dirs


def ensure_anomaly_result() -> None:
    if not ANOMALY_FILE.exists():
        subprocess.run([sys.executable, str(PROJECT_DIR / "code" / "anomaly_detection.py")], check=True)


def main() -> None:
    ensure_output_dirs()
    sns.set_theme(style="whitegrid")
    ensure_anomaly_result()
    df = pd.read_csv(ANOMALY_FILE, parse_dates=["timestamp"])
    target = df["target_parameter"].iloc[0] if "target_parameter" in df.columns and len(df) else "active_power_p"
    anomalies = df[df["is_anomaly"].astype(bool)]

    fig, ax = plt.subplots(figsize=(16, 7))
    ax.plot(df["timestamp"], df["value"], color="steelblue", linewidth=1.6, label=target)
    if not anomalies.empty:
        ax.scatter(anomalies["timestamp"], anomalies["value"], color="red", s=45, label="Bat thuong", zorder=5)
    ax.set_title("Phat hien bat thuong trong he thong dien", fontsize=16, fontweight="bold")
    ax.set_xlabel("Thoi gian")
    ax.set_ylabel(target)
    ax.legend()

    output = CHARTS_DIR / "2_3_5_phat_hien_chinh.png"
    plt.tight_layout()
    plt.savefig(output, bbox_inches="tight")
    plt.close()
    print(f"Da luu: {output}")


if __name__ == "__main__":
    main()
