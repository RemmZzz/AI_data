# Phân tích, dự đoán và phát hiện bất thường dữ liệu điện

Dự án xử lý dữ liệu đo điện từ file:

```text
data/data_2026.csv
```

File đầu vào là dữ liệu dạng long format, gồm 3 cột:

```text
Time, Name, Original_value_float
```

Trong đó:

- `Time`: thời điểm ghi nhận dữ liệu.
- `Name`: tên tag/tín hiệu đo, được parse để lấy `meter_id`, `area_name`, `parameter`.
- `Original_value_float`: giá trị đo dạng số.

Toàn bộ project đã được chuẩn hóa theo database thật này. Các script không phụ thuộc vào dữ liệu mẫu cũ hay các cột vùng cố định.

## Mục tiêu

Project gồm các nhóm chức năng chính:

1. Tiền xử lý dữ liệu điện từ `data_2026.csv`.
2. Khai phá dữ liệu và trực quan hóa chất lượng dữ liệu.
3. Phân tích chu kỳ tiêu thụ theo giờ, ngày, tháng.
4. So sánh giữa khu vực và đồng hồ thật.
5. Dự đoán điện năng tiêu thụ.
6. Phát hiện bất thường trong hệ thống điện.

## Luồng xử lý

Tất cả script dùng chung module [common_energy.py](D:/Nhung/data_mining/code/common_energy.py):

```text
data/data_2026.csv
        ↓
load_raw_data()
        ↓
prepare_long_data()
        ↓
pivot_energy_data()
        ↓
add_time_features()
        ↓
EDA / Prediction / Anomaly
```

Các thông số điện được chuẩn hóa sau khi parse `Name`, ví dụ:

- `active_power_p`
- `reactive_power_q`
- `apparent_power_s`
- `power_factor_pf`
- `current_phase_a`
- `current_phase_b`
- `current_phase_c`
- `average_current`
- `average_voltage`
- `electricity_kwh`
- `current_imbalance`
- `voltage_imbalance`

## Cấu trúc thư mục

```text
data_mining/
├── code/
│   ├── common_energy.py
│   ├── data_preprocessing.py
│   ├── explore_processed_data.py
│   ├── raw_01_missing_values.py
│   ├── raw_02_phan_phoi.py
│   ├── raw_03_time_coverage.py
│   ├── raw_04_tuong_quan_raw.py
│   ├── raw_05_truoc_sau_xu_ly.py
│   ├── eda_2_3_1_mua_vu.py
│   ├── eda_2_3_2_mo_hinh_gio_ngay.py
│   ├── eda_2_3_3_tuong_quan_vung.py
│   ├── eda_2_3_4_bat_thuong.py
│   ├── eda_2_3_5_phat_hien_chinh.py
│   ├── prediction_energy.py
│   ├── anomaly_detection.py
│   └── run_all.py
├── data/
│   └── data_2026.csv
├── output/
│   ├── processed/
│   └── charts/
├── requirements.txt
└── README.md
```

## Cài đặt

Cài các thư viện cần thiết:

```bash
pip install -r requirements.txt
```

Các thư viện chính:

- `pandas`
- `numpy`
- `matplotlib`
- `seaborn`

## Chạy toàn bộ project

Chạy toàn bộ pipeline:

```bash
python code/run_all.py
```

Lệnh này chạy lần lượt:

1. Tiền xử lý dữ liệu.
2. Các biểu đồ raw/EDA.
3. Dự đoán điện năng.
4. Phát hiện bất thường.
5. Biểu đồ tổng hợp bất thường.

## Chạy từng bước

Tiền xử lý:

```bash
python code/data_preprocessing.py
```

Khám phá dữ liệu đã xử lý:

```bash
python code/explore_processed_data.py
```

Các biểu đồ raw:

```bash
python code/raw_01_missing_values.py
python code/raw_02_phan_phoi.py
python code/raw_03_time_coverage.py
python code/raw_04_tuong_quan_raw.py
python code/raw_05_truoc_sau_xu_ly.py
```

Các biểu đồ EDA:

```bash
python code/eda_2_3_1_mua_vu.py
python code/eda_2_3_2_mo_hinh_gio_ngay.py
python code/eda_2_3_3_tuong_quan_vung.py
python code/eda_2_3_4_bat_thuong.py
python code/eda_2_3_5_phat_hien_chinh.py
```

Dự đoán và phát hiện bất thường:

```bash
python code/prediction_energy.py
python code/anomaly_detection.py
```

## Output dữ liệu

Sau khi chạy preprocessing, dữ liệu được lưu tại:

```text
output/processed/energy_wide_data.csv
output/processed/hourly_energy_data.csv
output/processed/energy_long_data.csv
output/processed/meter_metadata.csv
```

Ý nghĩa:

- `energy_long_data.csv`: dữ liệu sau parse từ file gốc, vẫn ở dạng long.
- `hourly_energy_data.csv`: dữ liệu đã gom theo giờ, theo `area_name`, `meter_id`, `parameter`.
- `energy_wide_data.csv`: dữ liệu dạng rộng, mỗi thông số điện là một cột, có thêm feature thời gian.
- `meter_metadata.csv`: mapping giữa tag gốc và các trường parse được.

Kết quả chức năng chính:

```text
output/processed/prediction_result.csv
output/processed/anomaly_result.csv
```

## Output biểu đồ

Tất cả biểu đồ được lưu trong:

```text
output/charts/
```

Các file chính:

- `raw_01_missing_values.png`: tỷ lệ missing của dữ liệu gốc và thông số sau pivot.
- `raw_02_phan_phoi.png`: phân phối giá trị đo theo thông số điện.
- `raw_03_time_coverage.png`: độ phủ dữ liệu theo thời gian.
- `raw_04_tuong_quan_raw.png`: heatmap tương quan giữa các thông số điện.
- `raw_05_truoc_sau_xu_ly.png`: so sánh trước và sau xử lý.
- `2_3_1_mua_vu.png`: chu kỳ/mùa vụ theo giờ, ngày, tháng.
- `2_3_2_mo_hinh_gio_ngay.png`: mô hình theo giờ và ngày làm việc.
- `2_3_3_tuong_quan_vung.png`: so sánh khu vực và đồng hồ thật.
- `2_3_4_bat_thuong.png`: phân tích sơ bộ bất thường và chất lượng dữ liệu.
- `2_3_5_phat_hien_chinh.png`: phát hiện bất thường trong hệ thống điện.
- `prediction_energy.png`: biểu đồ giá trị thực tế, giá trị dự đoán và sai số.
- `anomaly_detection.png`: biểu đồ điểm bất thường và anomaly score.

## Ghi chú kỹ thuật

- `Name` được parse thành `area_name`, `meter_id`, `raw_parameter`, `parameter`.
- Dữ liệu được gom theo giờ bằng trung bình giá trị đo.
- Các script tự tạo dữ liệu processed nếu chưa tồn tại.
- Biểu đồ không dùng `plt.show()`, chỉ lưu ảnh vào `output/charts/`.
- `run_all.py` là lệnh chạy chuẩn để kiểm tra toàn bộ project.
