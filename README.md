# 📊 Streamlit File Analyzer Application

A modular, production-ready **Streamlit application** designed for interactive CSV data processing, validation, statistical analysis, data cleaning, dynamic visualization, and real-time host system diagnostics.

---

## 🌟 Overview

The **File Analyzer** application solves the common challenge of quickly inspecting and cleaning raw CSV data without writing repetitive code or using heavy software. It combines an intuitive, responsive Streamlit frontend with a modular Python backend powered by **Pandas**, **NumPy**, **Matplotlib**, and **psutil**.

---

## ✨ Features

### 📁 1. File Upload & Validation
- Robust CSV parsing with automatic fallback across multiple encodings (`UTF-8`, `UTF-8-SIG`, `Latin-1`, `CP1252`).
- Instant file metadata extraction: file name, row count, column count, formatted file size, and in-memory footprint.
- Real-time schema validation with user-friendly error and warning notifications.
- Option to load a built-in sample dataset for instant demonstration.

### 🔍 2. Comprehensive Data Quality Analysis
- **Missing Values Analysis**: Total missing cells count, affected row counts, and detailed column-wise percentage breakdowns.
- **Duplicate Records Detection**: Exact duplicate count, percentage calculation, and an interactive inspector to review duplicate rows.
- **Dataset Schema**: Data types per column, non-null counts, and unique value tallies.
- **Descriptive Statistics**: Five-number summaries, mean, standard deviation, and categorical distribution metrics.

### 🧹 3. Interactive Data Cleaning & Export
- **Duplicate Removal**: Strip identical duplicate records with a single toggle.
- **Incomplete Rows Removal**: Drop rows containing missing (`NaN`) values.
- **Numeric Missing Imputation**: Impute missing numeric values using Mean, Median, or Zero.
- **Live Cleaning Metrics**: Before-and-after row metrics with visual delta reduction indicators.
- **CSV Download**: One-click export of the cleaned dataset via `st.download_button()`.

### 📈 4. Dynamic Visualizations
- **Histogram / Distribution**: Customizable bin counts for analyzing continuous numeric distributions.
- **Bar Charts**: Categorical vs. numeric aggregations (Mean, Sum, Count, Max, Min).
- **Line Charts**: Trend and sequence analysis across rows or custom index columns.
- **Scatter Plots**: Bivariate correlation and dispersion between numeric variables.
- **Correlation Heatmap**: Matrix showing Pearson correlation coefficients between all numeric attributes.
- Graceful handling when no numeric columns are present in the uploaded dataset.

### 🖥️ 5. Real-Time Host System Diagnostics
- **Operating System Telemetry**: OS Name, Release version, Kernel build, Machine architecture, and Hostname.
- **CPU Specifications & Load**: Physical core counts, Logical thread counts, Frequency, and live CPU load percentage.
- **RAM / Memory Breakdown**: Total, Used, and Available RAM with visual progress indicators.
- **Disk Storage Health**: Windows drive detection, total disk space, used storage, and available storage capacity.
- **Python Runtime Environment**: Python version, implementation, compiler details, system boot time, and uptime duration.

---

## 🛠️ Technologies Used

| Technology | Purpose |
| :--- | :--- |
| **Python 3.10+** | Core programming language |
| **Streamlit** | Interactive web application framework & multi-page routing |
| **Pandas** | Tabular data manipulation, validation, and cleaning |
| **NumPy** | Numerical data types and statistical computations |
| **Matplotlib** | Data visualization generation |
| **psutil** | Cross-platform hardware and system telemetry extraction |

---

## 📁 Project Structure

```text
streamlit_file_analyzer/
│
├── app.py                      # Main landing page & navigation hub
├── requirements.txt            # Project dependencies
├── README.md                   # Complete documentation and setup guide
│
├── pages/
│   ├── file_analyzer.py        # File upload, analysis, cleaning & visualization
│   └── system_information.py   # Real host system metrics & hardware inspection
│
├── utils/
│   ├── __init__.py             # Utils package marker
│   ├── file_processing.py      # Data parsing, validation, cleaning & export logic
│   └── system_info.py          # Real-time hardware, OS, memory, CPU & disk logic
│
└── sample_data/
    └── sample.csv              # Test dataset with missing & duplicate records
```

---

## ⚙️ Installation

### 1. Prerequisites
Ensure Python 3.10 or higher is installed on your system.

### 2. Navigate to the Project Directory
```bash
cd streamlit_file_analyzer
```

### 3. Install Dependencies
Install all required packages using `pip`:

```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run the Application

Start the Streamlit development server:

```bash
streamlit run app.py
```

The application will automatically launch in your default web browser at:
`http://localhost:8501`

---

## 🧠 How the Backend Works

1. **File Ingestion (`utils/file_processing.py -> read_csv_file`)**:
   Reads the byte stream from `st.file_uploader()`, iterates through standard encodings to avoid encoding failures, and converts the content into a Pandas DataFrame.
2. **Metadata & Quality Analysis (`utils/file_processing.py -> get_file_metadata, analyze_dataframe`)**:
   Computes dimensions (`df.shape`), missing counts (`df.isnull().sum()`), duplicates (`df.duplicated().sum()`), schema (`df.dtypes`), and statistics (`df.describe()`).
3. **Data Transformation & Cleaning (`utils/file_processing.py -> clean_data`)**:
   Applies deterministic cleaning filters (`drop_duplicates()`, `dropna()`, or `fillna()`), tracks row count changes, and yields a new cleaned DataFrame along with transformation metrics.
4. **Export Serialization (`utils/file_processing.py -> convert_df_to_csv_bytes`)**:
   Encodes the cleaned DataFrame into a UTF-8 byte array ready for download.
5. **System Telemetry (`utils/system_info.py -> get_all_system_info`)**:
   Interfaces directly with the host operating system via Python's `platform`, `psutil`, `socket`, and `sys` modules to report actual hardware metrics.

---

## 📋 Example Workflow

```text
1. Launch App (`streamlit run app.py`)
       ↓
2. Navigate to "File Analyzer"
       ↓
3. Upload `sample_data/sample.csv` (or click "Load Built-in Sample Dataset")
       ↓
4. Review File Size (3.78 KB), 20 Rows, 6 Columns, 2 Duplicates, 5 Missing Values
       ↓
5. Enable "Remove Duplicate Rows" & "Remove Rows with Missing Values" in Sidebar
       ↓
6. View Cleaned DataFrame (13 Rows, 0 Missing Values, 0 Duplicates)
       ↓
7. Select "Bar Chart" → Category: `Department`, Metric: `Salary`, Aggregation: `Average`
       ↓
8. Click "Download Cleaned CSV"
       ↓
9. Navigate to "System Information" to inspect CPU & Memory telemetry
```

---

## 📄 License

This project is open-source and available under the MIT License.
