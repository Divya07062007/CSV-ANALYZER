"""
file_processing.py - Core backend logic for reading, validating, analyzing,
and cleaning CSV dataset files for the Streamlit File Analyzer application.
"""

from typing import Dict, Any, Tuple, List, Optional
import io
import pandas as pd
import numpy as np


def format_file_size(size_in_bytes: int) -> str:
    """Format byte size into human-readable string (Bytes, KB, MB, GB)."""
    if size_in_bytes < 1024:
        return f"{size_in_bytes} Bytes"
    elif size_in_bytes < 1024 * 1024:
        return f"{size_in_bytes / 1024:.2f} KB"
    elif size_in_bytes < 1024 * 1024 * 1024:
        return f"{size_in_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_in_bytes / (1024 * 1024 * 1024):.2f} GB"


def read_csv_file(uploaded_file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Read and parse an uploaded CSV file or file buffer using Pandas.
    Handles multiple common encodings (utf-8, utf-8-sig, latin-1, cp1252).

    Returns:
        Tuple[Optional[pd.DataFrame], Optional[str]]: (DataFrame, error_message)
    """
    if uploaded_file is None:
        return None, "No file provided."

    encodings = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
    
    # If it's an uploaded file object from Streamlit, reset buffer position
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    
    for encoding in encodings:
        try:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding=encoding)
            
            if df.empty:
                return None, "The uploaded CSV file is empty."
                
            return df, None
        except UnicodeDecodeError:
            continue
        except pd.errors.EmptyDataError:
            return None, "The uploaded CSV file contains no data."
        except pd.errors.ParserError as e:
            return None, f"Failed to parse CSV file: {str(e)}"
        except Exception as e:
            return None, f"An unexpected error occurred while reading the file: {str(e)}"

    return None, "Unable to decode the CSV file with supported encodings (UTF-8, Latin-1, CP1252)."


def get_file_metadata(uploaded_file, df: pd.DataFrame) -> Dict[str, Any]:
    """
    Extract file metadata including name, dimensions, and size.

    Returns:
        Dict containing file_name, row_count, col_count, file_size_formatted, file_size_bytes, memory_usage
    """
    file_name = getattr(uploaded_file, "name", "Uploaded_Data.csv")
    
    # Calculate file size
    if hasattr(uploaded_file, "size"):
        size_bytes = uploaded_file.size
    elif hasattr(uploaded_file, "getbuffer"):
        size_bytes = uploaded_file.getbuffer().nbytes
    elif hasattr(uploaded_file, "getvalue"):
        size_bytes = len(uploaded_file.getvalue())
    else:
        # Fallback approximation from dataframe
        size_bytes = int(df.memory_usage(deep=True).sum())

    memory_bytes = int(df.memory_usage(deep=True).sum())

    return {
        "file_name": file_name,
        "row_count": int(df.shape[0]),
        "col_count": int(df.shape[1]),
        "file_size_bytes": size_bytes,
        "file_size_formatted": format_file_size(size_bytes),
        "memory_usage_formatted": format_file_size(memory_bytes),
    }


def analyze_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Perform comprehensive dataset analysis including missing values,
    duplicates, column data types, and descriptive statistics.

    Returns:
        Dict containing analysis metrics and summary tables.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    
    # 1. Missing Values Analysis
    missing_series = df.isnull().sum()
    missing_percentage = (missing_series / total_rows * 100).round(2)
    missing_summary = pd.DataFrame({
        "Column": missing_series.index,
        "Missing Values": missing_series.values,
        "Missing Percentage (%)": missing_percentage.values
    }).sort_values(by="Missing Values", ascending=False).reset_index(drop=True)
    
    total_missing_cells = int(missing_series.sum())
    rows_with_missing = int(df.isnull().any(axis=1).sum())

    # 2. Duplicate Rows Analysis
    duplicate_mask = df.duplicated()
    duplicate_count = int(duplicate_mask.sum())
    duplicate_percentage = round((duplicate_count / total_rows * 100), 2) if total_rows > 0 else 0.0
    duplicate_rows = df[duplicate_mask] if duplicate_count > 0 else pd.DataFrame()

    # 3. Column Classification & Types
    column_types = pd.DataFrame({
        "Column": df.columns,
        "Data Type": [str(t) for t in df.dtypes],
        "Non-Null Count": df.notnull().sum().values,
        "Unique Values": df.nunique().values
    }).reset_index(drop=True)

    numeric_columns = list(df.select_dtypes(include=[np.number]).columns)
    categorical_columns = list(df.select_dtypes(include=["object", "string", "category", "bool"]).columns)
    datetime_columns = list(df.select_dtypes(include=["datetime", "datetime64"]).columns)

    # 4. Summary Statistics
    numeric_stats = df.describe().T if len(numeric_columns) > 0 else pd.DataFrame()
    categorical_stats = df.describe(include=["object", "string", "category", "bool"]).T if len(categorical_columns) > 0 else pd.DataFrame()

    return {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "total_missing_cells": total_missing_cells,
        "rows_with_missing": rows_with_missing,
        "missing_summary": missing_summary,
        "duplicate_count": duplicate_count,
        "duplicate_percentage": duplicate_percentage,
        "duplicate_rows": duplicate_rows,
        "column_types": column_types,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "datetime_columns": datetime_columns,
        "numeric_stats": numeric_stats,
        "categorical_stats": categorical_stats,
    }


def clean_dataframe(
    df: pd.DataFrame,
    remove_duplicates: bool = False,
    remove_missing: bool = False,
    missing_subset: Optional[List[str]] = None,
    fill_missing_numeric: Optional[str] = None  # None, 'mean', 'median', 'zero'
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Clean the dataset based on user-selected actions.

    Returns:
        Tuple[pd.DataFrame, Dict[str, Any]]: (Cleaned DataFrame, Cleaning summary report)
    """
    original_row_count = len(df)
    original_missing_count = int(df.isnull().sum().sum())
    
    cleaned_df = df.copy()
    duplicates_removed = 0
    missing_rows_removed = 0

    # Step 1: Remove duplicates
    if remove_duplicates:
        initial_count = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)
        duplicates_removed = initial_count - len(cleaned_df)

    # Step 2: Remove rows with missing values
    if remove_missing:
        initial_count = len(cleaned_df)
        if missing_subset and len(missing_subset) > 0:
            cleaned_df = cleaned_df.dropna(subset=missing_subset).reset_index(drop=True)
        else:
            cleaned_df = cleaned_df.dropna().reset_index(drop=True)
        missing_rows_removed = initial_count - len(cleaned_df)

    # Step 3: Optional fill numeric missing values
    if fill_missing_numeric in ["mean", "median", "zero"]:
        numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if cleaned_df[col].isnull().sum() > 0:
                if fill_missing_numeric == "mean":
                    cleaned_df[col] = cleaned_df[col].fillna(cleaned_df[col].mean())
                elif fill_missing_numeric == "median":
                    cleaned_df[col] = cleaned_df[col].fillna(cleaned_df[col].median())
                elif fill_missing_numeric == "zero":
                    cleaned_df[col] = cleaned_df[col].fillna(0)

    final_row_count = len(cleaned_df)
    total_removed_rows = original_row_count - final_row_count
    reduction_percentage = round((total_removed_rows / original_row_count * 100), 2) if original_row_count > 0 else 0.0
    final_missing_count = int(cleaned_df.isnull().sum().sum())

    cleaning_report = {
        "original_rows": original_row_count,
        "final_rows": final_row_count,
        "removed_rows": total_removed_rows,
        "reduction_percentage": reduction_percentage,
        "duplicates_removed": duplicates_removed,
        "missing_rows_removed": missing_rows_removed,
        "original_missing_cells": original_missing_count,
        "final_missing_cells": final_missing_count,
    }

    return cleaned_df, cleaning_report


def convert_df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """
    Convert a DataFrame to UTF-8 encoded CSV bytes suitable for st.download_button.
    """
    return df.to_csv(index=False).encode("utf-8")
