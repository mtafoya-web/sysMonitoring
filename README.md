# Python System Monitoring tool

This project is a lightweight Python system monitor with a live terminal dashboard, CSV logging, and threshold-based alerts.

## Demo
<img width="1578" height="750" alt="image" src="https://github.com/user-attachments/assets/a713e462-93a2-49ad-a9b6-485ce194e369" />

## Why This Matters

This project demonstrates practical system observability and automation using lightweight scripting. In IT and infrastructure environments, engineers need real-time visibility into system performance to identify bottlenecks, troubleshoot issues, and prevent failures.

This tool simulates that workflow by continuously monitoring system health, logging performance data, and alerting when resource usage exceeds defined thresholds.

---
## Features

- CPU, memory, disk, and network monitoring
- Live dashboard in the terminal
- CSV metric logging for later analysis
- Configurable interval, duration, output path, and alert thresholds
- Network throughput reporting in MB/s
- Safer argument validation and output directory creation

## Files

- `system_monitor.py`: main monitoring script
- `requirements.txt`: Python dependency list

## System Architecture

```text
Operating System
   -> psutil collects system metrics
   -> Python script processes data
   -> Terminal dashboard displays real-time values
   -> CSV logger stores historical metrics
   -> Alert system checks thresholds

## Requirements

- Python 3.10+
- `pip`

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run with defaults:

```bash
python3 system_monitor.py
```

Run every 2 seconds for 1 minute and save to a custom file:

```bash
python3 system_monitor.py --interval 2 --duration 60 --output data/metrics.csv
```

Run with custom alert thresholds:

```bash
python3 system_monitor.py --cpu-threshold 75 --mem-threshold 85 --disk-threshold 92
```

## Command-Line Options

```text
--interval         Sampling interval in seconds
--duration         Total runtime in seconds
--output           CSV output file path
--cpu-threshold    CPU alert threshold percentage
--mem-threshold    Memory alert threshold percentage
--disk-threshold   Disk alert threshold percentage
```

## Notes

- The script clears the terminal on each refresh to present a dashboard view.
- Disk usage is measured against `/` on Unix-like systems and `C:\` on Windows.
- Network totals are cumulative since boot; upload/download rates are per sampling interval.

## Example CSV Columns

```text
timestamp,cpu_percent,memory_percent,memory_used_mb,memory_total_mb,disk_percent,disk_used_gb,disk_total_gb,bytes_sent_mb,bytes_recv_mb,upload_rate_mbps,download_rate_mbps
```

## Next Ideas

- Add optional JSON logging
- Add per-core CPU stats
- Add email, Slack, or desktop notifications for alerts
- Add charts for historical trends
