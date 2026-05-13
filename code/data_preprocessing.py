import pandas as pd

from common_energy import (
    ENERGY_LONG_FILE,
    ENERGY_WIDE_FILE,
    HOURLY_ENERGY_FILE,
    METADATA_FILE,
    add_derived_features,
    add_time_features,
    ensure_output_dirs,
    load_raw_data,
    pivot_energy_data,
    prepare_long_data,
)


def main() -> None:
    ensure_output_dirs()
    print("Doc database that tu data/data_2026.csv...")
    raw_df = load_raw_data()

    print("Parse Time, Name, Original_value_float...")
    long_df = prepare_long_data(raw_df)

    print("Luu metadata meter/area/parameter...")
    metadata = (
        long_df[["name", "meter_id", "area_name", "raw_parameter", "parameter"]]
        .drop_duplicates()
        .sort_values(["area_name", "meter_id", "parameter", "raw_parameter"])
    )
    metadata.to_csv(METADATA_FILE, index=False)

    print("Pivot du lieu thanh dang rong theo thong so dien...")
    wide_df, hourly_long = pivot_energy_data(long_df)
    wide_df = add_derived_features(wide_df, hourly_long)
    wide_df = add_time_features(wide_df)

    print("Luu output/processed...")
    long_df.to_csv(ENERGY_LONG_FILE, index=False)
    hourly_long.to_csv(HOURLY_ENERGY_FILE, index=False)
    wide_df.reset_index().to_csv(ENERGY_WIDE_FILE, index=False)

    print(f"Raw rows hop le: {len(long_df):,}")
    print(f"Hourly long rows: {len(hourly_long):,}")
    print(f"Wide shape: {wide_df.shape[0]:,} dong x {wide_df.shape[1]:,} cot")
    print(f"Da luu: {ENERGY_WIDE_FILE}")
    print(f"Da luu: {HOURLY_ENERGY_FILE}")
    print(f"Da luu: {METADATA_FILE}")


if __name__ == "__main__":
    main()
