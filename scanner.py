"""
Network Port Scanner
Course: 605346 - Information & Network Security Programming
"""

import socket
import argparse
import os
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime


log_lock = threading.Lock()


def setup_log_file():
    """Create a timestamped log file and return its path."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = "scan_logs"
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, f"scan_{timestamp}.txt")

    # Write header using shutil-compatible open
    with open(log_path, "w") as f:
        f.write(f"Port Scan Log - {datetime.now()}\n")
        f.write("=" * 50 + "\n")

    return log_path


def log_result(log_path, message):
    """Write a result to the log file in a thread-safe way."""
    with log_lock:  # Prevent race conditions between threads
        with open(log_path, "a") as f:
            f.write(message + "\n")


def scan_port(target, port, timeout, log_path):
    """Scan a single TCP port on the target host."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((target, port))
        sock.close()

        thread_id = threading.current_thread().name
        if result == 0:
            msg = f"[{thread_id}] {target}:{port}  OPEN"
            print(msg)
        else:
            msg = f"[{thread_id}] {target}:{port}  closed"

        log_result(log_path, msg)

    except socket.error as e:
        log_result(log_path, f"[ERROR] {target}:{port} - {e}")


def parse_ports(port_arg):
    """Parse port argument: single, range (80-100), or list (22,80,443)."""
    ports = []
    for part in port_arg.split(","):
        if "-" in part:
            start, end = part.split("-")
            ports.extend(range(int(start), int(end) + 1))
        else:
            ports.append(int(part))
    return ports


def main():
    parser = argparse.ArgumentParser(
        description="Multithreaded TCP Port Scanner"
    )
    parser.add_argument("target", help="Target host (IP or hostname)")
    parser.add_argument(
        "-p", "--ports",
        default="1-1024",
        help="Ports to scan: single (80), range (1-1024), or list (22,80,443)"
    )
    parser.add_argument(
        "-t", "--threads",
        type=int,
        default=100,
        help="Number of concurrent threads (default: 100)"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=0.5,
        help="Socket timeout in seconds (default: 0.5)"
    )
    args = parser.parse_args()

    ports = parse_ports(args.ports)
    log_path = setup_log_file()

    print(f"\nScanning {args.target} | Ports: {args.ports} | Threads: {args.threads}")
    print(f"Log file: {log_path}\n")

    start_time = datetime.now()

    # ThreadPoolExecutor manages daemon threads automatically
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        for port in ports:
            executor.submit(scan_port, args.target, port, args.timeout, log_path)

    elapsed = (datetime.now() - start_time).total_seconds()
    summary = f"\nScan complete in {elapsed:.2f}s | {len(ports)} ports scanned"
    print(summary)
    log_result(log_path, summary)

    # Archive completed log using shutil
    archive_dir = "scan_archive"
    os.makedirs(archive_dir, exist_ok=True)
    shutil.copy(log_path, archive_dir)
    print(f"Log archived to: {archive_dir}/")


if __name__ == "__main__":
    main()
