#!/usr/bin/env python3
"""
Web View Booster
================
Opens Chrome tabs to a URL at random intervals (5–10 sec) to boost page views.
Shows a live terminal dashboard with view count, rate, and progress bar.

Requirements:
    pip install rich
"""

import webbrowser
import time
import random
import sys
import argparse
from datetime import datetime, timedelta

try:
    from rich.console import Console
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
    from rich.table import Table
    from rich.text import Text
    from rich import box
except ImportError:
    print("Installing 'rich' library...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "rich"])
    from rich.console import Console
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
    from rich.table import Table
    from rich.text import Text
    from rich import box

console = Console()

# ─── History log ────────────────────────────────────────────────────────────
view_log: list[dict] = []   # [{time, count_so_far}]

def open_tab(url: str) -> None:
    """Open URL in a new Chrome tab (falls back to default browser)."""
    # Try Chrome specifically on each OS
    chrome_paths = [
        "chrome",                          # Linux / in PATH
        "google-chrome",                   # Linux alt
        "chromium-browser",                # Linux Chromium
        r"C:/Program Files/Google/Chrome/Application/chrome.exe",  # Windows
        r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",  # macOS
    ]
    opened = False
    for path in chrome_paths:
        try:
            browser = webbrowser.get(path)
            browser.open_new_tab(url)
            opened = True
            break
        except Exception:
            continue
    if not opened:
        webbrowser.open_new_tab(url)   # fallback to system default


def build_dashboard(
    url: str,
    total_views: int,
    target: int,
    start_time: datetime,
    next_open_in: float,
    min_delay: int,
    max_delay: int,
) -> Table:
    """Render the live dashboard table."""

    elapsed = datetime.now() - start_time
    elapsed_sec = elapsed.total_seconds()
    rate = total_views / elapsed_sec * 60 if elapsed_sec > 0 else 0  # views/min

    # Progress bar (filled portion)
    filled = int((total_views / target) * 40) if target else 0
    bar = "█" * filled + "░" * (40 - filled)
    pct = (total_views / target * 100) if target else 0

    # ETA
    if rate > 0 and target:
        remaining = target - total_views
        eta_sec = (remaining / rate) * 60
        eta = str(timedelta(seconds=int(eta_sec)))
    else:
        eta = "calculating..."

    grid = Table.grid(padding=(0, 2))
    grid.add_column(justify="right", style="bold cyan", no_wrap=True)
    grid.add_column(justify="left")

    grid.add_row("🌐  URL",          f"[bold white]{url}[/]")
    grid.add_row("👁  Views Sent",   f"[bold green]{total_views}[/]  /  {target}")
    grid.add_row("📊  Progress",     f"[green]{bar}[/] [bold]{pct:.1f}%[/]")
    grid.add_row("⚡  Rate",         f"[yellow]{rate:.1f} views/min[/]")
    grid.add_row("⏱  Elapsed",      f"[magenta]{str(elapsed).split('.')[0]}[/]")
    grid.add_row("🏁  ETA",          f"[blue]{eta}[/]")
    grid.add_row("⏳  Next tab in",  f"[bold white]{next_open_in:.1f}s[/]")
    grid.add_row("🔀  Interval",     f"[dim]{min_delay}–{max_delay} seconds[/]")

    panel = Panel(
        grid,
        title="[bold cyan]🚀 Web View Booster[/]",
        subtitle="[dim]Press Ctrl+C to stop[/]",
        border_style="cyan",
        box=box.ROUNDED,
    )
    return panel


def run(
    url: str,
    target: int = 100,
    min_delay: int = 5,
    max_delay: int = 10,
) -> None:
    """Main loop: open tabs and display live dashboard."""

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    console.print(f"\n[bold cyan]Web View Booster[/] — targeting [green]{url}[/]\n")
    console.print(f"[dim]Opening [bold]{target}[/] tabs  |  delay [bold]{min_delay}–{max_delay}s[/][/dim]\n")

    start_time = datetime.now()
    total_views = 0
    next_delay = random.uniform(min_delay, max_delay)

    with Live(console=console, refresh_per_second=4) as live:
        while total_views < target:
            # Countdown until next tab opens
            tick_start = time.time()
            while True:
                remaining = next_delay - (time.time() - tick_start)
                if remaining <= 0:
                    break
                live.update(
                    build_dashboard(
                        url, total_views, target,
                        start_time, remaining,
                        min_delay, max_delay,
                    )
                )
                time.sleep(0.25)

            # Open the tab
            open_tab(url)
            total_views += 1
            view_log.append({"time": datetime.now(), "total": total_views})
            next_delay = random.uniform(min_delay, max_delay)

            # Final refresh
            live.update(
                build_dashboard(
                    url, total_views, target,
                    start_time, next_delay,
                    min_delay, max_delay,
                )
            )

    # ── Summary ──────────────────────────────────────────────────────────────
    elapsed = datetime.now() - start_time
    elapsed_sec = elapsed.total_seconds()
    avg_rate = total_views / elapsed_sec * 60

    summary = Table(title="✅ Session Summary", box=box.SIMPLE_HEAVY, border_style="green")
    summary.add_column("Metric", style="cyan", justify="right")
    summary.add_column("Value", style="bold white")
    summary.add_row("URL",            url)
    summary.add_row("Total Views",    str(total_views))
    summary.add_row("Total Time",     str(elapsed).split(".")[0])
    summary.add_row("Avg Rate",       f"{avg_rate:.1f} views/min")
    summary.add_row("Interval Used",  f"{min_delay}–{max_delay} seconds")

    console.print("\n")
    console.print(summary)


# ─── CLI ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Boost web page views by opening Chrome tabs automatically.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python web_view_booster.py https://example.com
  python web_view_booster.py example.com --views 200 --min 5 --max 15
        """,
    )
    parser.add_argument("url",              help="Target URL (e.g. https://example.com)")
    parser.add_argument("--views", "-v",    type=int, default=100, help="Total views to send (default: 100)")
    parser.add_argument("--min",   "-n",    type=int, default=5,   help="Minimum delay in seconds (default: 5)")
    parser.add_argument("--max",   "-x",    type=int, default=10,  help="Maximum delay in seconds (default: 10)")

    args = parser.parse_args()

    if args.min < 1:
        console.print("[red]--min must be at least 1 second[/]")
        sys.exit(1)
    if args.max < args.min:
        console.print("[red]--max must be >= --min[/]")
        sys.exit(1)

    try:
        run(args.url, target=args.views, min_delay=args.min, max_delay=args.max)
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]⚠  Stopped by user.[/]")
        if view_log:
            console.print(f"[green]Views sent before stop: {view_log[-1]['total']}[/]")


if __name__ == "__main__":
    main()