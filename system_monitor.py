#!/usr/bin/env python3
"""
system_monitor.py

A lightweight system monitoring script that tracks:
- CPU usage
- Memory usage
- Disk usage
- Network I/O

Features:
- Live terminal dashboard
- CSV logging
- Threshold-based alerts
- Configurable sampling interval and duration
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any


def require_psutil():
    """Import psutil with a friendly setup error."""
    try:
        import psutil  # type: ignore
    except ImportError:
        print("Error: psutil is not installed.")
        print("Install it with: pip install -r requirements.txt")
        sys.exit(1)
    return psutil


def clear_screen() -> None:
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def ensure_output_parent(output_file: Path) -> None:
    """Create the output directory if it does not already exist."""
    output_file.parent.mkdir(parents=True, exist_ok=True)


def initialize_csv(output_file: Path) -> None:
    """Create the CSV file and write headers if it does not exist."""
    ensure_output_parent(output_file)

    if not output_file.exists():
        with output_file.open(mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "timestamp",
                    "cpu_percent",
                    "memory_percent",
                    "memory_used_mb",
                    "memory_total_mb",
                    "disk_percent",
                    "disk_used_gb",
                    "disk_total_gb",
                    "bytes_sent_mb",
                    "bytes_recv_mb",
                    "upload_rate_mbps",
                    "download_rate_mbps",
                ]
            )


def get_disk_usage_target() -> str:
    """Return a sensible filesystem path for disk usage checks."""
    return "C:\\" if os.name == "nt" else "/"


def get_system_metrics(
    previous_net: Any | None,
    elapsed_seconds: float,
) -> tuple[dict[str, Any], Any]:
    """Collect current system metrics."""
    psutil = require_psutil()
    net = psutil.net_io_counters()
    virtual_mem = psutil.virtual_memory()
    disk = psutil.disk_usage(get_disk_usage_target())

    upload_rate_mbps = 0.0
    download_rate_mbps = 0.0
    if previous_net is not None and elapsed_seconds > 0:
        upload_rate_mbps = round(
            (net.bytes_sent - previous_net.bytes_sent) / (1024 * 1024) / elapsed_seconds,
            2,
        )
        download_rate_mbps = round(
            (net.bytes_recv - previous_net.bytes_recv) / (1024 * 1024) / elapsed_seconds,
            2,
        )

    metrics = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": virtual_mem.percent,
        "memory_used_mb": round(virtual_mem.used / (1024 * 1024), 2),
        "memory_total_mb": round(virtual_mem.total / (1024 * 1024), 2),
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / (1024**3), 2),
        "disk_total_gb": round(disk.total / (1024**3), 2),
        "bytes_sent_mb": round(net.bytes_sent / (1024 * 1024), 2),
        "bytes_recv_mb": round(net.bytes_recv / (1024 * 1024), 2),
        "upload_rate_mbps": upload_rate_mbps,
        "download_rate_mbps": download_rate_mbps,
    }
    return metrics, net


def print_dashboard(metrics: dict[str, Any]) -> None:
    """Print a live dashboard view to the terminal."""
    clear_screen()
    print("=" * 60)
    print("               SYSTEM MONITOR DASHBOARD")
    print("=" * 60)
    print(f"Timestamp        : {metrics['timestamp']}")
    print(f"CPU Usage        : {metrics['cpu_percent']}%")
    print(
        f"Memory Usage     : {metrics['memory_percent']}% "
        f"({metrics['memory_used_mb']} MB / {metrics['memory_total_mb']} MB)"
    )
    print(
        f"Disk Usage       : {metrics['disk_percent']}% "
        f"({metrics['disk_used_gb']} GB / {metrics['disk_total_gb']} GB)"
    )
    print(f"Network Sent     : {metrics['bytes_sent_mb']} MB")
    print(f"Network Received : {metrics['bytes_recv_mb']} MB")
    print(f"Upload Rate      : {metrics['upload_rate_mbps']} MB/s")
    print(f"Download Rate    : {metrics['download_rate_mbps']} MB/s")
    print("=" * 60)


def check_alerts(
    metrics: dict[str, Any],
    cpu_threshold: float,
    mem_threshold: float,
    disk_threshold: float,
) -> None:
    """Print alerts if thresholds are exceeded."""
    alerts = []

    if metrics["cpu_percent"] >= cpu_threshold:
        alerts.append(
            f"ALERT: CPU usage is high at {metrics['cpu_percent']}% "
            f"(threshold: {cpu_threshold}%)"
        )

    if metrics["memory_percent"] >= mem_threshold:
        alerts.append(
            f"ALERT: Memory usage is high at {metrics['memory_percent']}% "
            f"(threshold: {mem_threshold}%)"
        )

    if metrics["disk_percent"] >= disk_threshold:
        alerts.append(
            f"ALERT: Disk usage is high at {metrics['disk_percent']}% "
            f"(threshold: {disk_threshold}%)"
        )

    if alerts:
        print("\n".join(alerts))
        print("-" * 60)


def log_to_csv(output_file: Path, metrics: dict[str, Any]) -> None:
    """Append one row of metrics to the CSV file."""
    with output_file.open(mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                metrics["timestamp"],
                metrics["cpu_percent"],
                metrics["memory_percent"],
                metrics["memory_used_mb"],
                metrics["memory_total_mb"],
                metrics["disk_percent"],
                metrics["disk_used_gb"],
                metrics["disk_total_gb"],
                metrics["bytes_sent_mb"],
                metrics["bytes_recv_mb"],
                metrics["upload_rate_mbps"],
                metrics["download_rate_mbps"],
            ]
        )


def positive_number(value: str) -> float:
    """Argparse validator for positive numeric values."""
    parsed = float(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be greater than 0")
    return parsed


def percentage_threshold(value: str) -> float:
    """Argparse validator for percentage thresholds."""
    parsed = float(value)
    if not 0 <= parsed <= 100:
        raise argparse.ArgumentTypeError("threshold must be between 0 and 100")
    return parsed


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Monitor system performance and log metrics."
    )
    parser.add_argument(
        "--interval",
        type=positive_number,
        default=2,
        help="Sampling interval in seconds (default: 2)",
    )
    parser.add_argument(
        "--duration",
        type=positive_number,
        default=30,
        help="Total duration to run in seconds (default: 30)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("system_metrics.csv"),
        help="CSV output file (default: system_metrics.csv)",
    )
    parser.add_argument(
        "--cpu-threshold",
        type=percentage_threshold,
        default=80.0,
        help="CPU alert threshold percentage (default: 80)",
    )
    parser.add_argument(
        "--mem-threshold",
        type=percentage_threshold,
        default=80.0,
        help="Memory alert threshold percentage (default: 80)",
    )
    parser.add_argument(
        "--disk-threshold",
        type=percentage_threshold,
        default=90.0,
        help="Disk alert threshold percentage (default: 90)",
    )
    return parser.parse_args()


def main() -> None:
    """Run the monitoring loop."""
    args = parse_args()
    psutil = require_psutil()
    initialize_csv(args.output)

    # Prime CPU sampling so the first reading is more meaningful.
    psutil.cpu_percent(interval=None)

    end_time = time.time() + args.duration
    previous_net = None
    previous_sample_time = time.time()

    try:
        while time.time() < end_time:
            current_time = time.time()
            elapsed_seconds = current_time - previous_sample_time
            metrics, previous_net = get_system_metrics(previous_net, elapsed_seconds)
            previous_sample_time = current_time

            print_dashboard(metrics)
            check_alerts(
                metrics,
                cpu_threshold=args.cpu_threshold,
                mem_threshold=args.mem_threshold,
                disk_threshold=args.disk_threshold,
            )
            log_to_csv(args.output, metrics)
            time.sleep(args.interval)

        print(f"\nMonitoring complete. Metrics saved to {args.output}")

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
        print(f"Metrics collected so far are available in {args.output}")


if __name__ == "__main__":
    main()
