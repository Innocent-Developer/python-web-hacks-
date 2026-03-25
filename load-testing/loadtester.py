#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lightweight async load tester for your own web app.
Continuous mode - hits APIs repeatedly with real-time logs.

Usage:
    python loadtester.py <URL> [URL2] [URL3] ... [options]

Examples:
    python loadtester.py https://api.example.com/endpoint1 https://api.example.com/endpoint2 -c 10
    python loadtester.py http://localhost:3000/api/health -c 50 --continuous
"""

import asyncio
import aiohttp
import argparse
import time
import json
import sys
import csv
import io
from dataclasses import dataclass, field
from collections import defaultdict
from datetime import datetime

# Fix encoding for Windows terminals
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


# ─────────────────────────────
# 🎨 Color Codes
# ─────────────────────────────
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def colored(text, color):
    """Return colored text for terminal"""
    return f"{color}{text}{Colors.RESET}"


# ─────────────────────────────
# 💫 Loading Spinner
# ─────────────────────────────
class Spinner:
    """Minimal blinking loading indicator"""
    def __init__(self):
        self.spinner_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        self.index = 0
    
    def get_frame(self):
        """Get next spinner frame for display"""
        frame = self.spinner_chars[self.index % len(self.spinner_chars)]
        self.index += 1
        return frame


def get_status_color(status_code):
    """Return appropriate color based on status code"""
    if 200 <= status_code < 300:
        return Colors.GREEN
    elif 300 <= status_code < 400:
        return Colors.BLUE
    elif 400 <= status_code < 500:
        return Colors.YELLOW
    else:
        return Colors.RED


# ─────────────────────────────
# 📊 Per-second metrics
# ─────────────────────────────
class TimeSeriesMetrics:
    def __init__(self):
        self.data = defaultdict(lambda: defaultdict(lambda: {"total": 0, "success": 0, "fail": 0}))

    def record(self, url, success: bool):
        sec = int(time.time())
        self.data[url][sec]["total"] += 1
        if success:
            self.data[url][sec]["success"] += 1
        else:
            self.data[url][sec]["fail"] += 1

    def print_live(self, urls):
        now = int(time.time())
        print(f"\n{colored('─' * 80, Colors.CYAN)}")
        print(f"{colored('📊 LIVE STATS - ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), Colors.CYAN)}")
        print(f"{colored('─' * 80, Colors.CYAN)}")
        
        for url in urls:
            d = self.data[url].get(now, {"total": 0, "success": 0, "fail": 0})
            success_pct = (d["success"] / d["total"] * 100) if d["total"] > 0 else 0
            status = colored("✓", Colors.GREEN) if d["fail"] == 0 else colored("✗", Colors.RED)
            print(f"{status} {url}")
            print(f"   RPS: {d['total']} | OK: {colored(str(d['success']), Colors.GREEN)} | FAIL: {colored(str(d['fail']), Colors.RED)} | Success: {success_pct:.1f}%")

    def export_csv(self, filename):
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["url", "timestamp", "rps", "success", "fail"])
            for url in self.data:
                for ts in sorted(self.data[url]):
                    d = self.data[url][ts]
                    writer.writerow([url, ts, d["total"], d["success"], d["fail"]])


# ─────────────────────────────
# 📊 Stats per URL
# ─────────────────────────────
@dataclass
class URLStats:
    url: str = ""
    total: int = 0
    success: int = 0
    failed: int = 0
    latencies: list = field(default_factory=list)

    def avg_latency(self):
        return sum(self.latencies) / len(self.latencies) if self.latencies else 0

    def percentile(self, p):
        if not self.latencies:
            return 0
        s = sorted(self.latencies)
        i = int(len(s) * p / 100)
        return s[min(i, len(s) - 1)]


@dataclass
class Stats:
    total: int = 0
    success: int = 0
    failed: int = 0
    latencies: list = field(default_factory=list)
    url_stats: dict = field(default_factory=dict)  # Track stats per URL

    def get_url_stats(self, url):
        if url not in self.url_stats:
            self.url_stats[url] = URLStats(url=url)
        return self.url_stats[url]

    def avg_latency(self):
        return sum(self.latencies) / len(self.latencies) if self.latencies else 0

    def percentile(self, p):
        if not self.latencies:
            return 0
        s = sorted(self.latencies)
        i = int(len(s) * p / 100)
        return s[min(i, len(s) - 1)]


# ─────────────────────────────
# 🔥 Worker
# ─────────────────────────────
async def worker(session, worker_id, url, method, stats, metrics, end_time, args, continuous=False):
    """Single worker that keeps hitting a URL"""
    request_count = 0

    while True:
        # Exit if duration is set and time exceeded (unless continuous mode)
        if end_time and not continuous and time.time() >= end_time:
            break

        # Exit if continuous mode and user pressed Ctrl+C (handled by main exception)
        url_stats = stats.get_url_stats(url)
        start = time.time()
        
        try:
            kwargs = {"headers": args.headers}

            if args.json:
                kwargs["json"] = args.json
            elif args.data:
                kwargs["data"] = args.data

            async with session.request(method, url, **kwargs) as resp:
                await resp.read()
                latency = time.time() - start
                request_count += 1

                # Update stats
                stats.total += 1
                url_stats.total += 1
                stats.latencies.append(latency)
                url_stats.latencies.append(latency)

                # Check response status
                is_success = 200 <= resp.status < 400
                if is_success:
                    stats.success += 1
                    url_stats.success += 1
                    metrics.record(url, True)
                    status_display = colored(f"[{resp.status}]", get_status_color(resp.status))
                else:
                    stats.failed += 1
                    url_stats.failed += 1
                    metrics.record(url, False)
                    status_display = colored(f"[{resp.status}]", get_status_color(resp.status))

                # Real-time log output
                if args.verbose:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"{colored(timestamp, Colors.WHITE)} | W{worker_id} | {status_display} | {colored(f'{latency:.3f}s', Colors.CYAN)} | {url}")

        except asyncio.TimeoutError:
            stats.total += 1
            url_stats.total += 1
            stats.failed += 1
            url_stats.failed += 1
            metrics.record(url, False)
            print(f"{colored('[TIMEOUT]', Colors.RED)} | W{worker_id} | {url}")

        except Exception as e:
            stats.total += 1
            url_stats.total += 1
            stats.failed += 1
            url_stats.failed += 1
            metrics.record(url, False)
            if args.verbose:
                print(f"{colored('[ERROR]', Colors.RED)} | W{worker_id} | {str(e)} | {url}")

        if args.interval > 0:
            await asyncio.sleep(args.interval)


# ─────────────────────────────
# 🚀 Ramp-up
# ─────────────────────────────
async def ramp_up(session, urls, args, stats, metrics, continuous=False):
    tasks = []
    end_time = None if continuous else (time.time() + args.duration)
    
    step_delay = args.ramp_time / (args.concurrency * len(urls)) if args.ramp_time > 0 else 0
    worker_id = 0

    # Create workers - one per URL per concurrency slot
    for url_idx, url in enumerate(urls):
        for conc_idx in range(args.concurrency):
            worker_id += 1
            tasks.append(asyncio.create_task(
                worker(session, worker_id, url, args.method, stats, metrics, end_time, args, continuous)
            ))

            print(f"🚀 Worker {worker_id} targeting {colored(url, Colors.CYAN)} started")

            if step_delay > 0:
                await asyncio.sleep(step_delay)

    await asyncio.gather(*tasks)


# ─────────────────────────────
# 📡 Main Runner
# ─────────────────────────────
async def run_test(args):
    urls = args.urls if args.urls else [args.url]
    continuous = args.continuous

    stats = Stats()
    metrics = TimeSeriesMetrics()

    timeout = aiohttp.ClientTimeout(total=args.timeout)

    connector = aiohttp.TCPConnector(
        limit=args.concurrency * len(urls),
        ssl=False if args.insecure else None
    )

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:

        print(f"\n{colored('🔥 LOAD TEST STARTED', Colors.BOLD)}")
        print(f"URLs: {', '.join([colored(u, Colors.CYAN) for u in urls])}")
        print(f"Method: {args.method}")
        print(f"Concurrency per URL: {args.concurrency}")
        print(f"Total Workers: {args.concurrency * len(urls)}")
        print(f"Duration: {'∞ (Continuous)' if continuous else f'{args.duration}s'}")
        print(f"Real-time logs: {'ON' if args.verbose else 'OFF (Blinking mode - minimal output)'}")
        print(f"Ramp-up: {args.ramp_time}s\n")

        start_time = time.time()
        spinner = Spinner()

        async def live_stats():
            display_interval = args.display_interval
            while True:
                await asyncio.sleep(display_interval)
                
                if args.verbose:
                    # Verbose mode - show detailed stats
                    metrics.print_live(urls)
                else:
                    # Blinking mode - show minimal spinner
                    now = int(time.time())
                    total_rps = 0
                    total_success = 0
                    total_fail = 0
                    
                    for url in urls:
                        d = metrics.data[url].get(now, {"total": 0, "success": 0, "fail": 0})
                        total_rps += d["total"]
                        total_success += d["success"]
                        total_fail += d["fail"]
                    
                    # Show minimal blinking indicator with current stats
                    spinner_frame = spinner.get_frame()
                    elapsed = int(time.time() - start_time)
                    status_color = Colors.GREEN if total_fail == 0 else Colors.RED
                    
                    print(f"\r{colored(spinner_frame, Colors.CYAN)} RPS: {total_rps} | OK: {colored(str(total_success), Colors.GREEN)} | FAIL: {colored(str(total_fail), Colors.RED)} | {elapsed}s", end="", flush=True)

        ticker = asyncio.create_task(live_stats())

        try:
            await ramp_up(session, urls, args, stats, metrics, continuous)
        finally:
            ticker.cancel()
            try:
                await ticker
            except asyncio.CancelledError:
                pass
            print()  # New line after spinner

    # ───── Final Report ─────
    print("\n" + colored("=" * 80, Colors.CYAN))
    print(colored("📊 FINAL REPORT", Colors.BOLD))
    print(colored("=" * 80, Colors.CYAN))

    elapsed_time = time.time() - start_time
    print(f"\nTotal Requests: {colored(str(stats.total), Colors.BOLD)}")
    print(f"Success: {colored(str(stats.success), Colors.GREEN)}")
    print(f"Failed: {colored(str(stats.failed), Colors.RED)}")
    print(f"Elapsed Time: {colored(f'{elapsed_time:.1f}s', Colors.CYAN)}")
    print(f"Overall RPS: {colored(f'{stats.total / elapsed_time:.2f}', Colors.BOLD)}")
    print(f"Avg Latency: {colored(f'{stats.avg_latency():.4f}s', Colors.CYAN)}")
    print(f"P50: {colored(f'{stats.percentile(50):.4f}s', Colors.YELLOW)}")
    print(f"P90: {colored(f'{stats.percentile(90):.4f}s', Colors.YELLOW)}")
    print(f"P95: {colored(f'{stats.percentile(95):.4f}s', Colors.YELLOW)}")
    print(f"P99: {colored(f'{stats.percentile(99):.4f}s', Colors.YELLOW)}")

    # Per-URL stats
    if len(urls) > 1:
        print(f"\n{colored('─' * 80, Colors.CYAN)}")
        print(colored("Per-URL Statistics", Colors.BOLD))
        print(colored("─" * 80, Colors.CYAN))
        for url, url_stat in stats.url_stats.items():
            success_rate = (url_stat.success / url_stat.total * 100) if url_stat.total > 0 else 0
            print(f"\n{colored(url, Colors.CYAN)}")
            print(f"  Requests: {url_stat.total} | Success: {colored(str(url_stat.success), Colors.GREEN)} | Failed: {colored(str(url_stat.failed), Colors.RED)} ({success_rate:.1f}%)")
            print(f"  Avg Latency: {url_stat.avg_latency():.4f}s | P95: {url_stat.percentile(95):.4f}s")

    if args.export:
        metrics.export_csv(args.export)
        print(f"\n📁 CSV exported: {colored(args.export, Colors.CYAN)}")

    print(f"\n{colored('✓ Test completed', Colors.GREEN)}")


# ─────────────────────────────
# ⚙️ CLI
# ─────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Continuous async load tester for APIs (Blinking mode default - minimal terminal output)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic test with blinking indicator (90% less output)
  python loadtester.py https://api.example.com/status -c 50 -d 10

  # Full verbose mode with all details
  python loadtester.py https://api.example.com/status -c 50 -d 10 --verbose

  # Continuous mode with auto-restart
  python loadtester.py https://api.example.com/ep1 https://api.example.com/ep2 --continuous -c 25

  # With verbose logging
  python loadtester.py https://api.example.com --continuous -c 10 --verbose

  # POSTing with JSON
  python loadtester.py https://api.example.com/submit -c 5 -m POST --json '{"test":true}'
        """
    )

    parser.add_argument("url", nargs="?", help="Single URL to test")
    parser.add_argument("urls", nargs="*", help="Additional URLs to test")

    parser.add_argument("-c", "--concurrency", type=int, default=10, help="Concurrent workers per URL (default: 10)")
    parser.add_argument("-d", "--duration", type=int, default=60, help="Test duration in seconds (default: 60)")
    parser.add_argument("-m", "--method", default="GET", help="HTTP method (GET, POST, etc.)")
    parser.add_argument("-t", "--timeout", type=int, default=10, help="Request timeout in seconds")

    parser.add_argument("--interval", type=float, default=0, help="Delay between requests per worker (seconds)")
    parser.add_argument("--ramp-time", type=int, default=0, help="Ramp-up time to reach full concurrency (seconds)")
    parser.add_argument("--display-interval", type=int, default=10, help="Live stats display interval (seconds)")

    parser.add_argument("--data", help="Request body (form data)")
    parser.add_argument("--json", help="Request body (JSON)")
    parser.add_argument("--header", action="append", help="Add header (format: 'Key: Value')")
    parser.add_argument("--export", help="Export metrics to CSV file")

    parser.add_argument("--continuous", action="store_true", help="Run continuously until Ctrl+C (ignores -d)")
    parser.add_argument("--verbose", action="store_true", help="Show full real-time request logs (default: minimal blinking mode)")
    parser.add_argument("--insecure", action="store_true", help="Ignore SSL verification")

    args = parser.parse_args()

    # Build URL list
    all_urls = []
    if args.url:
        all_urls.append(args.url)
    all_urls.extend(args.urls)

    if not all_urls:
        print(colored("❌ Provide at least one URL", Colors.RED))
        parser.print_help()
        sys.exit(1)

    args.urls = all_urls
    args.url = None  # Clear single url

    # Headers
    args.headers = {}
    if args.header:
        for h in args.header:
            if ":" not in h:
                print(colored(f"❌ Invalid header format: {h} (use 'Key: Value')", Colors.RED))
                sys.exit(1)
            k, v = h.split(":", 1)
            args.headers[k.strip()] = v.strip()

    # JSON parse
    if args.json:
        try:
            args.json = json.loads(args.json)
        except json.JSONDecodeError:
            print(colored(f"❌ Invalid JSON: {args.json}", Colors.RED))
            sys.exit(1)

    # Auto-restart loop - continues until terminal is closed
    restart_count = 0
    ctrl_c_count = 0
    
    while True:
        try:
            restart_count += 1
            if restart_count > 1:
                print(f"\n{colored(f'🔄 AUTO-RESTARTING TEST... (Restart #{restart_count})', Colors.CYAN)}")
                time.sleep(2)  # Brief pause between restarts
                ctrl_c_count = 0  # Reset counter on new test
            
            asyncio.run(run_test(args))
            
            # After test completes, auto-restart
            print(f"\n{colored('⏳ Test completed. Auto-restarting in 5 seconds...', Colors.YELLOW)}")
            print(f"{colored('Close terminal to exit, or press Ctrl+C 5 times.', Colors.YELLOW)}")
            time.sleep(5)
            
        except KeyboardInterrupt:
            ctrl_c_count += 1
            remaining = 5 - ctrl_c_count
            
            if remaining > 0:
                print(f"\n{colored(f'⚠️ Pressed Ctrl+C ({ctrl_c_count}/5). Press {remaining} more times to exit.', Colors.YELLOW)}")
            else:
                print(f"\n{colored('✓ Exited by user', Colors.GREEN)}")
                sys.exit(0)
            
        except Exception as e:
            print(f"\n{colored(f'❌ Error: {str(e)}', Colors.RED)}")
            sys.exit(1)


if __name__ == "__main__":
    main()