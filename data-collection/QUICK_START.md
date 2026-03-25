# 🚀 Quick Start Guide - v2.0

## Installation

```bash
# Required packages
pip install requests openpyxl

# Optional (for free mode without API key)
pip install beautifulsoup4 selenium webdriver-manager
```

---

## 5-Minute Quick Start

### 1️⃣ Basic Run (Interactive)
```bash
python datacollect.py
```
Then answer prompts:
- Business type: `coffee shop`
- Location: `Lahore`
- Max results: `50`
- Use cache: `y`
- Output format: `1` (Both CSV & XLSX)

### 2️⃣ Command-Line Run
```bash
python datacollect.py -q "restaurant" -l "Karachi" -n 30 --cache -f both
```

### 3️⃣ Check Results
```
collected_data/
├── restaurant_Karachi_20260325_143015.csv
├── restaurant_Karachi_20260325_143015.xlsx
└── collector.log
```

---

## Common Use Cases

### 📱 Collect Coffee Shops
```bash
python datacollect.py -q "coffee shop" -l "Lahore"
```

### 🏪 Multiple Business Types
```bash
python datacollect.py \
  -q "cafe,restaurant,bakery" \
  -l "Lahore" \
  --cache
```

### 🗺️ Multiple Cities
```bash
python datacollect.py \
  -q "gym" \
  -l "Lahore,Karachi,Islamabad" \
  -n 50 \
  --cache
```

### 🔄 Re-run with Cache (Fast!)
```bash
# First run: ~30 seconds (API calls)
python datacollect.py -q "hotel" -l "DHA Lahore" -n 50

# Second run with cache: <1 second!
python datacollect.py -q "hotel" -l "DHA Lahore" -n 50 --cache
```

### 📊 Export Formats
```bash
# CSV only
python datacollect.py -q "cafe" -l "Lahore" -f csv

# XLSX only (professional formatting)
python datacollect.py -q "cafe" -l "Lahore" -f xlsx

# Both (default)
python datacollect.py -q "cafe" -l "Lahore" -f both
```

### 🔑 With API Key
```bash
python datacollect.py \
  -q "bank" \
  -l "Islamabad" \
  -k "YOUR_GOOGLE_MAPS_API_KEY" \
  -n 100
```

---

## What You Get

### ✨ CSV File
Clean, validated data:
- Phone numbers normalized
- Emails validated
- URLs with protocol
- No duplicates
- Data completeness %

### 📊 XLSX File
Professional spreadsheet:
- Business Data sheet (formatted)
- Summary sheet (statistics)
- Clickable links
- Color formatting
- Quality metrics

### 📝 Log File
Complete history:
- All operations logged
- Errors recorded
- Timestamps
- Performance metrics

---

## Features Explained

### 🔄 Auto-Retry
If connection fails:
```
Attempt 1 (fails) → Wait 1s → Attempt 2 (fails) → Wait 2s → Attempt 3 ✓
```

### 🔍 Deduplication
Automatically removes duplicate businesses:
```
Collected 52 records → Removed 2 duplicates → 50 unique records ✓
```

### 💾 Caching
Save time on re-runs:
```bash
# First run (downloads data)
python datacollect.py -q "cafe" -l "Lahore" --cache

# Second run (uses cache)
python datacollect.py -q "cafe" -l "Lahore" --cache  # <1 second!
```

### 📈 Data Completeness
Shows how complete each record is:
- 100% = All fields filled
- 75% = 3 of 4 main fields
- 50% = Half the fields

### 📍 Coordinates
Get latitude/longitude for mapping:
```
Latitude: 31.5204
Longitude: 74.3587
```

---

## CLI Reference

```bash
python datacollect.py [OPTIONS]

OPTIONS:
  -q, --query QUERY           Business type (required)
                              e.g., "coffee shop"
                              Multiple: "cafe,restaurant"

  -l, --location LOCATION     City/area (required)
                              e.g., "Lahore"
                              Multiple: "Lahore,Karachi"

  -n, --max NUM               Max results [default: 60]
                              e.g., -n 50

  -k, --apikey KEY            Google Maps API key
                              If not set, uses free mode

  -f, --format FORMAT         Output format
                              csv | xlsx | both [default: both]

  --cache                     Use cached data if available
                              First run downloads, 2nd+ uses cache

  --no-log                    Don't create log file
                              Useful for batch processing

  -h, --help                  Show help message
```

---

## Output Examples

### Terminal Output
```
======================================================================
  📍  Business Data Collector v2.0  –  Enhanced Data Collection
======================================================================

⚠️   No API key set. Running in FREE mode (OpenStreetMap).

🔎  Business type: coffee shop
📍  City / Area: Lahore
🔢  Max results [60]: 50
💾  Use cache if available? [y/n]: y
📁  Output format [1=Both  2=XLSX  3=CSV]: 1

[1/1] Processing: coffee shop → Lahore
     ✓ 48 records collected

✅  Total records collected: 48

💾  Saving data...
     📄  CSV  → collected_data/coffee_shop_Lahore_20260325_143015.csv
     📊  XLSX → collected_data/coffee_shop_Lahore_20260325_143015.xlsx

🎉  Done! Files saved to: ./collected_data/
```

### Log File Example
```
2026-03-25 14:30:15 [INFO] Logging configured
2026-03-25 14:30:16 [INFO] Searching: 'coffee shop' in 'Lahore'
2026-03-25 14:30:16 [INFO] Geocoded 'Lahore' successfully
2026-03-25 14:30:18 [INFO] Overpass returned 50 elements
2026-03-25 14:30:20 [INFO] Removed 2 duplicates from 50 records
2026-03-25 14:30:20 [INFO] Cached data saved
2026-03-25 14:30:21 [INFO] CSV saved → collected_data/coffee_shop_Lahore.csv
2026-03-25 14:30:22 [INFO] XLSX saved → collected_data/coffee_shop_Lahore.xlsx
2026-03-25 14:30:22 [INFO] Session completed successfully
```

---

## Troubleshooting

### Problem: "Could not geocode 'Lahore'"
**Solution:** Check spelling and be more specific
```bash
# Instead of:
-l "DHA"

# Try:
-l "Lahore"  # or
-l "DHA Lahore"
```

### Problem: No data collected
**Solution:** Try different business type
```bash
# Instead of:
-q "random_word"

# Try common types:
-q "coffee shop"
-q "restaurant"
-q "hotel"
-q "bank"
```

### Problem: Takes too long
**Solution:** Use cache and limit results
```bash
# Better:
python datacollect.py -q "cafe" -l "Lahore" -n 30 --cache

# Instead of:
python datacollect.py -q "cafe" -l "Lahore" -n 60
```

### Problem: Want API data (emails, ratings)
**Get Google Maps API key:**
1. Go to Google Cloud Console
2. Enable Places API
3. Create API key
4. Run: `python datacollect.py -q "cafe" -l "Lahore" -k "YOUR_KEY"`

---

## File Structure

```
collected_data/
├── IMPROVEMENTS.md              # Feature list
├── UPDATE_NOTES.md              # Quick summary
├── BEFORE_AND_AFTER.md          # Comparison
├── collector.log                # Operation log
├── coffee_shop_Lahore_*.csv    # CSV data
├── coffee_shop_Lahore_*.xlsx   # Excel data
└── .cache/
    └── cache_coffee_shop_Lahore.json  # Cached data
```

---

## Performance Tips

| Tip | Impact | Example |
|-----|--------|---------|
| Use cache on re-runs | 30x faster | `--cache` |
| Limit results | Faster API | `-n 30` |
| Batch queries | Fewer API calls | `-q "cafe,restaurant"` |
| Batch locations | Efficient | `-l "Lahore,Karachi"` |
| Free mode (OSM) | Very slow but free | No API key |
| API mode with key | Faster, better data | `-k "KEY"` |

---

## Excel Tips

### Filter Data
- Click header row arrow
- Select/deselect categories
- Sort by rating/completeness

### Find Missing Emails
- Sort by "Email" column
- Blank cells = no email

### Check Data Quality
- See "Data Completeness" %
- Sort by completeness
- Focus on high-quality records

### Map Businesses
- Copy Latitude + Longitude
- Paste into Google Maps
- Plot multiple locations

---

## Batch Processing

### Process Multiple Searches
```bash
# Coffee shops in 3 cities
python datacollect.py \
  -q "coffee shop" \
  -l "Lahore,Karachi,Islamabad" \
  -n 50 \
  --cache \
  -f both

# Generates 3 files:
# - coffee_shop_Lahore_*.xlsx
# - coffee_shop_Karachi_*.xlsx
# - coffee_shop_Islamabad_*.xlsx
```

### Analyze Results
```bash
# Open collector.log to see:
# - How many records collected
# - How many duplicates removed
# - Cache usage
# - Errors (if any)
```

---

## Next Steps

1. ✅ Install: `pip install requests openpyxl`
2. ✅ Run: `python datacollect.py`
3. ✅ Check: `collected_data/` folder
4. ✅ Review: Open Excel file
5. ✅ Export: Use CSV for data analysis

**Enjoy better data collection!** 🎉

---

For detailed documentation, see:
- `IMPROVEMENTS.md` - All features explained
- `BEFORE_AND_AFTER.md` - Comparison with v1.0
- `collector.log` - Session logs
