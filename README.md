# Network Port Scanner

A multithreaded TCP port scanner built with Python sockets and `ThreadPoolExecutor`.

---

## Requirements

- Python 3.x (no external libraries needed)

---

## Usage

```bash
python scanner.py <target> [options]
```

### Arguments

| Argument | Description | Default |
|---|---|---|
| `target` | IP address or hostname to scan | required |
| `-p`, `--ports` | Ports: single `80`, range `1-1024`, or list `22,80,443` | `1-1024` |
| `-t`, `--threads` | Number of concurrent threads | `100` |
| `--timeout` | Socket timeout in seconds | `0.5` |

### Examples

```bash
# Scan common ports on a host
python scanner.py 192.168.1.1

# Scan specific ports
python scanner.py 192.168.1.1 -p 22,80,443,8080

# Scan a range with 200 threads
python scanner.py scanme.nmap.org -p 1-500 -t 200

# Scan with a longer timeout (useful for slow networks)
python scanner.py 10.0.0.1 -p 1-1024 --timeout 1.0
```

---

## Output

- Open ports are printed to the terminal in real time
- All results are saved to a **timestamped log file** in `scan_logs/`
- Logs are also archived to `scan_archive/` after each scan

Example log entry:
```
Port Scan Log - 2025-01-15 14:32:10
==================================================
[ThreadPoolExecutor-0_0] 192.168.1.1:22  OPEN
[ThreadPoolExecutor-0_1] 192.168.1.1:80  OPEN
[ThreadPoolExecutor-0_2] 192.168.1.1:443  OPEN

Scan complete in 3.21s | 1024 ports scanned
```

---

## Design Decisions

### Threading with ThreadPoolExecutor
`ThreadPoolExecutor` was chosen over manual thread creation because it manages a fixed pool of worker threads, prevents resource exhaustion, and automatically handles thread lifecycle. Each port scan is submitted as a task to the pool.

### Thread-Safety with Lock
A `threading.Lock()` (`log_lock`) is used to synchronize all writes to the log file. Without this, multiple threads writing simultaneously would cause interleaved/corrupted output — a classic race condition. The lock ensures only one thread writes at a time.

### Daemon Threads
`ThreadPoolExecutor` spawns daemon threads by default, meaning the program exits cleanly when the main thread finishes without needing manual `join()` calls on every thread.

### File Logging with os/shutil
- `os.makedirs()` creates log directories
- `shutil.copy()` archives the completed log after each scan
- Log entries include the thread name for traceability

---

## File Structure

```
NetworkTool/
├── scanner.py       # Main tool
├── README.md        # This file
├── scan_logs/       # Auto-created: timestamped scan results
└── scan_archive/    # Auto-created: archived copies of logs
```
