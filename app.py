"""
Linux System Monitoring Dashboard
A real-time system monitoring tool built with Streamlit.
Monitors CPU, Memory, Disk, Network, and Running Processes.
"""

import streamlit as st
import psutil
import platform
import time
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Linux System Monitor",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .metric-card {
        background-color: #1c1f26;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #00d4ff;
        margin-bottom: 10px;
    }
    .stMetric { background-color: #1c1f26; padding: 10px; border-radius: 8px; }
    h1, h2, h3 { color: #00d4ff; }
    </style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------
def get_size(bytes_val, suffix="B"):
    """Convert bytes to human readable format."""
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes_val < factor:
            return f"{bytes_val:.2f}{unit}{suffix}"
        bytes_val /= factor
    return f"{bytes_val:.2f}P{suffix}"


def get_status_color(value, warn_threshold=70, crit_threshold=90):
    """Return color based on threshold value."""
    if value >= crit_threshold:
        return "🔴", "#ff4b4b"
    elif value >= warn_threshold:
        return "🟡", "#ffc107"
    return "🟢", "#00cc66"


def get_system_info():
    """Get static system information."""
    uname = platform.uname()
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    return {
        "System": uname.system,
        "Node Name": uname.node,
        "Release": uname.release,
        "Version": uname.version,
        "Machine": uname.machine,
        "Processor": uname.processor or "N/A",
        "Boot Time": boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        "Uptime": str(uptime).split('.')[0]
    }


def get_cpu_info():
    """Get CPU usage information."""
    return {
        "overall": psutil.cpu_percent(interval=0.5),
        "per_core": psutil.cpu_percent(interval=0.5, percpu=True),
        "freq": psutil.cpu_freq(),
        "cores_physical": psutil.cpu_count(logical=False),
        "cores_logical": psutil.cpu_count(logical=True)
    }


def get_memory_info():
    """Get memory usage information."""
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "total": vm.total,
        "available": vm.available,
        "used": vm.used,
        "percent": vm.percent,
        "swap_total": swap.total,
        "swap_used": swap.used,
        "swap_percent": swap.percent
    }


def get_disk_info():
    """Get disk usage information for all partitions."""
    partitions = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "Device": part.device,
                "Mountpoint": part.mountpoint,
                "FS Type": part.fstype,
                "Total": get_size(usage.total),
                "Used": get_size(usage.used),
                "Free": get_size(usage.free),
                "Percent": usage.percent
            })
        except (PermissionError, OSError):
            continue
    return partitions


def get_network_info():
    """Get network I/O statistics."""
    net = psutil.net_io_counters()
    return {
        "bytes_sent": net.bytes_sent,
        "bytes_recv": net.bytes_recv,
        "packets_sent": net.packets_sent,
        "packets_recv": net.packets_recv,
        "errin": net.errin,
        "errout": net.errout
    }


def get_top_processes(limit=10):
    """Get top processes by CPU usage."""
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'status']):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    df = pd.DataFrame(procs)
    if df.empty:
        return df
    df = df.sort_values('cpu_percent', ascending=False).head(limit)
    df['memory_percent'] = df['memory_percent'].round(2)
    df['cpu_percent'] = df['cpu_percent'].round(2)
    return df


# ---------------- SIDEBAR ----------------
st.sidebar.title("🖥️ System Monitor")
st.sidebar.markdown("---")

refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 1, 10, 3)
auto_refresh = st.sidebar.checkbox("Auto Refresh", value=True)

st.sidebar.markdown("---")
st.sidebar.subheader("System Info")
sys_info = get_system_info()
for key, val in sys_info.items():
    st.sidebar.text(f"{key}: {val}")

st.sidebar.markdown("---")
st.sidebar.caption("Built with Python, Streamlit & psutil")
st.sidebar.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")


# ---------------- MAIN DASHBOARD ----------------
st.title("🖥️ Linux System Monitoring Dashboard")
st.markdown(f"**Hostname:** `{sys_info['Node Name']}` | **Uptime:** `{sys_info['Uptime']}` | **OS:** `{sys_info['System']} {sys_info['Release']}`")
st.markdown("---")

# CPU Section
cpu = get_cpu_info()
mem = get_memory_info()

col1, col2, col3, col4 = st.columns(4)

cpu_icon, cpu_color = get_status_color(cpu['overall'])
mem_icon, mem_color = get_status_color(mem['percent'])

with col1:
    st.metric(f"{cpu_icon} CPU Usage", f"{cpu['overall']}%")
with col2:
    st.metric(f"{mem_icon} Memory Usage", f"{mem['percent']}%", f"{get_size(mem['used'])} / {get_size(mem['total'])}")
with col3:
    swap_icon, _ = get_status_color(mem['swap_percent'])
    st.metric(f"{swap_icon} Swap Usage", f"{mem['swap_percent']}%", f"{get_size(mem['swap_used'])} / {get_size(mem['swap_total'])}")
with col4:
    st.metric("⚙️ CPU Cores", f"{cpu['cores_logical']} Logical", f"{cpu['cores_physical']} Physical")

st.markdown("---")

# CPU Per Core Chart
st.subheader("📊 CPU Usage Per Core")
core_data = pd.DataFrame({
    "Core": [f"Core {i}" for i in range(len(cpu['per_core']))],
    "Usage (%)": cpu['per_core']
})

fig_cpu = go.Figure(data=[
    go.Bar(
        x=core_data["Core"],
        y=core_data["Usage (%)"],
        marker_color=['#ff4b4b' if v > 90 else '#ffc107' if v > 70 else '#00cc66' for v in core_data["Usage (%)"]],
        text=core_data["Usage (%)"],
        texttemplate='%{text}%',
        textposition='outside'
    )
])
fig_cpu.update_layout(
    yaxis_range=[0, 100],
    template="plotly_dark",
    height=350,
    margin=dict(l=20, r=20, t=20, b=20)
)
st.plotly_chart(fig_cpu, use_container_width=True)

# Memory Gauge & Network
col_mem, col_net = st.columns(2)

with col_mem:
    st.subheader("💾 Memory Breakdown")
    fig_mem = go.Figure(go.Indicator(
        mode="gauge+number",
        value=mem['percent'],
        title={'text': "Memory Usage %"},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': mem_color},
            'steps': [
                {'range': [0, 70], 'color': "#1c1f26"},
                {'range': [70, 90], 'color': "#3a2f1c"},
                {'range': [90, 100], 'color': "#3a1c1c"}
            ],
        }
    ))
    fig_mem.update_layout(template="plotly_dark", height=300, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig_mem, use_container_width=True)

with col_net:
    st.subheader("🌐 Network I/O")
    net = get_network_info()
    st.metric("Bytes Sent", get_size(net['bytes_sent']))
    st.metric("Bytes Received", get_size(net['bytes_recv']))
    n_col1, n_col2 = st.columns(2)
    n_col1.metric("Packets Sent", f"{net['packets_sent']:,}")
    n_col2.metric("Packets Received", f"{net['packets_recv']:,}")
    if net['errin'] > 0 or net['errout'] > 0:
        st.warning(f"⚠️ Errors detected — In: {net['errin']}, Out: {net['errout']}")

st.markdown("---")

# Disk Usage
st.subheader("💿 Disk Usage")
disk_data = get_disk_info()
if disk_data:
    disk_df = pd.DataFrame(disk_data)

    def highlight_disk(val):
        if isinstance(val, (int, float)):
            if val >= 90:
                return 'background-color: #3a1c1c; color: #ff4b4b'
            elif val >= 70:
                return 'background-color: #3a2f1c; color: #ffc107'
            return 'background-color: #1c2e1c; color: #00cc66'
        return ''

    st.dataframe(
        disk_df.style.applymap(highlight_disk, subset=['Percent']),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No disk partitions accessible.")

st.markdown("---")

# Top Processes
st.subheader("⚡ Top Processes (by CPU usage)")
proc_df = get_top_processes(10)
if not proc_df.empty:
    proc_df.columns = ['PID', 'Name', 'User', 'CPU %', 'Memory %', 'Status']
    st.dataframe(proc_df, use_container_width=True, hide_index=True)
else:
    st.info("No process information available.")

# Auto refresh
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
