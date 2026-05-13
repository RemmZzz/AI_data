from common_energy import (
    ENERGY_WIDE_FILE,
    available_parameters,
    load_hourly_long_data,
    load_processed_data,
    run_preprocessing_if_needed,
)


def main() -> None:
    run_preprocessing_if_needed()
    df = load_processed_data()
    hourly = load_hourly_long_data()

    print("=" * 80)
    print("THONG TIN DU LIEU DA XU LY TU data_2026.csv")
    print("=" * 80)
    print(f"File: {ENERGY_WIDE_FILE}")
    print(f"So dong: {df.shape[0]:,}")
    print(f"So cot: {df.shape[1]:,}")
    print(f"Thoi gian min: {df.index.min()}")
    print(f"Thoi gian max: {df.index.max()}")

    print("\nDANH SACH meter_id:")
    print(sorted(hourly["meter_id"].dropna().unique().tolist()))

    print("\nDANH SACH area_name:")
    print(sorted(hourly["area_name"].dropna().unique().tolist()))

    print("\nTHONG SO DIEN CO DU LIEU:")
    print(available_parameters(df))

    print("\nTY LE MISSING TUNG COT (%):")
    print((df.isna().mean() * 100).sort_values(ascending=False).round(2).to_string())

    print("\nDESCRIBE CAC COT SO:")
    print(df.describe().round(3).to_string())


if __name__ == "__main__":
    main()
