from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "output"
CHARTS_DIR = OUTPUT_DIR / "charts"
PROCESSED_DIR = OUTPUT_DIR / "processed"

RAW_FILE = DATA_DIR / "data_2026.csv"
ENERGY_WIDE_FILE = PROCESSED_DIR / "energy_wide_data.csv"
HOURLY_ENERGY_FILE = PROCESSED_DIR / "hourly_energy_data.csv"
ENERGY_LONG_FILE = PROCESSED_DIR / "energy_long_data.csv"
METADATA_FILE = PROCESSED_DIR / "meter_metadata.csv"
ANOMALY_FILE = PROCESSED_DIR / "anomaly_result.csv"
PREDICTION_FILE = PROCESSED_DIR / "prediction_result.csv"

RAW_COLUMNS = {
    "time": "Time",
    "name": "Name",
    "original_value_float": "Original_value_float",
}

PARAMETER_PRIORITY = [
    "active_power_p",
    "reactive_power_q",
    "apparent_power_s",
    "power_factor_pf",
    "current_phase_a",
    "current_phase_b",
    "current_phase_c",
    "average_current",
    "average_voltage",
    "voltage_imbalance",
    "current_imbalance",
    "electricity_kwh",
]


def ensure_output_dirs() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def normalize_raw_columns(df: pd.DataFrame) -> pd.DataFrame:
    lower_map = {c.lower(): c for c in df.columns}
    required = ["time", "name", "original_value_float"]
    missing = [c for c in required if c not in lower_map]
    if missing:
        raise ValueError(f"Thieu cot bat buoc trong data_2026.csv: {missing}")
    return df.rename(columns={lower_map[k]: v for k, v in RAW_COLUMNS.items()})


def load_raw_data(**read_csv_kwargs) -> pd.DataFrame:
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Khong tim thay database that: {RAW_FILE}")
    df = pd.read_csv(RAW_FILE, **read_csv_kwargs)
    return normalize_raw_columns(df)


def parse_name_value(name: str) -> tuple[str, str, str, str]:
    text = str(name)
    core = text.split(":", 1)[-1]
    core = core.replace(".value.PVLAST", "").replace(".value", "")
    if core.startswith("PMS_"):
        core = core[4:]
    parts = core.split("_")
    if len(parts) >= 3:
        area_name = "_".join(parts[:-2])
        meter_suffix = parts[-2]
        raw_parameter = parts[-1]
    elif len(parts) == 2:
        area_name, raw_parameter = parts
        meter_suffix = "UNKNOWN"
    else:
        area_name, meter_suffix, raw_parameter = "UNKNOWN", "UNKNOWN", core
    meter_id = f"{area_name}_{meter_suffix}"
    parameter = normalize_parameter(raw_parameter)
    return meter_id, parameter, area_name, raw_parameter


def normalize_parameter(raw_parameter: str) -> str:
    token = str(raw_parameter).upper().strip()
    mapping = {
        "P": "active_power_p",
        "PA": "active_power_p",
        "PB": "active_power_p",
        "PC": "active_power_p",
        "Q": "reactive_power_q",
        "QA": "reactive_power_q",
        "QB": "reactive_power_q",
        "QC": "reactive_power_q",
        "S": "apparent_power_s",
        "SA": "apparent_power_s",
        "SB": "apparent_power_s",
        "SC": "apparent_power_s",
        "PF": "power_factor_pf",
        "IA": "current_phase_a",
        "IB": "current_phase_b",
        "IC": "current_phase_c",
        "IAVG": "average_current",
        "VAVG": "average_voltage",
        "VAB": "average_voltage",
        "VBC": "average_voltage",
        "VCA": "average_voltage",
        "%V": "average_voltage",
        "%A": "average_current",
        "KWH": "electricity_kwh",
    }
    if token in mapping:
        return mapping[token]
    if "KWH" in token:
        return "electricity_kwh"
    if "THD" in token:
        return "harmonic_distortion"
    safe = re.sub(r"[^0-9A-Za-z]+", "_", token.lower()).strip("_")
    return safe or "unknown_parameter"


def prepare_long_data(df: pd.DataFrame | None = None) -> pd.DataFrame:
    if df is None:
        df = load_raw_data()
    df = normalize_raw_columns(df)
    result = pd.DataFrame()
    result["timestamp"] = pd.to_datetime(df["Time"], errors="coerce", utc=True)
    result["name"] = df["Name"].astype(str)
    result["value"] = pd.to_numeric(df["Original_value_float"], errors="coerce")
    parsed = result["name"].map(parse_name_value)
    parsed_df = pd.DataFrame(parsed.tolist(), columns=["meter_id", "parameter", "area_name", "raw_parameter"])
    result = pd.concat([result, parsed_df], axis=1)
    result = result.dropna(subset=["timestamp", "value"])
    result["timestamp"] = result["timestamp"].dt.tz_convert(None)
    return result


def pivot_energy_data(long_df: pd.DataFrame, freq: str = "h") -> tuple[pd.DataFrame, pd.DataFrame]:
    data = long_df.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"]).dt.floor(freq)
    group_cols = ["timestamp", "area_name", "meter_id", "parameter", "raw_parameter"]
    hourly_long = data.groupby(group_cols, observed=True)["value"].mean().reset_index()
    wide = hourly_long.pivot_table(
        index="timestamp",
        columns="parameter",
        values="value",
        aggfunc="mean",
    ).sort_index()
    wide.index.name = "timestamp"
    return wide, hourly_long


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    if not isinstance(result.index, pd.DatetimeIndex):
        if "timestamp" not in result.columns:
            raise ValueError("Can co DatetimeIndex hoac cot timestamp de tao time features.")
        result["timestamp"] = pd.to_datetime(result["timestamp"])
        result = result.set_index("timestamp")
    result["hour"] = result.index.hour
    result["day_of_week"] = result.index.dayofweek
    result["day_name"] = result.index.day_name()
    result["day"] = result.index.day
    result["month"] = result.index.month
    result["year"] = result.index.year
    result["is_weekend"] = (result.index.dayofweek >= 5).astype(int)
    result["is_working_hour"] = ((result.index.hour >= 8) & (result.index.hour < 18) & (result["is_weekend"] == 0)).astype(int)
    return result


def add_derived_features(wide: pd.DataFrame, hourly_long: pd.DataFrame | None = None) -> pd.DataFrame:
    result = wide.copy()
    if {"current_phase_a", "current_phase_b", "current_phase_c"}.issubset(result.columns):
        phases = result[["current_phase_a", "current_phase_b", "current_phase_c"]]
        avg = phases.mean(axis=1).replace(0, np.nan)
        result["current_imbalance"] = (phases.max(axis=1) - phases.min(axis=1)) / avg * 100
    if hourly_long is not None:
        raw = hourly_long[hourly_long["raw_parameter"].str.upper().isin(["VAB", "VBC", "VCA"])] if "raw_parameter" in hourly_long.columns else pd.DataFrame()
        if not raw.empty:
            voltage = raw.pivot_table(index="timestamp", columns="raw_parameter", values="value", aggfunc="mean")
            if {"VAB", "VBC", "VCA"}.issubset(voltage.columns):
                avg = voltage[["VAB", "VBC", "VCA"]].mean(axis=1).replace(0, np.nan)
                result["voltage_imbalance"] = (voltage[["VAB", "VBC", "VCA"]].max(axis=1) - voltage[["VAB", "VBC", "VCA"]].min(axis=1)) / avg * 100
    if "average_voltage" not in result.columns and "voltage_imbalance" in result.columns:
        result["average_voltage"] = np.nan
    return result


def run_preprocessing_if_needed(force: bool = False) -> None:
    if force or not ENERGY_WIDE_FILE.exists() or not HOURLY_ENERGY_FILE.exists():
        subprocess.run([sys.executable, str(PROJECT_DIR / "code" / "data_preprocessing.py")], check=True)


def load_processed_data() -> pd.DataFrame:
    run_preprocessing_if_needed()
    return pd.read_csv(ENERGY_WIDE_FILE, parse_dates=["timestamp"]).set_index("timestamp")


def load_hourly_long_data() -> pd.DataFrame:
    run_preprocessing_if_needed()
    return pd.read_csv(HOURLY_ENERGY_FILE, parse_dates=["timestamp"])


def available_parameters(df: pd.DataFrame) -> list[str]:
    return [p for p in PARAMETER_PRIORITY if p in df.columns and df[p].notna().any()]


def choose_main_parameter(df: pd.DataFrame, preferred: list[str] | None = None) -> str:
    preferred = preferred or ["active_power_p", "electricity_kwh"]
    for col in preferred:
        if col in df.columns and df[col].notna().any():
            return col
    numeric_cols = df.select_dtypes(include="number").columns
    excluded = {"hour", "day_of_week", "day", "month", "year", "is_weekend", "is_working_hour"}
    candidates = [c for c in numeric_cols if c not in excluded and df[c].notna().any()]
    if not candidates:
        raise ValueError("Khong tim thay cot so de phan tich.")
    return sorted(candidates, key=lambda c: df[c].notna().sum(), reverse=True)[0]


def short_label(value: str, max_len: int = 28) -> str:
    text = str(value)
    return text if len(text) <= max_len else text[: max_len - 1] + "."
