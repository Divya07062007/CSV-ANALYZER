"""
system_information.py - Real-time host machine and runtime diagnostics page
for Streamlit File Analyzer.
"""

import os
import sys
import streamlit as st
import pandas as pd

# Ensure utils directory is accessible
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from utils.system_info import get_all_system_info

# Page configuration
st.set_page_config(
    page_title="System Information | Host Diagnostics",
    page_icon="🖥️",
    layout="wide"
)

# Custom CSS styling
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
    .status-badge {
        background-color: #ECFDF5;
        border: 1px solid #A7F3D0;
        color: #065F46;
        padding: 6px 12px;
        border-radius: 6px;
        font-size: 0.9rem;
        display: inline-block;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    st.markdown('<div class="page-title">🖥️ System Information & Diagnostics</div>', unsafe_allow_html=True)
    st.write("Real-time host environment telemetry, hardware metrics, and OS specifications.")
    
    top_col1, top_col2 = st.columns([3, 1])
    with top_col1:
        st.markdown('<div class="status-badge">● Host Diagnostics Active (Live Data)</div>', unsafe_allow_html=True)
    with top_col2:
        if st.button("🔄 Refresh Telemetry", use_container_width=True):
            st.rerun()

    st.divider()

    # Retrieve live host machine metrics
    with st.spinner("Querying host hardware telemetry..."):
        info = get_all_system_info()

    os_info = info["os"]
    py_info = info["python"]
    cpu_info = info["cpu"]
    mem_info = info["memory"]
    disk_info = info["disk"]
    uptime_info = info["uptime"]

    # ----------------------------------------------------
    # SECTION 1: OVERVIEW METRICS
    # ----------------------------------------------------
    st.markdown('<div class="section-header">1. ⚡ Quick Telemetry Overview</div>', unsafe_allow_html=True)
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric(label="Operating System", value=f"{os_info['system']} {os_info['release']}", delta=f"{os_info['machine']}")
    with kpi2:
        st.metric(label="CPU Real-Time Load", value=f"{cpu_info['cpu_usage_percent']}%", delta=f"{cpu_info['logical_cores']} Threads Active")
    with kpi3:
        st.metric(label="Memory (RAM) Used", value=f"{mem_info['used_formatted']}", delta=f"{mem_info['usage_percent']}% of {mem_info['total_formatted']}")
    with kpi4:
        st.metric(label="Storage Used", value=f"{disk_info['used_formatted']}", delta=f"{disk_info['usage_percent']}% of {disk_info['total_formatted']}")

    st.write("")

    # ----------------------------------------------------
    # SECTION 2: CPU & PROCESSOR DETAILS
    # ----------------------------------------------------
    st.markdown('<div class="section-header">2. ⚙️ CPU & Processor Specifications</div>', unsafe_allow_html=True)
    
    cpu_col1, cpu_col2 = st.columns([1, 1])
    
    with cpu_col1:
        st.write(f"**Processor Name**: `{os_info['processor']}`")
        st.write(f"**Physical Cores**: `{cpu_info['physical_cores']}`")
        st.write(f"**Logical (Thread) Cores**: `{cpu_info['logical_cores']}`")
        st.write(f"**Base / Max Frequency**: `{cpu_info['freq_current']} / {cpu_info['freq_max']}`")

    with cpu_col2:
        st.write("**Current CPU Utilization**")
        cpu_pct = float(cpu_info['cpu_usage_percent'])
        st.progress(min(max(cpu_pct / 100.0, 0.0), 1.0))
        st.caption(f"Current processor load is at **{cpu_pct}%** capacity.")

    st.divider()

    # ----------------------------------------------------
    # SECTION 3: MEMORY & STORAGE TELEMETRY
    # ----------------------------------------------------
    st.markdown('<div class="section-header">3. 🧠 Memory (RAM) & Disk Storage</div>', unsafe_allow_html=True)
    
    res_col1, res_col2 = st.columns(2)
    
    with res_col1:
        st.subheader("RAM (Virtual Memory)")
        mem_pct = float(mem_info['usage_percent'])
        st.progress(min(max(mem_pct / 100.0, 0.0), 1.0))
        
        mem_table = pd.DataFrame({
            "Metric": ["Total Installed RAM", "Used RAM", "Available RAM", "Utilization Rate"],
            "Value": [
                mem_info['total_formatted'],
                mem_info['used_formatted'],
                mem_info['available_formatted'],
                f"{mem_info['usage_percent']}%"
            ]
        })
        st.dataframe(mem_table, use_container_width=True, hide_index=True)

    with res_col2:
        st.subheader(f"Disk Storage ({disk_info['mount_point']})")
        disk_pct = float(disk_info['usage_percent'])
        st.progress(min(max(disk_pct / 100.0, 0.0), 1.0))
        
        disk_table = pd.DataFrame({
            "Metric": ["Drive Mount Path", "Total Capacity", "Used Space", "Free Space", "Storage Utilization"],
            "Value": [
                disk_info['mount_point'],
                disk_info['total_formatted'],
                disk_info['used_formatted'],
                disk_info['free_formatted'],
                f"{disk_info['usage_percent']}%"
            ]
        })
        st.dataframe(disk_table, use_container_width=True, hide_index=True)

    st.divider()

    # ----------------------------------------------------
    # SECTION 4: PLATFORM, RUNTIME & NETWORK
    # ----------------------------------------------------
    st.markdown('<div class="section-header">4. 🌐 OS Environment & Python Runtime</div>', unsafe_allow_html=True)
    
    env_col1, env_col2 = st.columns(2)
    
    with env_col1:
        st.subheader("Operating System Details")
        os_table = pd.DataFrame({
            "Property": [
                "Operating System",
                "OS Release",
                "OS Version (Build)",
                "Machine Architecture",
                "Bit Architecture",
                "Host Name"
            ],
            "Value": [
                os_info["system"],
                os_info["release"],
                os_info["version"],
                os_info["machine"],
                os_info["architecture"],
                os_info["hostname"]
            ]
        })
        st.dataframe(os_table, use_container_width=True, hide_index=True)

    with env_col2:
        st.subheader("Python Environment")
        py_table = pd.DataFrame({
            "Property": [
                "Python Version",
                "Implementation",
                "Compiler",
                "System Boot Time",
                "System Uptime",
                "Executable Path"
            ],
            "Value": [
                py_info["version"],
                py_info["implementation"],
                py_info["compiler"],
                uptime_info["boot_time"],
                uptime_info["uptime_str"],
                py_info["executable"]
            ]
        })
        st.dataframe(py_table, use_container_width=True, hide_index=True)

    st.caption("All system parameters are retrieved dynamically at runtime using platform, psutil, socket, and sys.")


if __name__ == "__main__":
    main()
