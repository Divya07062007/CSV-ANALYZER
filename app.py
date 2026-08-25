"""
app.py - Main landing page and entry point for the Streamlit File Analyzer Application.
"""

import os
import sys
import streamlit as st
import pandas as pd

# Add the project root to sys.path to enable smooth module resolution
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from utils.file_processing import (
    read_csv_file,
    get_file_metadata,
    analyze_dataframe,
    clean_dataframe,
    convert_df_to_csv_bytes,
)
from utils.system_info import get_all_system_info

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="File Analyzer | Home",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished interface styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.3rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .feature-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-container {
        background: white;
        padding: 12px;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    # Sidebar Navigation & System Snapshot
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/8242/8242984.png", width=65)
        st.title("File Analyzer")
        st.caption("v1.0.0 • Production Ready")
        st.divider()

        st.subheader("📌 Navigation")
        st.info(
            "Use the sidebar navigation to switch between pages:\n\n"
            "• **Home**: Overview & Quick Start\n"
            "• **File Analyzer**: Upload, analyze, clean & visualize data\n"
            "• **System Information**: Real host machine hardware metrics"
        )
        st.divider()

        # Real-time quick system chip in sidebar
        st.subheader("🖥️ Machine Status")
        try:
            sys_info = get_all_system_info()
            st.write(f"**OS**: {sys_info['os']['system']} ({sys_info['os']['machine']})")
            st.write(f"**CPU Usage**: `{sys_info['cpu']['cpu_usage_percent']}%`")
            st.write(f"**RAM Usage**: `{sys_info['memory']['usage_percent']}%`")
        except Exception:
            st.caption("Host diagnostics available on System Info page.")

    # Main Page Content
    st.markdown('<div class="main-header">📊 Streamlit File Analyzer</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">A modular data processing and system diagnostics platform built with Python & Streamlit.</div>',
        unsafe_allow_html=True
    )

    # Top KPI Metrics Overview
    sys_metrics = get_all_system_info()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Operating System", value=f"{sys_metrics['os']['system']}", delta=f"{sys_metrics['os']['release']}")
    with col2:
        st.metric(label="Python Version", value=f"{sys_metrics['python']['version']}", delta="Active Runtime")
    with col3:
        st.metric(label="RAM Usage", value=f"{sys_metrics['memory']['used_formatted']}", delta=f"{sys_metrics['memory']['usage_percent']}% used")
    with col4:
        st.metric(label="Available Disk Space", value=f"{sys_metrics['disk']['free_formatted']}", delta=f"{100 - sys_metrics['disk']['usage_percent']:.1f}% free")

    st.write("")
    st.divider()

    # Core Features Section
    st.header("✨ Key Capabilities")
    
    feat_col1, feat_col2, feat_col3 = st.columns(3)
    
    with feat_col1:
        st.markdown("""
        <div class="feature-card">
            <h4>📁 File Upload & Validation</h4>
            <p>Upload any standard CSV file with automatic encoding detection (UTF-8, Latin-1, CP1252) and real-time schema validation.</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col2:
        st.markdown("""
        <div class="feature-card">
            <h4>🔍 In-Depth Data Analysis</h4>
            <p>Instantly calculate missing values, detect duplicate rows, generate descriptive summary statistics, and review column data types.</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col3:
        st.markdown("""
        <div class="feature-card">
            <h4>🧹 Data Cleaning & Export</h4>
            <p>Eliminate duplicates, handle missing values, preview cleaning impact with before/after row metrics, and download cleaned datasets.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    feat_col4, feat_col5 = st.columns(2)
    with feat_col4:
        st.markdown("""
        <div class="feature-card">
            <h4>📈 Dynamic Data Visualization</h4>
            <p>Generate interactive histograms, bar charts, line plots, and correlation matrices dynamically from uploaded numeric columns.</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col5:
        st.markdown("""
        <div class="feature-card">
            <h4>💻 Real-Time System Information</h4>
            <p>Live hardware inspection: CPU utilization, physical/logical core counts, memory distribution, and Windows storage capacity.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Quick Start & Workflow
    st.header("🚀 Quick Start Guide")
    
    step_col1, step_col2, step_col3, step_col4 = st.columns(4)
    with step_col1:
        st.markdown("##### 1. Upload CSV")
        st.caption("Navigate to **File Analyzer** from the sidebar and upload your dataset or load the sample file.")
    with step_col2:
        st.markdown("##### 2. Inspect Metrics")
        st.caption("Review missing data breakdown, duplicate counts, column schemas, and descriptive statistics.")
    with step_col3:
        st.markdown("##### 3. Clean Dataset")
        st.caption("Apply filters to remove duplicates or handle missing rows, then view row count reduction metrics.")
    with step_col4:
        st.markdown("##### 4. Visualize & Export")
        st.caption("Plot distribution charts and download the cleaned CSV with a single click.")

    st.write("")
    
    # Direct Quick Action Hub
    st.subheader("⚡ Quick Launch")
    q_col1, q_col2 = st.columns(2)
    with q_col1:
        if st.button("📂 Open File Analyzer Page", type="primary", use_container_width=True):
            st.switch_page("pages/file_analyzer.py")
    with q_col2:
        if st.button("🖥️ Open System Information Page", type="secondary", use_container_width=True):
            st.switch_page("pages/system_information.py")

    st.divider()
    st.caption("Streamlit File Analyzer Application • Created with Streamlit, Pandas, NumPy, and Psutil.")


if __name__ == "__main__":
    main()
