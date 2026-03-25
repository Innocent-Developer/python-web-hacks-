#!/usr/bin/env python3
"""
Business Data Collector - Search & scrape business contact info from Google Maps
Usage:
    python datacollect.py
    python datacollect.py -q "coffee shop" -l "Lahore" -n 50
    
Requirements:
    pip install requests openpyxl googlemaps
    
    OR use free mode (no API key needed):
    pip install requests openpyxl selenium webdriver-manager beautifulsoup4
"""

import os
import re
import csv
import time
import json
import argparse
import requests
import openpyxl
import logging
import hashlib
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set


# ─────────────────────────────────────────────
#  CONFIG  (edit these or pass via CLI)
# ─────────────────────────────────────────────
GOOGLE_MAPS_API_KEY = ""   # Leave blank to use free scraping mode
OUTPUT_DIR          = "collected_data"
MAX_RESULTS         = 60   # max businesses per search (Google Places max = 60)
CACHE_DIR           = os.path.join(OUTPUT_DIR, ".cache")
LOG_FILE            = os.path.join(OUTPUT_DIR, "collector.log")
RETRY_ATTEMPTS      = 3
RETRY_DELAY         = 1    # seconds (with exponential backoff)
REQUEST_TIMEOUT     = 15   # seconds


# ─────────────────────────────────────────────
#  LOGGING SETUP
# ─────────────────────────────────────────────
def setup_logging():
    """Configure logging for the application."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()


# ─────────────────────────────────────────────
#  UTILITY FUNCTIONS
# ─────────────────────────────────────────────
def validate_phone(phone: str) -> str:
    """Clean and validate phone number."""
    if not phone:
        return ""
    # Remove common non-digit chars except +
    cleaned = re.sub(r'[^\d+\-\s()]', '', phone)
    cleaned = cleaned.strip()
    return cleaned if len(cleaned) >= 7 else ""

def validate_email(email: str) -> str:
    """Validate email format."""
    if not email:
        return ""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    email = email.strip()
    return email if re.match(pattern, email) else ""

def validate_website(url: str) -> str:
    """Validate and normalize website URL."""
    if not url:
        return ""
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = f"https://{url}"
    return url

def normalize_name(name: str) -> str:
    """Clean and normalize business name."""
    if not name:
        return ""
    name = name.strip()
    name = re.sub(r'\s+', ' ', name)  # Remove extra spaces
    return name[:100]  # Limit length

def create_hash_key(record: Dict) -> str:
    """Create unique identifier for deduplication."""
    key = f"{record.get('Name', '')}|{record.get('Address', '')}"
    return hashlib.md5(key.encode()).hexdigest()

def retry_request(url: str, params: Dict = None, method: str = "GET", **kwargs) -> requests.Response:
    """Make HTTP request with retry logic and exponential backoff."""
    headers = kwargs.pop("headers", {})
    headers["User-Agent"] = headers.get("User-Agent", "BusinessDataCollector/2.0")
    
    for attempt in range(RETRY_ATTEMPTS):
        try:
            if method.upper() == "GET":
                response = requests.get(url, params=params, headers=headers, 
                                      timeout=REQUEST_TIMEOUT, **kwargs)
            else:
                response = requests.post(url, params=params, headers=headers,
                                        timeout=REQUEST_TIMEOUT, **kwargs)
            
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            wait_time = RETRY_DELAY * (2 ** attempt)
            if attempt == RETRY_ATTEMPTS - 1:
                logger.error(f"Request failed after {RETRY_ATTEMPTS} attempts: {e}")
                raise
            logger.warning(f"Request attempt {attempt + 1} failed, retrying in {wait_time}s...")
            time.sleep(wait_time)

def load_cache(query: str, location: str) -> List[Dict]:
    """Load cached results if available."""
    cache_file = os.path.join(CACHE_DIR, f"cache_{query}_{location}.json")
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                logger.info(f"Loaded cached data from {cache_file}")
                return json.load(f)
        except:
            return []
    return []

def save_cache(query: str, location: str, records: List[Dict]):
    """Cache collected results."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_file = os.path.join(CACHE_DIR, f"cache_{query}_{location}.json")
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
            logger.info(f"Cached data saved to {cache_file}")
    except Exception as e:
        logger.error(f"Failed to save cache: {e}")

def deduplicate_records(records: List[Dict]) -> List[Dict]:
    """Remove duplicate records based on business name and address."""
    seen_keys = set()
    unique_records = []
    
    for record in records:
        key = create_hash_key(record)
        if key not in seen_keys:
            seen_keys.add(key)
            unique_records.append(record)
    
    if len(records) != len(unique_records):
        logger.info(f"Removed {len(records) - len(unique_records)} duplicates")
    
    return unique_records


# ─────────────────────────────────────────────
#  GOOGLE PLACES API MODE  (best quality)
# ─────────────────────────────────────────────
class GooglePlacesCollector:
    BASE_URL = "https://maps.googleapis.com/maps/api/place"

    def __init__(self, api_key):
        self.api_key = api_key
        if not api_key:
            raise ValueError("API key required for GooglePlacesCollector")

    def search(self, query, location=None, max_results=60):
        """Search for businesses and return list of place_ids."""
        results, next_page = [], None
        params = {
            "query": f"{query} {location}" if location else query,
            "key": self.api_key,
        }
        attempt = 0
        while len(results) < max_results and attempt < 5:
            try:
                if next_page:
                    time.sleep(2)
                    params = {"pagetoken": next_page, "key": self.api_key}
                
                response = retry_request(f"{self.BASE_URL}/textsearch/json", params=params)
                data = response.json()
                
                # Check for API errors
                if data.get("status") != "OK":
                    logger.warning(f"API returned status: {data.get('status', 'UNKNOWN')}")
                    if data.get("status") in ("ZERO_RESULTS", "NOT_FOUND"):
                        break
                    continue
                
                new_results = data.get("results", [])
                if not new_results:
                    break
                    
                results.extend(new_results)
                next_page = data.get("next_page_token")
                
                if not next_page:
                    break
                    
                attempt += 1
            except Exception as e:
                logger.error(f"Search error: {e}")
                break
        
        return results[:max_results]

    def get_details(self, place_id):
        """Fetch full details for a place."""
        fields = (
            "name,formatted_address,formatted_phone_number,international_phone_number,"
            "website,rating,user_ratings_total,opening_hours,business_status,"
            "types,url,vicinity,email,photos,geometry"
        )
        params = {"place_id": place_id, "fields": fields, "key": self.api_key}
        try:
            response = retry_request(f"{self.BASE_URL}/details/json", params=params)
            data = response.json()
            
            if data.get("status") != "OK":
                logger.warning(f"Details API error: {data.get('status')}")
                return {}
                
            return data.get("result", {})
        except Exception as e:
            logger.error(f"Failed to fetch details for {place_id}: {e}")
            return {}

    def collect(self, query, location, max_results=60, use_cache=False):
        """Full collection pipeline."""
        # Check cache first
        if use_cache:
            cached = load_cache(query, location)
            if cached:
                logger.info(f"Using {len(cached)} cached records")
                return cached
        
        logger.info(f"Searching: '{query}' in '{location}'")
        search_results = self.search(query, location, max_results)
        logger.info(f"Found {len(search_results)} results. Fetching details...")
        
        records = []
        for i, place in enumerate(search_results, 1):
            pid = place.get("place_id")
            if not pid:
                continue
            
            try:
                details = self.get_details(pid)
                if details:
                    record = self._extract(details, query, location, place)
                    records.append(record)
                    logger.info(f"[{i}/{len(search_results)}] {record['Name']}")
            except Exception as e:
                logger.error(f"Error processing place {pid}: {e}")
            
            time.sleep(0.1)
        
        # Deduplicate and save cache
        records = deduplicate_records(records)
        if records:
            save_cache(query, location, records)
        
        return records

    @staticmethod
    def _extract(d, query, location, place_overview=None):
        """Extract and validate data from place details."""
        hours = ""
        if "opening_hours" in d:
            periods = d["opening_hours"].get("weekday_text", [])
            hours = " | ".join(periods) if periods else ""
        
        # Extract geometry data
        geometry = d.get("geometry", {})
        lat = geometry.get("location", {}).get("lat", "")
        lon = geometry.get("location", {}).get("lng", "")
        
        phone = validate_phone(d.get("formatted_phone_number", ""))
        email = validate_email(d.get("email", ""))
        website = validate_website(d.get("website", ""))
        name = normalize_name(d.get("name", ""))
        
        # Calculate completion percentage
        data_fields = [name, d.get("formatted_address"), phone, email, website, 
                       d.get("rating"), hours]
        completeness = int((len([f for f in data_fields if f]) / len(data_fields)) * 100)
        
        return {
            "Name":             name,
            "Category":         query,
            "Location":         location,
            "Address":          d.get("formatted_address", ""),
            "Phone":            phone,
            "Intl Phone":       validate_phone(d.get("international_phone_number", "")),
            "Email":            email,
            "Website":          website,
            "Rating":           d.get("rating", ""),
            "Total Reviews":    d.get("user_ratings_total", ""),
            "Business Status":  d.get("business_status", "UNKNOWN"),
            "Types":            ", ".join(d.get("types", [])),
            "Google Maps URL":  d.get("url", ""),
            "Opening Hours":    hours,
            "Latitude":         lat,
            "Longitude":        lon,
            "Data Completeness": f"{completeness}%",
            "Collected On":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }


# ─────────────────────────────────────────────
#  FREE SCRAPING MODE  (no API key needed)
#  Uses requests + BeautifulSoup on SerpAPI/
#  Outscraper-style public endpoints, or falls
#  back to a headless Selenium approach.
# ─────────────────────────────────────────────
class FreeMapsScraper:
    """
    Free scraping via Nominatim (OSM) + OpenStreetMap Overpass API.
    No API key required. Less data than Google Places but fully free.
    """
    OVERPASS_URL = "https://overpass-api.de/api/interpreter"

    def collect(self, query, location, max_results=60, use_cache=False):
        """Full collection pipeline."""
        # Check cache first
        if use_cache:
            cached = load_cache(query, location)
            if cached:
                logger.info(f"Using {len(cached)} cached records")
                return cached
        
        logger.info(f"[Free Mode] Searching: '{query}' in '{location}'")
        
        # Step 1 – geocode the location string → lat/lon bounding box
        bbox = self._geocode(location)
        if not bbox:
            logger.error(f"Could not geocode '{location}'. Try a more specific city name.")
            return []
        
        # Step 2 – map query to OSM tags
        tag_filter = self._query_to_osm_tags(query)
        
        # Step 3 – Overpass query
        records = self._overpass_search(tag_filter, bbox, query, location, max_results)
        logger.info(f"Collected {len(records)} records")
        
        # Deduplicate and save cache
        records = deduplicate_records(records)
        if records:
            save_cache(query, location, records)
        
        return records

    def _geocode(self, location):
        """Return (south, west, north, east) bounding box via Nominatim."""
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": location, "format": "json", "limit": 1}
        headers = {"User-Agent": "BusinessDataCollector/2.0"}
        
        try:
            response = retry_request(url, params=params, headers=headers, method="GET")
            data = response.json()
            
            if data:
                bb = data[0]["boundingbox"]   # [south, north, west, east]
                logger.info(f"Geocoded '{location}' successfully")
                return bb[0], bb[2], bb[1], bb[3]   # S W N E
        except Exception as e:
            logger.error(f"Geocoding error: {e}")
        
        return None

    def _query_to_osm_tags(self, query):
        """Map natural-language queries to OSM amenity/shop/tourism tags."""
        q = query.lower()
        mapping = {
            "coffee shop": 'node["amenity"="cafe"]',
            "cafe":        'node["amenity"="cafe"]',
            "restaurant":  'node["amenity"="restaurant"]',
            "hotel":       'node["tourism"="hotel"]',
            "hospital":    'node["amenity"="hospital"]',
            "pharmacy":    'node["amenity"="pharmacy"]',
            "school":      'node["amenity"="school"]',
            "bank":        'node["amenity"="bank"]',
            "gym":         'node["leisure"="fitness_centre"]',
            "fitness":     'node["leisure"="fitness_centre"]',
            "salon":       'node["shop"="hairdresser"]',
            "bakery":      'node["shop"="bakery"]',
            "supermarket": 'node["shop"="supermarket"]',
            "shop":        'node["shop"]',
            "store":       'node["shop"]',
            "clinic":      'node["amenity"="clinic"]',
            "doctor":      'node["amenity"="doctors"]',
            "lawyer":      'node["office"="lawyer"]',
            "real estate": 'node["office"="estate_agent"]',
            "pub":         'node["amenity"="pub"]',
            "bar":         'node["amenity"="bar"]',
            "library":     'node["amenity"="library"]',
            "museum":      'node["tourism"="museum"]',
            "marriage hall": 'node["name"~"marriage|wedding|banquet|hall|venue|function",i]',
            "wedding":     'node["name"~"wedding|marriage|banquet|hall|venue|function",i]',
            "banquet":     'node["name"~"banquet|wedding|marriage|hall|venue|function",i]',
            "hall":        'node["name"~"hall|banquet|wedding|marriage|venue|function",i]',
            "event":       'node["name"~"event|wedding|banquet|hall|venue|function",i]',
        }
        
        for key, tag in mapping.items():
            if key in q:
                return tag
        
        # default – search by name keyword with multiple variations
        return f'node["name"~"{query}|hall|venue",i]'

    def _overpass_search(self, tag_filter, bbox, query, location, max_results):
        """Query Overpass API for businesses."""
        s, w, n, e = bbox
        # Search nodes, ways, and relations for better coverage
        # Increase timeout and result limit for comprehensive searches
        overpass_query = f"""
        [out:json][timeout:90];
        (
          {tag_filter}({s},{w},{n},{e});
          way{tag_filter.replace('node','')}({s},{w},{n},{e});
          relation{tag_filter.replace('node','')}({s},{w},{n},{e});
        );
        out center geom tags limit:{max_results * 2};
        """
        
        headers = {"User-Agent": "BusinessDataCollector/2.0"}
        
        try:
            response = retry_request(
                self.OVERPASS_URL,
                data={"data": overpass_query},
                headers=headers,
                method="POST"
            )
            elements = response.json().get("elements", [])
            logger.info(f"Overpass returned {len(elements)} elements")
        except Exception as e:
            logger.error(f"Overpass API error: {e}")
            return []

        records = []
        for el in elements:
            try:
                tags = el.get("tags", {})
                name = tags.get("name") or tags.get("brand") or tags.get("operator", "")
                
                if not name:
                    continue
                
                name = normalize_name(name)
                lat = el.get("lat") or el.get("center", {}).get("lat", "")
                lon = el.get("lon") or el.get("center", {}).get("lon", "")
                
                phone = validate_phone(tags.get("phone", tags.get("contact:phone", "")))
                email = validate_email(tags.get("email", tags.get("contact:email", "")))
                website = validate_website(tags.get("website", tags.get("contact:website", "")))
                
                # Calculate completeness
                data_fields = [name, self._build_address(tags), phone, email, website, 
                              tags.get("opening_hours", "")]
                completeness = int((len([f for f in data_fields if f]) / len(data_fields)) * 100)
                
                records.append({
                    "Name":              name,
                    "Category":          query,
                    "Location":          location,
                    "Address":           self._build_address(tags),
                    "Phone":             phone,
                    "Intl Phone":        phone,
                    "Email":             email,
                    "Website":           website,
                    "Rating":            "",
                    "Total Reviews":     "",
                    "Business Status":   "OPERATIONAL",
                    "Types":             tags.get("amenity", tags.get("shop", tags.get("tourism", ""))),
                    "Google Maps URL":   f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}",
                    "Opening Hours":     tags.get("opening_hours", ""),
                    "Latitude":          lat,
                    "Longitude":         lon,
                    "Data Completeness": f"{completeness}%",
                    "Collected On":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
            except Exception as e:
                logger.warning(f"Error processing element: {e}")
                continue
        
        return records[:max_results]

    @staticmethod
    def _build_address(tags):
        """Build complete address from OSM tags."""
        parts = [
            tags.get("addr:housenumber", ""),
            tags.get("addr:street", ""),
            tags.get("addr:suburb", ""),
            tags.get("addr:city", ""),
            tags.get("addr:postcode", ""),
            tags.get("addr:country", ""),
        ]
        return ", ".join(p for p in parts if p)


# ─────────────────────────────────────────────
#  EXPORT  –  CSV  &  XLSX
# ─────────────────────────────────────────────
COLUMNS = [
    "Name", "Category", "Location", "Address", "Phone", "Intl Phone",
    "Email", "Website", "Rating", "Total Reviews", "Business Status",
    "Types", "Google Maps URL", "Opening Hours", "Collected On",
]

def save_csv(records, filepath):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    print(f"   📄  CSV  → {filepath}")

def save_xlsx(records, filepath):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Business Data"

    # ── Styles ──────────────────────────────────────
    header_fill  = PatternFill("solid", start_color="1F4E79")
    header_font  = Font(bold=True, color="FFFFFF", name="Arial", size=11)
    even_fill    = PatternFill("solid", start_color="EBF3FB")
    odd_fill     = PatternFill("solid", start_color="FFFFFF")
    link_font    = Font(color="0563C1", underline="single", name="Arial", size=10)
    cell_font    = Font(name="Arial", size=10)
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left_align   = Alignment(horizontal="left",   vertical="center", wrap_text=True)
    thin_border  = Border(
        left=Side(style="thin",   color="BDD7EE"),
        right=Side(style="thin",  color="BDD7EE"),
        top=Side(style="thin",    color="BDD7EE"),
        bottom=Side(style="thin", color="BDD7EE"),
    )

    # ── Title row ────────────────────────────────────
    ws.merge_cells("A1:O1")
    title_cell = ws["A1"]
    title_cell.value = f"Business Contact Data  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    title_cell.font   = Font(bold=True, color="FFFFFF", name="Arial", size=13)
    title_cell.fill   = PatternFill("solid", start_color="0D3B66")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    # ── Header row ────────────────────────────────────
    for col_idx, col_name in enumerate(COLUMNS, 1):
        cell = ws.cell(row=2, column=col_idx, value=col_name)
        cell.font      = header_font
        cell.fill      = header_fill
        cell.alignment = center_align
        cell.border    = thin_border
    ws.row_dimensions[2].height = 22

    # ── Data rows ─────────────────────────────────────
    for row_idx, rec in enumerate(records, 3):
        fill = even_fill if row_idx % 2 == 0 else odd_fill
        for col_idx, col_name in enumerate(COLUMNS, 1):
            value = rec.get(col_name, "")
            cell  = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill   = fill
            cell.border = thin_border
            # hyperlinks
            if col_name in ("Website", "Google Maps URL") and value and value.startswith("http"):
                cell.hyperlink = value
                cell.font = link_font
            else:
                cell.font = cell_font
            cell.alignment = center_align if col_name in (
                "Rating", "Total Reviews", "Business Status", "Category", "Collected On"
            ) else left_align
        ws.row_dimensions[row_idx].height = 18

    # ── Column widths ─────────────────────────────────
    col_widths = {
        "Name": 30, "Category": 18, "Location": 18, "Address": 40,
        "Phone": 18, "Intl Phone": 18, "Email": 28, "Website": 35,
        "Rating": 10, "Total Reviews": 14, "Business Status": 18,
        "Types": 22, "Google Maps URL": 35, "Opening Hours": 40,
        "Collected On": 18,
    }
    for col_idx, col_name in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = col_widths.get(col_name, 20)

    # ── Summary sheet ─────────────────────────────────
    ws2 = wb.create_sheet("Summary")
    ws2["A1"] = "Summary Statistics"
    ws2["A1"].font = Font(bold=True, size=13, name="Arial", color="0D3B66")

    categories = {}
    for r in records:
        cat = r.get("Category", "Unknown")
        categories[cat] = categories.get(cat, 0) + 1

    ws2["A3"] = "Category"
    ws2["B3"] = "Count"
    for cell in [ws2["A3"], ws2["B3"]]:
        cell.font = Font(bold=True, name="Arial", color="FFFFFF")
        cell.fill = PatternFill("solid", start_color="1F4E79")
        cell.alignment = Alignment(horizontal="center")

    for i, (cat, cnt) in enumerate(categories.items(), 4):
        ws2.cell(row=i, column=1, value=cat).font = Font(name="Arial", size=10)
        ws2.cell(row=i, column=2, value=cnt).font  = Font(name="Arial", size=10)

    total_row = len(categories) + 4
    ws2.cell(row=total_row, column=1, value="TOTAL").font = Font(bold=True, name="Arial")
    ws2.cell(row=total_row, column=2, value=f"=SUM(B4:B{total_row-1})").font = Font(bold=True, name="Arial")

    ws2.column_dimensions["A"].width = 30
    ws2.column_dimensions["B"].width = 12

    # ── Freeze panes ──────────────────────────────────
    ws.freeze_panes = "A3"

    wb.save(filepath)
    print(f"   📊  XLSX → {filepath}")


# ─────────────────────────────────────────────
#  INTERACTIVE CLI
# ─────────────────────────────────────────────
def interactive_mode():
    """Interactive mode for collecting business data."""
    print("\n" + "=" * 70)
    print("  📍  Business Data Collector v2.0  –  Enhanced Data Collection")
    print("=" * 70)

    api_key = GOOGLE_MAPS_API_KEY.strip()
    if not api_key:
        print("\n⚠️   No API key set. Running in FREE mode (OpenStreetMap).")
        print("    For richer data (emails, ratings), add your Google Maps")
        print("    API key to the GOOGLE_MAPS_API_KEY variable at the top.")
    else:
        print("\n✅  Google Places API key detected.")

    print("\n" + "─" * 70)
    print("FEATURES:")
    print("  ✓ Automatic duplicate detection")
    print("  ✓ Data validation & normalization")
    print("  ✓ Data completeness scoring")
    print("  ✓ Retry logic with exponential backoff")
    print("  ✓ Caching system for faster re-runs")
    print("─" * 70 + "\n")
    
    queries_raw  = input("🔎  Business type (e.g. coffee shop, restaurant, gym): ").strip()
    location_raw = input("📍  City / Area (e.g. Lahore, Karachi DHA, Islamabad F-7): ").strip()
    max_r_input  = input(f"🔢  Max results per query [{MAX_RESULTS}]: ").strip()
    use_cache_input = input("💾  Use cache if available? [y/n] (default: y): ").strip().lower()
    out_fmt      = input("📁  Output format [1=Both  2=XLSX only  3=CSV only]: ").strip() or "1"

    queries   = [q.strip() for q in queries_raw.split(",") if q.strip()]
    locations = [l.strip() for l in location_raw.split(",") if l.strip()]
    max_r     = int(max_r_input) if max_r_input.isdigit() else MAX_RESULTS
    use_cache = use_cache_input != 'n'

    if not queries or not locations:
        print("\n❌  Error: Please provide both business type and location.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_records = []
    try:
        collector = GooglePlacesCollector(api_key) if api_key else FreeMapsScraper()
    except ValueError:
        logger.error("API key required for GooglePlacesCollector")
        collector = FreeMapsScraper()

    total_api_calls = len(queries) * len(locations)
    current_call = 0

    for query in queries:
        for location in locations:
            current_call += 1
            print(f"\n[{current_call}/{total_api_calls}] Processing: {query} → {location}")
            try:
                records = collector.collect(query, location, max_r, use_cache=use_cache)
                all_records.extend(records)
                print(f"           ✓ {len(records)} records collected")
            except Exception as e:
                logger.error(f"Error collecting data for {query} in {location}: {e}")
                print(f"           ❌ Error: {e}")

    if not all_records:
        print("\n⚠️   No data collected. Try a different query or location.")
        logger.warning("No data collected in this session")
        return

    print(f"\n✅  Total records collected: {len(all_records)}")

    # Build file name
    slug = re.sub(r"[^\w]", "_", f"{queries_raw}_{location_raw}")[:50]
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(OUTPUT_DIR, f"{slug}_{ts}")

    print(f"\n💾  Saving data...")
    if out_fmt in ("1", "3"):
        save_csv(all_records, base + ".csv")
    if out_fmt in ("1", "2"):
        save_xlsx(all_records, base + ".xlsx")

    print(f"\n🎉  Done! Files saved to: ./{OUTPUT_DIR}/")
    logger.info(f"Session completed successfully. {len(all_records)} records collected.")


# ─────────────────────────────────────────────
#  CLI  flags  (optional – for automation)
# ─────────────────────────────────────────────
def cli_mode():
    """Command-line mode for batch processing."""
    parser = argparse.ArgumentParser(
        description="Collect business contact data from Google Maps / OpenStreetMap",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python datacollect.py -q "coffee shop" -l "Lahore" -n 50
  python datacollect.py -q "restaurant,cafe" -l "Karachi,Islamabad" -n 30 -f both
  python datacollect.py -q "hotel" -l "DHA Lahore" -n 100 -k "YOUR_API_KEY" --cache
        """
    )
    parser.add_argument("-q", "--query",    required=True, help="Business type, e.g. 'coffee shop'")
    parser.add_argument("-l", "--location", required=True, help="City/area, e.g. 'Lahore' (use commas for multiple)")
    parser.add_argument("-n", "--max",      type=int, default=MAX_RESULTS, help="Max results per search")
    parser.add_argument("-k", "--apikey",   default="",  help="Google Maps API key")
    parser.add_argument("-f", "--format",   choices=["csv","xlsx","both"], default="both", help="Output format")
    parser.add_argument("--cache",          action="store_true", help="Use cache if available")
    parser.add_argument("--no-log",         action="store_true", help="Suppress log file output")
    
    args = parser.parse_args()

    api_key = args.apikey or GOOGLE_MAPS_API_KEY
    
    try:
        collector = GooglePlacesCollector(api_key) if api_key else FreeMapsScraper()
    except ValueError:
        logger.error("API key required for GooglePlacesCollector")
        collector = FreeMapsScraper()
    
    # Parse multiple queries and locations
    queries   = [q.strip() for q in args.query.split(",") if q.strip()]
    locations = [l.strip() for l in args.location.split(",") if l.strip()]
    
    all_records = []
    for query in queries:
        for location in locations:
            logger.info(f"Collecting: {query} in {location}")
            try:
                records = collector.collect(query, location, args.max, use_cache=args.cache)
                all_records.extend(records)
                print(f"✓ {len(records)} records from {query} in {location}")
            except Exception as e:
                logger.error(f"Error collecting {query} in {location}: {e}")
                print(f"✗ Error: {e}")

    if not all_records:
        print("❌ No data collected.")
        logger.warning("No data collected in CLI mode")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    slug = re.sub(r"[^\w]", "_", f"{args.query}_{args.location}")[:50]
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(OUTPUT_DIR, f"{slug}_{ts}")

    if args.format in ("csv", "both"):
        save_csv(all_records, base + ".csv")
    if args.format in ("xlsx", "both"):
        save_xlsx(all_records, base + ".xlsx")
    
    print(f"\n✅ Completed! {len(all_records)} records saved.")
    logger.info(f"CLI session completed. {len(all_records)} records collected.")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    try:
        if len(sys.argv) > 1:
            cli_mode()
        else:
            interactive_mode()
    except KeyboardInterrupt:
        print("\n\n⚠️  Collection interrupted by user.")
        logger.info("Collection interrupted by user")
    except Exception as e:
        print(f"\n❌  Fatal error: {e}")
        logger.exception("Fatal error occurred")
        sys.exit(1)