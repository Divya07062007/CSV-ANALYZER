"""
system_info.py - Real-time host machine and environment diagnostic logic
for the Streamlit File Analyzer application.
"""

from typing import Dict, Any, List
import datetime
import os
import platform
import socket
import sys
import psutil


def format_bytes(bytes_value: int) -> str:
    """Format bytes into readable units (Bytes, KB, MB, GB, TB)."""
    if bytes_value < 1024:
        return f"{bytes_value} B"
    elif bytes_value < 1024 ** 2:
        return f"{bytes_value / 1024:.2f} KB"
    elif bytes_value < 1024 ** 3:
        return f"{bytes_value / (1024 ** 2):.2f} MB"
    elif bytes_value < 1024 ** 4:
        return f"{bytes_value / (1024 ** 3):.2f} GB"
    else:
        return f"{bytes_value / (1024 ** 4):.2f} TB"


def get_os_info() -> Dict[str, Any]:
    """Retrieve operating system and platform metadata."""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "architecture": platform.architecture()[0],
        "processor": platform.processor() or "Unknown / Generic Processor",
        "hostname": socket.gethostname(),
        "platform_summary": platform.platform(),
    }


def get_python_info() -> Dict[str, Any]:
    """Retrieve Python runtime environment details."""
    return {
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "compiler": platform.python_compiler(),
        "executable": sys.executable,
        "build": platform.python_build()[0],
    }


def get_cpu_info() -> Dict[str, Any]:
    """Retrieve CPU core counts, frequency, and real-time utilization."""
    physical_cores = psutil.cpu_count(logical=False) or 1
    logical_cores = psutil.cpu_count(logical=True) or 1
    
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
    except Exception:
        cpu_percent = 0.0

    try:
        cpu_freq = psutil.cpu_freq()
        freq_current = f"{cpu_freq.current:.1f} MHz" if cpu_freq else "N/A"
        freq_max = f"{cpu_freq.max:.1f} MHz" if cpu_freq and cpu_freq.max else "N/A"
    except Exception:
        freq_current = "N/A"
        freq_max = "N/A"

    return {
        "physical_cores": physical_cores,
        "logical_cores": logical_cores,
        "cpu_usage_percent": cpu_percent,
        "freq_current": freq_current,
        "freq_max": freq_max,
    }


def get_memory_info() -> Dict[str, Any]:
    """Retrieve RAM (virtual memory) and swap memory statistics."""
    vm = psutil.virtual_memory()
    
    return {
        "total_bytes": vm.total,
        "available_bytes": vm.available,
        "used_bytes": vm.used,
        "total_formatted": format_bytes(vm.total),
        "available_formatted": format_bytes(vm.available),
        "used_formatted": format_bytes(vm.used),
        "usage_percent": vm.percent,
        "free_formatted": format_bytes(vm.free) if hasattr(vm, "free") else "N/A",
    }


def get_disk_info() -> Dict[str, Any]:
    """
    Retrieve disk storage metrics for the current execution drive
    with robust cross-platform and Windows compatibility.
    """
    # Determine the root drive path
    if platform.system() == "Windows":
        # Get the drive letter of current working directory e.g., 'C:\\'
        drive_letter, _ = os.path.splitdrive(os.getcwd())
        root_path = drive_letter + "\\" if drive_letter else "C:\\"
    else:
        root_path = "/"

    try:
        usage = psutil.disk_usage(root_path)
        total = usage.total
        used = usage.used
        free = usage.free
        percent = usage.percent
    except Exception:
        # Fallback to general partition lookup
        partitions = psutil.disk_partitions()
        if partitions:
            usage = psutil.disk_usage(partitions[0].mountpoint)
            root_path = partitions[0].mountpoint
            total = usage.total
            used = usage.used
            free = usage.free
            percent = usage.percent
        else:
            root_path = "N/A"
            total, used, free, percent = 0, 0, 0, 0.0

    return {
        "mount_point": root_path,
        "total_bytes": total,
        "used_bytes": used,
        "free_bytes": free,
        "total_formatted": format_bytes(total),
        "used_formatted": format_bytes(used),
        "free_formatted": format_bytes(free),
        "usage_percent": percent,
    }


def get_uptime_info() -> Dict[str, Any]:
    """Retrieve system boot time and calculated uptime."""
    boot_timestamp = psutil.boot_time()
    boot_time = datetime.datetime.fromtimestamp(boot_timestamp)
    now = datetime.datetime.now()
    uptime_duration = now - boot_time
    
    hours, remainder = divmod(int(uptime_duration.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    days = hours // 24
    hours = hours % 24

    uptime_str = f"{days}d {hours}h {minutes}m" if days > 0 else f"{hours}h {minutes}m {seconds}s"

    return {
        "boot_time": boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        "uptime_str": uptime_str,
    }


def get_all_system_info() -> Dict[str, Any]:
    """Compile all system diagnostics into a single dictionary."""
    return {
        "os": get_os_info(),
        "python": get_python_info(),
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "disk": get_disk_info(),
        "uptime": get_uptime_info(),
    }
