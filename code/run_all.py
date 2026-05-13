import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent

SCRIPTS = [
    "data_preprocessing.py",
    "raw_01_missing_values.py",
    "raw_02_phan_phoi.py",
    "raw_03_time_coverage.py",
    "raw_04_tuong_quan_raw.py",
    "raw_05_truoc_sau_xu_ly.py",
    "eda_2_3_1_mua_vu.py",
    "eda_2_3_2_mo_hinh_gio_ngay.py",
    "eda_2_3_3_tuong_quan_vung.py",
    "eda_2_3_4_bat_thuong.py",
    "prediction_energy.py",
    "anomaly_detection.py",
    "eda_2_3_5_phat_hien_chinh.py",
]


def main() -> None:
    for script in SCRIPTS:
        path = SCRIPT_DIR / script
        if not path.exists():
            print(f"Bo qua vi khong ton tai: {script}")
            continue
        print("=" * 80)
        print(f"Chay {script}")
        subprocess.run([sys.executable, str(path)], check=True)
    print("=" * 80)
    print("Hoan thanh toan bo pipeline.")


if __name__ == "__main__":
    main()
