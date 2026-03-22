#!/usr/bin/env python3
"""
Advanced IP Geolocation & Location Tracker
===========================================
Features:
  • IP geolocation with city, country, ISP, coordinates
  • Batch processing of multiple IPs
  • Multiple API providers with automatic fallback
  • Fast caching system (JSON & SQLite)
  • Export to JSON, CSV, XML formats
  • Location-based filtering and statistics
  • Real-time dashboard with rich formatting
  • VPN/Proxy detection
  • Logging and error handling
  • Database persistence

Requirements:
    pip install requests rich geoip2 maxminddb-geolite2 colorama
"""

import requests
import json
import csv
import sys
import os
import sqlite3
import logging
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from urllib.parse import quote
import xml.etree.ElementTree as ET
from xml.dom import minidom
import time
from collections import defaultdict
import hashlib

try:
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
    from rich.panel import Panel
    from rich import box
    from colorama import Fore, Style, init
except ImportError:
    print("Installing required libraries...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "rich", "colorama"])
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
    from rich.panel import Panel
    from rich import box
    from colorama import Fore, Style, init

init(autoreset=True)
console = Console()

# ─── Configuration ──────────────────────────────────────────────────────────
CACHE_DIR = Path.home() / ".iplist_cache"
CACHE_DIR.mkdir(exist_ok=True)
DB_PATH = CACHE_DIR / "ips.db"
JSON_CACHE = CACHE_DIR / "ip_cache.json"
CACHE_EXPIRY = timedelta(days=30)  # Cache expiry time

# Multiple IP geolocation API providers
IP_API_PROVIDERS = [
    {
        "name": "ipapi.co",
        "url": "https://ipapi.co/{ip}/json/",
        "parser": "parse_ipapi_co",
        "free": True,
        "rate_limit": 1000,
    },
    {
        "name": "ip-api.com",
        "url": "http://ip-api.com/json/{ip}",
        "parser": "parse_ip_api_com",
        "free": True,
        "rate_limit": 45,
    },
    {
        "name": "ipinfo.io",
        "url": "https://ipinfo.io/{ip}/json",
        "parser": "parse_ipinfo_io",
        "free": True,
        "rate_limit": 50000,
    },
    {
        "name": "geoip-db",
        "url": "https://geoip-db.com/json/{ip}",
        "parser": "parse_geoip_db",
        "free": True,
        "rate_limit": None,
    },
]

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(CACHE_DIR / "iplist.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


# ─── Database Management ────────────────────────────────────────────────────
class IPDatabase:
    """SQLite database for caching IP lookups."""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ip_data (
                    id INTEGER PRIMARY KEY,
                    ip TEXT UNIQUE NOT NULL,
                    country TEXT,
                    city TEXT,
                    region TEXT,
                    latitude REAL,
                    longitude REAL,
                    isp TEXT,
                    org TEXT,
                    timezone TEXT,
                    is_vpn BOOLEAN,
                    is_proxy BOOLEAN,
                    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    raw_data TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_country ON ip_data(country)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_city ON ip_data(city)
            """)
            conn.commit()

    def get(self, ip: str) -> Optional[Dict]:
        """Retrieve IP data from cache."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM ip_data WHERE ip = ? AND cached_at > datetime('now', '-30 days')",
                (ip,),
            )
            row = cursor.fetchone()
            if row:
                data = dict(row)
                data["raw_data"] = json.loads(data["raw_data"])
                return data
        return None

    def insert(self, ip: str, data: Dict):
        """Cache IP lookup data."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO ip_data 
                (ip, country, city, region, latitude, longitude, isp, org, timezone, is_vpn, is_proxy, raw_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ip,
                    data.get("country"),
                    data.get("city"),
                    data.get("region"),
                    data.get("latitude"),
                    data.get("longitude"),
                    data.get("isp"),
                    data.get("org"),
                    data.get("timezone"),
                    data.get("is_vpn", False),
                    data.get("is_proxy", False),
                    json.dumps(data),
                ),
            )
            conn.commit()

    def get_by_country(self, country: str) -> List[Dict]:
        """Get all cached IPs from a country."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM ip_data WHERE country = ? ORDER BY cached_at DESC",
                (country,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_by_city(self, city: str) -> List[Dict]:
        """Get all cached IPs from a city."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM ip_data WHERE city = ? ORDER BY cached_at DESC",
                (city,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_all(self) -> List[Dict]:
        """Get all cached IPs."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM ip_data ORDER BY cached_at DESC")
            return [dict(row) for row in cursor.fetchall()]

    def get_stats(self) -> Dict:
        """Get cache statistics."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) as total FROM ip_data")
            total = cursor.fetchone()[0]
            
            cursor = conn.execute(
                "SELECT country, COUNT(*) as count FROM ip_data GROUP BY country ORDER BY count DESC LIMIT 10"
            )
            top_countries = [(row[0], row[1]) for row in cursor.fetchall()]
            
            return {"total_ips": total, "top_countries": top_countries}


# ─── IP Geolocation API Handlers ────────────────────────────────────────────
class IPGeolocation:
    """Handle IP geolocation lookups from multiple providers."""

    def __init__(self):
        self.db = IPDatabase()
        self.session = requests.Session()
        self.session.timeout = 10

    def parse_ipapi_co(self, data: Dict) -> Dict:
        """Parse ipapi.co response."""
        return {
            "ip": data.get("ip"),
            "country": data.get("country_name"),
            "country_code": data.get("country_code"),
            "city": data.get("city"),
            "region": data.get("region"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "isp": data.get("org"),
            "timezone": data.get("timezone"),
            "is_vpn": data.get("is_vpn", False),
            "is_proxy": data.get("is_proxy", False),
        }

    def parse_ip_api_com(self, data: Dict) -> Dict:
        """Parse ip-api.com response."""
        return {
            "ip": data.get("query"),
            "country": data.get("country"),
            "country_code": data.get("countryCode"),
            "city": data.get("city"),
            "region": data.get("regionName"),
            "latitude": data.get("lat"),
            "longitude": data.get("lon"),
            "isp": data.get("isp"),
            "org": data.get("org"),
            "timezone": data.get("timezone"),
        }

    def parse_ipinfo_io(self, data: Dict) -> Dict:
        """Parse ipinfo.io response."""
        loc_parts = data.get("loc", "").split(",")
        return {
            "ip": data.get("ip"),
            "country": data.get("country"),
            "city": data.get("city"),
            "region": data.get("region"),
            "latitude": float(loc_parts[0]) if len(loc_parts) > 0 else None,
            "longitude": float(loc_parts[1]) if len(loc_parts) > 1 else None,
            "isp": data.get("org"),
            "timezone": data.get("timezone"),
        }

    def parse_geoip_db(self, data: Dict) -> Dict:
        """Parse geoip-db response."""
        return {
            "ip": data.get("query"),
            "country": data.get("country_name"),
            "country_code": data.get("country_code"),
            "city": data.get("city"),
            "region": data.get("state"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "timezone": data.get("timezone"),
        }

    def lookup(self, ip: str, force_refresh: bool = False) -> Optional[Dict]:
        """Lookup IP geolocation with fallback providers."""
        # Check cache first
        if not force_refresh:
            cached = self.db.get(ip)
            if cached:
                logger.info(f"Cache hit for {ip}")
                return cached

        # Try multiple providers
        for provider in IP_API_PROVIDERS:
            try:
                logger.info(f"Querying {provider['name']} for {ip}")
                url = provider["url"].format(ip=ip)
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                # Parse based on provider
                parser_name = provider["parser"]
                parser = getattr(self, parser_name)
                parsed = parser(data)
                parsed["provider"] = provider["name"]
                
                # Cache the result
                self.db.insert(ip, parsed)
                return parsed
                
            except Exception as e:
                logger.warning(f"Failed to query {provider['name']}: {str(e)}")
                continue

        logger.error(f"Failed to lookup {ip} from all providers")
        return None

    def lookup_batch(self, ips: List[str], delay: float = 0.5) -> List[Dict]:
        """Lookup multiple IPs with delay to avoid rate limiting."""
        results = []
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Looking up IPs...", total=len(ips))
            
            for ip in ips:
                result = self.lookup(ip)
                if result:
                    results.append(result)
                progress.update(task, advance=1)
                time.sleep(delay)
        
        return results


# ─── Export Handlers ────────────────────────────────────────────────────────
class ExportHandler:
    """Export IP data to various formats."""

    @staticmethod
    def to_json(data: List[Dict], output_path: Path) -> None:
        """Export to JSON format."""
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Exported to {output_path}")

    @staticmethod
    def to_csv(data: List[Dict], output_path: Path) -> None:
        """Export to CSV format."""
        if not data:
            return
        
        fieldnames = set()
        for item in data:
            fieldnames.update(item.keys())
        fieldnames = sorted(list(fieldnames))
        
        with open(output_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"Exported to {output_path}")

    @staticmethod
    def to_xml(data: List[Dict], output_path: Path) -> None:
        """Export to XML format."""
        root = ET.Element("ips")
        
        for item in data:
            ip_elem = ET.SubElement(root, "ip")
            for key, value in item.items():
                elem = ET.SubElement(ip_elem, key)
                elem.text = str(value)
        
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
        with open(output_path, "w") as f:
            f.write(xml_str)
        logger.info(f"Exported to {output_path}")


# ─── Dashboard & Visualization ──────────────────────────────────────────────
class Dashboard:
    """Rich terminal dashboard for displaying IP data."""

    @staticmethod
    def show_single(data: Dict) -> None:
        """Display single IP information."""
        grid = Table.grid(padding=(0, 2))
        grid.add_column(justify="right", style="bold cyan", no_wrap=True)
        grid.add_column(justify="left")

        grid.add_row("🔍  IP Address", f"[bold white]{data.get('ip')}[/]")
        grid.add_row("🌍  Country", f"[green]{data.get('country')}[/] ({data.get('country_code')})")
        grid.add_row("🏙  City", f"[yellow]{data.get('city')}[/]")
        grid.add_row("📍  Region", f"[blue]{data.get('region')}[/]")
        grid.add_row("📊  Coordinates", f"[magenta]{data.get('latitude')}, {data.get('longitude')}[/]")
        grid.add_row("🏢  ISP/Org", f"[white]{data.get('isp')} / {data.get('org')}[/]")
        grid.add_row("⏰  Timezone", f"[cyan]{data.get('timezone')}[/]")
        
        if data.get("is_vpn"):
            grid.add_row("🔐  VPN", "[red]Yes - VPN Detected[/]")
        if data.get("is_proxy"):
            grid.add_row("🔐  Proxy", "[red]Yes - Proxy Detected[/]")
        
        grid.add_row("🔧  Provider", f"[dim]{data.get('provider')}[/]")

        panel = Panel(
            grid,
            title="[bold cyan]IP Geolocation Details[/]",
            border_style="cyan",
            box=box.ROUNDED,
        )
        console.print(panel)

    @staticmethod
    def show_table(data: List[Dict]) -> None:
        """Display multiple IPs in table format."""
        table = Table(title="IP Geolocation Results", box=box.ROUNDED, border_style="cyan")
        
        table.add_column("IP", style="bold white")
        table.add_column("Country", style="green")
        table.add_column("City", style="yellow")
        table.add_column("Region", style="blue")
        table.add_column("ISP", style="cyan")
        table.add_column("Coordinates", style="magenta")

        for item in data:
            coords = f"{item.get('latitude')}, {item.get('longitude')}" if item.get('latitude') else "N/A"
            table.add_row(
                item.get("ip", "N/A"),
                item.get("country", "N/A"),
                item.get("city", "N/A"),
                item.get("region", "N/A"),
                item.get("isp", "N/A"),
                coords,
            )
        
        console.print(table)

    @staticmethod
    def show_stats(stats: Dict) -> None:
        """Display database statistics."""
        table = Table(title="📊 Cache Statistics", box=box.ROUNDED, border_style="green")
        
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="bold white")
        
        table.add_row("Total IPs Cached", str(stats["total_ips"]))
        table.add_row("Top Countries", "")
        
        for country, count in stats["top_countries"]:
            table.add_row(f"  → {country}", str(count))
        
        console.print(table)


# ─── CLI ─────────────────────────────────────────────────────────────────────
def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Advanced IP Geolocation & Location Tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python iplist.py 8.8.8.8
  python iplist.py 8.8.8.8 1.1.1.1 --export results.json
  python iplist.py --file ips.txt --export output.csv --format csv
  python iplist.py --country "United States" --export us_ips.json
  python iplist.py --stats
  python iplist.py --city "New York" --export ny_ips.json
        """,
    )

    parser.add_argument("ips", nargs="*", help="IP address(es) to lookup")
    parser.add_argument("--file", "-f", help="File containing IPs (one per line)")
    parser.add_argument("--export", "-e", help="Export results to file")
    parser.add_argument("--format", choices=["json", "csv", "xml"], default="json", help="Export format (default: json)")
    parser.add_argument("--country", help="Filter cached IPs by country")
    parser.add_argument("--city", help="Filter cached IPs by city")
    parser.add_argument("--stats", action="store_true", help="Show cache statistics")
    parser.add_argument("--clear-cache", action="store_true", help="Clear all cached data")
    parser.add_argument("--refresh", action="store_true", help="Force refresh all lookups")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between API requests (default: 0.5s)")

    args = parser.parse_args()

    geo = IPGeolocation()

    # Show stats
    if args.stats:
        stats = geo.db.get_stats()
        Dashboard.show_stats(stats)
        return

    # Clear cache
    if args.clear_cache:
        os.remove(geo.db.db_path)
        console.print("[green]✅ Cache cleared[/]")
        return

    # Filter by country
    if args.country:
        results = geo.db.get_by_country(args.country)
        if results:
            Dashboard.show_table(results)
            if args.export:
                handler = ExportHandler()
                output_path = Path(args.export)
                getattr(handler, f"to_{args.format}")(results, output_path)
        else:
            console.print(f"[yellow]No IPs found for country: {args.country}[/]")
        return

    # Filter by city
    if args.city:
        results = geo.db.get_by_city(args.city)
        if results:
            Dashboard.show_table(results)
            if args.export:
                handler = ExportHandler()
                output_path = Path(args.export)
                getattr(handler, f"to_{args.format}")(results, output_path)
        else:
            console.print(f"[yellow]No IPs found for city: {args.city}[/]")
        return

    # Collect IPs to lookup
    ips_to_lookup = list(args.ips) if args.ips else []

    if args.file:
        try:
            with open(args.file, "r") as f:
                ips_to_lookup.extend([line.strip() for line in f if line.strip()])
        except FileNotFoundError:
            console.print(f"[red]File not found: {args.file}[/]")
            sys.exit(1)

    if not ips_to_lookup:
        parser.print_help()
        return

    # Lookup IPs
    console.print(f"\n[cyan]🔍 Preparing to lookup {len(ips_to_lookup)} IP(s)[/]\n")
    
    results = geo.lookup_batch(ips_to_lookup, delay=args.delay)

    # Display results
    if len(results) == 1:
        Dashboard.show_single(results[0])
    else:
        Dashboard.show_table(results)

    # Export if requested
    if args.export and results:
        handler = ExportHandler()
        output_path = Path(args.export)
        extension = output_path.suffix.lstrip(".")
        if not extension:
            output_path = output_path.with_suffix(f".{args.format}")
        
        getattr(handler, f"to_{args.format}")(results, output_path)
        console.print(f"\n[green]✅ Results exported to {output_path}[/]\n")

    console.print(f"\n[bold green]✅ Lookup complete! Retrieved {len(results)}/{len(ips_to_lookup)} IPs[/]\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]⚠  Stopped by user.[/]")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        console.print(f"\n[red]❌ Error: {str(e)}[/]\n")
        sys.exit(1)
