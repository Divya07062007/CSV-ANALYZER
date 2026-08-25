"""
file_analyzer.py - Comprehensive CSV data processing, analysis, cleaning,
and dynamic visualization page for Streamlit File Analyzer.
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Ensure utils directory is accessible
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from utils.file_processing import (
    read_csv_file,
    get_file_metadata,
    analyze_dataframe,
    clean_dataframe,
    convert_df_to_csv_bytes,
)

# Page configuration
st.set_page_config(
    page_title="File Analyzer | Data Inspector",
    page_icon="📁",
    layout="wide"
)

# Custom styling
st.markdown("""
    <style>
    .page-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.3rem;
    }
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1F2937;
        margin-top: 1.2rem;
        margin-bottom: 0.8rem;
    }
    .stMetric {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 10px;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    st.markdown('<div class="page-title">📁 CSV File Analyzer</div>', unsafe_allow_html=True)
    st.write("Upload a CSV file to inspect schema, analyze data quality, clean records, and visualize distributions.")
    st.divider()

    # Sidebar Controls: File Upload and Options
    with st.sidebar:
        st.header("⚙️ Data Controls")
        
        uploaded_file = st.file_uploader(
            "Upload CSV File",
            type=["csv"],
            help="Select a standard CSV file (UTF-8, Latin-1, or CP1252 supported)."
        )

        sample_csv_path = os.path.join(parent_dir, "sample_data", "sample.csv")
        load_sample = False
        if os.path.exists(sample_csv_path):
            if st.button("🧪 Load Built-in Sample Dataset", use_container_width=True):
                load_sample = True
                st.session_state["use_sample"] = True

        if uploaded_file is not None:
            st.session_state["use_sample"] = False
            active_file = uploaded_file
        elif st.session_state.get("use_sample", False) and os.path.exists(sample_csv_path):
            active_file = open(sample_csv_path, "rb")
            st.info("Loaded built-in test dataset (`sample.csv`).")
        else:
            active_file = None

        st.divider()
        st.subheader("🧹 Cleaning Options")
        remove_duplicates = st.checkbox("Remove Duplicate Rows", value=False, help="Eliminate duplicate records.")
        remove_missing = st.checkbox("Remove Rows with Missing Values", value=False, help="Drop all rows containing any NaN/None values.")
        
        fill_numeric_opt = st.selectbox(
            "Fill Numeric Missing Values",
            options=["None (Keep As Is)", "Mean", "Median", "Zero (0)"],
            index=0,
            help="Impute numeric missing cells instead of dropping rows."
        )
        fill_method = {
            "None (Keep As Is)": None,
            "Mean": "mean",
            "Median": "median",
            "Zero (0)": "zero"
        }[fill_numeric_opt]

    # Handle No File State
    if active_file is None:
        st.info("👋 Welcome! Please upload a CSV file using the sidebar or click **Load Built-in Sample Dataset** to get started.")
        
        # Display sample workflow preview
        with st.expander("ℹ️ How the File Analyzer Works", expanded=True):
            st.markdown("""
            1. **Upload**: Select any `.csv` dataset from your computer.
            2. **File Info**: View file size, row count, column count, and in-memory footprint.
            3. **Data Preview**: Inspect the raw tabular records with interactive scrolling and sorting.
            4. **Data Quality Analysis**: Detect missing fields, duplicate entries, column data types, and statistics.
            5. **Interactive Cleaning**: Remove duplicates or drop incomplete rows with live before/after metrics.
            6. **Visual Exploration**: Generate dynamic charts for any numeric variables.
            7. **Download Cleaned Data**: Export the modified dataset directly as a new CSV.
            """)
        return

    # Backend Execution: Read and Validate CSV
    with st.spinner("Processing dataset..."):
        df, error_msg = read_csv_file(active_file)

    if error_msg:
        st.error(f"❌ Error loading file: {error_msg}")
        return

    if df is None or df.empty:
        st.warning("⚠️ The uploaded CSV contains no data rows.")
        return

    # Extract File Metadata
    metadata = get_file_metadata(active_file, df)
    
    # ----------------------------------------------------
    # SECTION 1: FILE INFORMATION
    # ----------------------------------------------------
    st.markdown('<div class="section-header">1. 📊 File Information</div>', unsafe_allow_html=True)
    
    info_col1, info_col2, info_col3, info_col4 = st.columns(4)
    with info_col1:
        st.metric(label="File Name", value=metadata["file_name"].split(os.sep)[-1])
    with info_col2:
        st.metric(label="Total Rows", value=f"{metadata['row_count']:,}")
    with info_col3:
        st.metric(label="Total Columns", value=f"{metadata['col_count']:,}")
    with info_col4:
        st.metric(label="File Size", value=metadata["file_size_formatted"])

    st.write("")

    # ----------------------------------------------------
    # SECTION 2: DATA PREVIEW
    # ----------------------------------------------------
    st.markdown('<div class="section-header">2. 👁️ Data Preview</div>', unsafe_allow_html=True)
    
    preview_col1, preview_col2 = st.columns([2, 1])
    with preview_col1:
        preview_mode = st.radio(
            "Display Rows:",
            options=["First 10 Rows (Head)", "Last 10 Rows (Tail)", "Full Dataset"],
            horizontal=True
        )
    with preview_col2:
        st.caption(f"Showing dataset with {df.shape[0]} rows and {df.shape[1]} columns.")

    if preview_mode == "First 10 Rows (Head)":
        st.dataframe(df.head(10), use_container_width=True)
    elif preview_mode == "Last 10 Rows (Tail)":
        st.dataframe(df.tail(10), use_container_width=True)
    else:
        st.dataframe(df, use_container_width=True)

    # ----------------------------------------------------
    # SECTION 3: DATA ANALYSIS
    # ----------------------------------------------------
    st.markdown('<div class="section-header">3. 🔍 Data Analysis & Quality Inspection</div>', unsafe_allow_html=True)
    
    analysis = analyze_dataframe(df)

    tab_missing, tab_duplicates, tab_schema, tab_stats = st.tabs([
        "⚠️ Missing Values",
        "👥 Duplicate Rows",
        "📋 Column Types & Schema",
        "📈 Summary Statistics"
    ])

    with tab_missing:
        m_col1, m_col2 = st.columns(2)
        with m_col1:
            st.metric(
                label="Total Missing Cells",
                value=f"{analysis['total_missing_cells']:,}",
                delta=f"{analysis['rows_with_missing']} affected rows",
                delta_color="inverse"
            )
        with m_col2:
            if analysis['total_missing_cells'] == 0:
                st.success("🎉 No missing values detected! Your dataset is complete.")
            else:
                st.warning(f"Found {analysis['total_missing_cells']} missing values across {analysis['rows_with_missing']} rows.")

        st.subheader("Missing Values per Column")
        st.dataframe(analysis["missing_summary"], use_container_width=True)

    with tab_duplicates:
        d_col1, d_col2 = st.columns(2)
        with d_col1:
            st.metric(
                label="Duplicate Rows",
                value=f"{analysis['duplicate_count']:,}",
                delta=f"{analysis['duplicate_percentage']}% of total rows",
                delta_color="inverse"
            )
        with d_col2:
            if analysis['duplicate_count'] == 0:
                st.success("🎉 No duplicate rows found in this dataset.")
            else:
                st.warning(f"Detected {analysis['duplicate_count']} duplicate records.")

        if analysis["duplicate_count"] > 0:
            with st.expander("🔎 View Duplicate Rows", expanded=False):
                st.dataframe(analysis["duplicate_rows"], use_container_width=True)

    with tab_schema:
        st.subheader("Dataset Schema & Data Types")
        st.dataframe(analysis["column_types"], use_container_width=True)

    with tab_stats:
        if len(analysis["numeric_columns"]) > 0:
            st.subheader("Numeric Columns Descriptive Statistics")
            st.dataframe(analysis["numeric_stats"], use_container_width=True)
        else:
            st.info("No numeric columns present in this dataset for numerical statistics.")

        if len(analysis["categorical_columns"]) > 0:
            st.subheader("Categorical Columns Summary")
            st.dataframe(analysis["categorical_stats"], use_container_width=True)

    # ----------------------------------------------------
    # SECTION 4: DATA CLEANING
    # ----------------------------------------------------
    st.markdown('<div class="section-header">4. 🧹 Data Cleaning & Export</div>', unsafe_allow_html=True)
    
    # Perform cleaning based on selected sidebar actions
    cleaned_df, clean_report = clean_dataframe(
        df=df,
        remove_duplicates=remove_duplicates,
        remove_missing=remove_missing,
        fill_missing_numeric=fill_method
    )

    clean_col1, clean_col2, clean_col3, clean_col4 = st.columns(4)
    with clean_col1:
        st.metric(label="Original Rows", value=f"{clean_report['original_rows']:,}")
    with clean_col2:
        st.metric(
            label="Rows After Cleaning",
            value=f"{clean_report['final_rows']:,}",
            delta=f"-{clean_report['removed_rows']} rows" if clean_report['removed_rows'] > 0 else "0 removed",
            delta_color="off"
        )
    with clean_col3:
        st.metric(label="Duplicates Removed", value=f"{clean_report['duplicates_removed']:,}")
    with clean_col4:
        st.metric(label="Incomplete Rows Dropped", value=f"{clean_report['missing_rows_removed']:,}")

    if remove_duplicates or remove_missing or fill_method is not None:
        st.success(f"✅ Data cleaning applied! Reduced dataset by {clean_report['reduction_percentage']}% ({clean_report['removed_rows']} rows).")
        with st.expander("👀 Preview Cleaned Dataset", expanded=True):
            st.dataframe(cleaned_df, use_container_width=True)
    else:
        st.info("💡 Select cleaning options from the sidebar (e.g., 'Remove Duplicate Rows' or 'Remove Rows with Missing Values') to clean the data.")

    # Export / Download Button
    csv_bytes = convert_df_to_csv_bytes(cleaned_df)
    original_base_name = metadata["file_name"].split(os.sep)[-1].replace(".csv", "")
    download_filename = f"cleaned_{original_base_name}.csv"
    
    st.download_button(
        label=f"📥 Download Cleaned CSV ({download_filename})",
        data=csv_bytes,
        file_name=download_filename,
        mime="text/csv",
        type="primary",
        help="Download the processed dataset as a UTF-8 encoded CSV file."
    )

    # ----------------------------------------------------
    # SECTION 5: DATA VISUALIZATION
    # ----------------------------------------------------
    st.markdown('<div class="section-header">5. 📈 Data Visualization</div>', unsafe_allow_html=True)
    
    working_df = cleaned_df
    numeric_cols = list(working_df.select_dtypes(include=[np.number]).columns)
    categorical_cols = list(working_df.select_dtypes(include=["object", "string", "category", "bool"]).columns)

    if len(numeric_cols) == 0:
        st.info("ℹ️ No numeric columns found in the dataset. Visualizations such as histograms, bar charts, and scatter plots require at least one numeric column.")
    else:
        chart_type = st.selectbox(
            "Select Chart Type:",
            options=["Histogram / Distribution", "Bar Chart", "Line Chart", "Scatter Plot", "Correlation Heatmap"]
        )

        plot_container = st.container()

        with plot_container:
            if chart_type == "Histogram / Distribution":
                h_col1, h_col2 = st.columns([2, 1])
                with h_col1:
                    selected_num_col = st.selectbox("Select Numeric Column:", options=numeric_cols, key="hist_col")
                with h_col2:
                    num_bins = st.slider("Number of Bins:", min_value=5, max_value=50, value=15, step=1)

                valid_data = working_df[selected_num_col].dropna()
                if len(valid_data) > 0:
                    fig, ax = plt.subplots(figsize=(8, 4.5))
                    ax.hist(valid_data, bins=num_bins, color="#3B82F6", edgecolor="white", alpha=0.85)
                    ax.set_title(f"Distribution of {selected_num_col}", fontsize=13, fontweight="bold", pad=12)
                    ax.set_xlabel(selected_num_col, fontsize=11)
                    ax.set_ylabel("Frequency", fontsize=11)
                    ax.grid(True, linestyle="--", alpha=0.5)
                    st.pyplot(fig)
                    plt.close(fig)
                else:
                    st.warning("Selected column has no non-null values to plot.")

            elif chart_type == "Bar Chart":
                b_col1, b_col2, b_col3 = st.columns(3)
                with b_col1:
                    if len(categorical_cols) > 0:
                        cat_x = st.selectbox("Category (X-axis):", options=categorical_cols, key="bar_x")
                    else:
                        cat_x = st.selectbox("X-axis (Column):", options=list(working_df.columns), key="bar_x")
                with b_col2:
                    num_y = st.selectbox("Metric (Y-axis):", options=numeric_cols, key="bar_y")
                with b_col3:
                    agg_func = st.selectbox("Aggregation:", options=["Average (Mean)", "Sum", "Count", "Max", "Min"], key="bar_agg")

                func_map = {
                    "Average (Mean)": "mean",
                    "Sum": "sum",
                    "Count": "count",
                    "Max": "max",
                    "Min": "min"
                }

                agg_df = working_df.groupby(cat_x)[num_y].agg(func_map[agg_func]).reset_index()
                
                fig, ax = plt.subplots(figsize=(9, 4.5))
                bars = ax.bar(agg_df[cat_x].astype(str), agg_df[num_y], color="#10B981", edgecolor="white", alpha=0.85)
                ax.set_title(f"{agg_func} of {num_y} by {cat_x}", fontsize=13, fontweight="bold", pad=12)
                ax.set_xlabel(cat_x, fontsize=11)
                ax.set_ylabel(f"{agg_func} of {num_y}", fontsize=11)
                plt.xticks(rotation=45, ha="right")
                ax.grid(axis="y", linestyle="--", alpha=0.5)
                st.pyplot(fig)
                plt.close(fig)

            elif chart_type == "Line Chart":
                l_col1, l_col2 = st.columns(2)
                with l_col1:
                    line_y = st.selectbox("Select Numeric Column (Y-axis):", options=numeric_cols, key="line_y")
                with l_col2:
                    x_options = ["Row Index"] + list(working_df.columns)
                    line_x = st.selectbox("Select X-axis:", options=x_options, key="line_x")

                fig, ax = plt.subplots(figsize=(9, 4.5))
                if line_x == "Row Index":
                    ax.plot(working_df.index, working_df[line_y], marker="o", color="#6366F1", linewidth=2, markersize=4)
                    ax.set_xlabel("Row Index", fontsize=11)
                else:
                    ax.plot(working_df[line_x].astype(str), working_df[line_y], marker="o", color="#6366F1", linewidth=2, markersize=4)
                    ax.set_xlabel(line_x, fontsize=11)
                    plt.xticks(rotation=45, ha="right")
                
                ax.set_title(f"Trend of {line_y}", fontsize=13, fontweight="bold", pad=12)
                ax.set_ylabel(line_y, fontsize=11)
                ax.grid(True, linestyle="--", alpha=0.5)
                st.pyplot(fig)
                plt.close(fig)

            elif chart_type == "Scatter Plot":
                if len(numeric_cols) < 2:
                    st.warning("Scatter plot requires at least 2 numeric columns.")
                else:
                    s_col1, s_col2 = st.columns(2)
                    with s_col1:
                        scat_x = st.selectbox("X-axis Column:", options=numeric_cols, index=0, key="scat_x")
                    with s_col2:
                        scat_y = st.selectbox("Y-axis Column:", options=numeric_cols, index=min(1, len(numeric_cols) - 1), key="scat_y")

                    fig, ax = plt.subplots(figsize=(8, 5))
                    ax.scatter(working_df[scat_x], working_df[scat_y], color="#EC4899", alpha=0.8, edgecolors="none", s=50)
                    ax.set_title(f"Relationship: {scat_x} vs {scat_y}", fontsize=13, fontweight="bold", pad=12)
                    ax.set_xlabel(scat_x, fontsize=11)
                    ax.set_ylabel(scat_y, fontsize=11)
                    ax.grid(True, linestyle="--", alpha=0.5)
                    st.pyplot(fig)
                    plt.close(fig)

            elif chart_type == "Correlation Heatmap":
                if len(numeric_cols) < 2:
                    st.warning("Correlation analysis requires at least 2 numeric columns.")
                else:
                    corr_df = working_df[numeric_cols].corr()
                    fig, ax = plt.subplots(figsize=(7, 5))
                    cax = ax.matshow(corr_df, cmap="coolwarm", vmin=-1, vmax=1)
                    fig.colorbar(cax)
                    
                    ticks = list(range(len(numeric_cols)))
                    ax.set_xticks(ticks)
                    ax.set_yticks(ticks)
                    ax.set_xticklabels(numeric_cols, rotation=45, ha="left")
                    ax.set_yticklabels(numeric_cols)
                    
                    for i in range(len(numeric_cols)):
                        for j in range(len(numeric_cols)):
                            val = corr_df.iloc[i, j]
                            text_color = "white" if abs(val) > 0.5 else "black"
                            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=text_color, fontweight="bold")

                    ax.set_title("Numeric Correlation Matrix", fontsize=13, fontweight="bold", pad=20)
                    st.pyplot(fig)
                    plt.close(fig)


if __name__ == "__main__":
    main()
