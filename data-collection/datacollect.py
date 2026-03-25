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
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime


# ─────────────────────────────────────────────
#  CONFIG  (edit these or pass via CLI)
# ─────────────────────────────────────────────
GOOGLE_MAPS_API_KEY = ""   # Leave blank to use free scraping mode
OUTPUT_DIR          = "collected_data"
MAX_RESULTS         = 60   # max businesses per search (Google Places max = 60)


# ─────────────────────────────────────────────
#  GOOGLE PLACES API MODE  (best quality)
# ─────────────────────────────────────────────
class GooglePlacesCollector:
    BASE_URL = "https://maps.googleapis.com/maps/api/place"

    def __init__(self, api_key):
        self.api_key = api_key

    def search(self, query, location=None, max_results=60):
        """Search for businesses and return list of place_ids."""
        results, next_page = [], None
        params = {
            "query": f"{query} {location}" if location else query,
            "key": self.api_key,
        }
        while len(results) < max_results:
            if next_page:
                time.sleep(2)          # Google requires delay before next_page_token
                params = {"pagetoken": next_page, "key": self.api_key}
            r = requests.get(f"{self.BASE_URL}/textsearch/json", params=params, timeout=15)
            data = r.json()
            results.extend(data.get("results", []))
            next_page = data.get("next_page_token")
            if not next_page or len(results) >= max_results:
                break
        return results[:max_results]

    def get_details(self, place_id):
        """Fetch full details for a place."""
        fields = (
            "name,formatted_address,formatted_phone_number,international_phone_number,"
            "website,rating,user_ratings_total,opening_hours,business_status,"
            "types,url,vicinity,email"
        )
        params = {"place_id": place_id, "fields": fields, "key": self.api_key}
        r = requests.get(f"{self.BASE_URL}/details/json", params=params, timeout=15)
        return r.json().get("result", {})

    def collect(self, query, location, max_results=60):
        """Full collection pipeline."""
        print(f"\n🔍  Searching: '{query}' in '{location}' ...")
        search_results = self.search(query, location, max_results)
        print(f"   Found {len(search_results)} results. Fetching details...")
        records = []
        for i, place in enumerate(search_results, 1):
            pid = place.get("place_id")
            if not pid:
                continue
            details = self.get_details(pid)
            record = self._extract(details, query, location)
            records.append(record)
            print(f"   [{i}/{len(search_results)}] {record['Name']}")
            time.sleep(0.1)
        return records

    @staticmethod
    def _extract(d, query, location):
        hours = ""
        if "opening_hours" in d:
            periods = d["opening_hours"].get("weekday_text", [])
            hours = " | ".join(periods)
        return {
            "Name":             d.get("name", ""),
            "Category":         query,
            "Location":         location,
            "Address":          d.get("formatted_address", ""),
            "Phone":            d.get("formatted_phone_number", ""),
            "Intl Phone":       d.get("international_phone_number", ""),
            "Email":            d.get("email", ""),
            "Website":          d.get("website", ""),
            "Rating":           d.get("rating", ""),
            "Total Reviews":    d.get("user_ratings_total", ""),
            "Business Status":  d.get("business_status", ""),
            "Types":            ", ".join(d.get("types", [])),
            "Google Maps URL":  d.get("url", ""),
            "Opening Hours":    hours,
            "Collected On":     datetime.now().strftime("%Y-%m-%d %H:%M"),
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

    def collect(self, query, location, max_results=60):
        print(f"\n🔍  [Free Mode] Searching: '{query}' in '{location}' ...")
        # Step 1 – geocode the location string → lat/lon bounding box
        bbox = self._geocode(location)
        if not bbox:
            print(f"   ❌  Could not geocode '{location}'. Try a more specific city name.")
            return []
        # Step 2 – map query to OSM tags
        tag_filter = self._query_to_osm_tags(query)
        # Step 3 – Overpass query
        records = self._overpass_search(tag_filter, bbox, query, location, max_results)
        print(f"   ✅  Collected {len(records)} records.")
        return records

    def _geocode(self, location):
        """Return (south, west, north, east) bounding box via Nominatim."""
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": location, "format": "json", "limit": 1}
        headers = {"User-Agent": "BusinessDataCollector/1.0 (opensource)"}
        try:
            r = requests.get(url, params=params, headers=headers, timeout=10)
            data = r.json()
            if data:
                bb = data[0]["boundingbox"]   # [south, north, west, east]
                return bb[0], bb[2], bb[1], bb[3]   # S W N E
        except Exception as e:
            print(f"   Geocoding error: {e}")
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
            "salon":       'node["shop"="hairdresser"]',
            "bakery":      'node["shop"="bakery"]',
            "supermarket": 'node["shop"="supermarket"]',
            "shop":        'node["shop"]',
            "store":       'node["shop"]',
            "clinic":      'node["amenity"="clinic"]',
            "lawyer":      'node["office"="lawyer"]',
            "real estate": 'node["office"="estate_agent"]',
        }
        for key, tag in mapping.items():
            if key in q:
                return tag
        # default – search by name keyword
        return f'node["name"~"{query}",i]'

    def _overpass_search(self, tag_filter, bbox, query, location, max_results):
        s, w, n, e = bbox
        overpass_query = f"""
        [out:json][timeout:60];
        (
          {tag_filter}({s},{w},{n},{e});
          way{tag_filter.replace('node','')}({s},{w},{n},{e});
        );
        out center tags {max_results};
        """
        headers = {"User-Agent": "BusinessDataCollector/1.0"}
        try:
            r = requests.post(self.OVERPASS_URL, data={"data": overpass_query},
                              headers=headers, timeout=60)
            elements = r.json().get("elements", [])
        except Exception as e:
            print(f"   Overpass API error: {e}")
            return []

        records = []
        for el in elements:
            tags = el.get("tags", {})
            name = tags.get("name") or tags.get("brand") or tags.get("operator", "")
            if not name:
                continue
            lat = el.get("lat") or el.get("center", {}).get("lat", "")
            lon = el.get("lon") or el.get("center", {}).get("lon", "")
            records.append({
                "Name":            name,
                "Category":        query,
                "Location":        location,
                "Address":         self._build_address(tags),
                "Phone":           tags.get("phone", tags.get("contact:phone", "")),
                "Intl Phone":      tags.get("contact:phone", ""),
                "Email":           tags.get("email", tags.get("contact:email", "")),
                "Website":         tags.get("website", tags.get("contact:website", "")),
                "Rating":          "",
                "Total Reviews":   "",
                "Business Status": "OPERATIONAL",
                "Types":           tags.get("amenity", tags.get("shop", tags.get("tourism", ""))),
                "Google Maps URL": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}",
                "Opening Hours":   tags.get("opening_hours", ""),
                "Collected On":    datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
        return records[:max_results]

    @staticmethod
    def _build_address(tags):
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
    print("=" * 60)
    print("  📍  Business Data Collector  –  Google Maps Scraper")
    print("=" * 60)

    api_key = GOOGLE_MAPS_API_KEY.strip()
    if not api_key:
        print("\n⚠️   No API key set. Running in FREE mode (OpenStreetMap).")
        print("    For richer data (emails, ratings), add your Google Maps")
        print("    API key to the GOOGLE_MAPS_API_KEY variable at the top.")
    else:
        print("\n✅  Google Places API key detected.")

    print()
    queries_raw  = input("🔎  Business type (e.g. coffee shop, restaurant, gym): ").strip()
    location_raw = input("📍  City / Area (e.g. Lahore, Karachi DHA, Islamabad F-7): ").strip()
    max_r_input  = input(f"🔢  Max results per query [{MAX_RESULTS}]: ").strip()
    out_fmt      = input("💾  Output format  [1=Both  2=XLSX only  3=CSV only]: ").strip() or "1"

    queries   = [q.strip() for q in queries_raw.split(",") if q.strip()]
    locations = [l.strip() for l in location_raw.split(",") if l.strip()]
    max_r     = int(max_r_input) if max_r_input.isdigit() else MAX_RESULTS

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_records = []
    collector   = GooglePlacesCollector(api_key) if api_key else FreeMapsScraper()

    for query in queries:
        for location in locations:
            records = collector.collect(query, location, max_r)
            all_records.extend(records)

    if not all_records:
        print("\n⚠️   No data collected. Try a different query or location.")
        return

    print(f"\n✅  Total records collected: {len(all_records)}")

    # Build file name
    slug = re.sub(r"[^\w]", "_", f"{queries_raw}_{location_raw}")[:50]
    ts   = datetime.now().strftime("%Y%m%d_%H%M")
    base = os.path.join(OUTPUT_DIR, f"{slug}_{ts}")

    if out_fmt in ("1", "3"):
        save_csv(all_records, base + ".csv")
    if out_fmt in ("1", "2"):
        save_xlsx(all_records, base + ".xlsx")

    print(f"\n🎉  Done! Files saved to: ./{OUTPUT_DIR}/")


# ─────────────────────────────────────────────
#  CLI  flags  (optional – for automation)
# ─────────────────────────────────────────────
def cli_mode():
    parser = argparse.ArgumentParser(
        description="Collect business contact data from Google Maps / OpenStreetMap"
    )
    parser.add_argument("-q", "--query",    required=True, help="Business type, e.g. 'coffee shop'")
    parser.add_argument("-l", "--location", required=True, help="City/area, e.g. 'Lahore'")
    parser.add_argument("-n", "--max",      type=int, default=MAX_RESULTS, help="Max results")
    parser.add_argument("-k", "--apikey",   default="",  help="Google Maps API key")
    parser.add_argument("-f", "--format",   choices=["csv","xlsx","both"], default="both")
    args = parser.parse_args()

    api_key   = args.apikey or GOOGLE_MAPS_API_KEY
    collector = GooglePlacesCollector(api_key) if api_key else FreeMapsScraper()
    records   = collector.collect(args.query, args.location, args.max)

    if not records:
        print("No data collected.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    slug = re.sub(r"[^\w]", "_", f"{args.query}_{args.location}")[:50]
    ts   = datetime.now().strftime("%Y%m%d_%H%M")
    base = os.path.join(OUTPUT_DIR, f"{slug}_{ts}")

    if args.format in ("csv", "both"):
        save_csv(records, base + ".csv")
    if args.format in ("xlsx", "both"):
        save_xlsx(records, base + ".xlsx")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        cli_mode()
    else:
        interactive_mode()