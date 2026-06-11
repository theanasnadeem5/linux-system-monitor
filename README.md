# 🖥️ Linux System Monitoring Dashboard

A real-time, web-based system monitoring dashboard built with **Python**, **Streamlit**, and **psutil**. Designed for system engineers and sysadmins to quickly visualize the health of a Linux machine — CPU, memory, disk, network, and running processes — from a browser.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- **Real-time CPU monitoring** — overall usage and per-core breakdown with color-coded thresholds
- **Memory & Swap usage** — gauge visualization with usage percentage
- **Disk usage** — per-partition breakdown with health-based color coding (green/yellow/red)
- **Network I/O statistics** — bytes/packets sent & received, error detection
- **Top processes table** — sorted by CPU usage, includes PID, user, memory %, and status
- **System information panel** — hostname, OS, kernel version, uptime, CPU core count
- **Auto-refresh** — configurable refresh interval (1–10 seconds)
- **Dark mode UI** — clean, professional dashboard styling

## 🛠️ Tech Stack

- **Python 3.10+**
- **Streamlit** — web UI framework
- **psutil** — system and process utilities (cross-platform, Linux-focused)
- **Plotly** — interactive charts and gauges
- **Pandas** — data handling for process tables

## 🚀 Installation & Usage

```bash
git clone https://github.com/<your-username>/linux-system-monitor.git
cd linux-system-monitor

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

streamlit run app.py
```

The dashboard will open at `http://localhost:8501`.

## 📂 Project Structure
