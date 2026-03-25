# Business Data Collector v2.0 - Major Improvements

## Overview
The updated datacollect.py script now includes enterprise-grade features for more robust, reliable, and complete data collection.

---

## 🎯 Key Features Added

### 1. **Data Validation & Normalization**
- ✅ **Phone Number Validation**: Cleans and validates phone numbers
  - Removes common formatting characters
  - Ensures minimum length requirements
  - Handles international formats
  
- ✅ **Email Validation**: Verifies email addresses using regex
  - Strips whitespace
  - Validates standard email format
  - Rejects malformed addresses

- ✅ **Website URL Normalization**: Adds protocol if missing
  - Automatically adds `https://` if not present
  - Ensures valid URLs for hyperlinks

- ✅ **Business Name Cleaning**: 
  - Removes extra spaces
  - Normalizes formatting
  - Limits to 100 characters

### 2. **Retry Logic with Exponential Backoff**
- 🔄 Automatic retry on network failures
- ⏱️ Exponential backoff strategy (1s → 2s → 4s)
- 🛡️ Robust handling of API rate limits
- 📝 Detailed error logging

```python
# Configuration
RETRY_ATTEMPTS = 3
RETRY_DELAY = 1  # seconds (with exponential backoff)
REQUEST_TIMEOUT = 15  # seconds
```

### 3. **Duplicate Detection**
- 🔍 Automatic deduplication using MD5 hashing
- 📊 Combines name + address for unique identification
- 📉 Reports duplicates removed
- 🗑️ Cleans dataset before export

```
Example: "Removed 5 duplicates from 100 records"
```

### 4. **Caching System**
- 💾 Stores collected data locally
- ⚡ Dramatically speeds up re-runs
- 🏠 Cache stored in `collected_data/.cache/`
- 🔐 JSON format for easy inspection

```bash
# Cache files stored as:
collected_data/.cache/cache_coffee_shop_Lahore.json
```

### 5. **Data Completeness Scoring**
- 📈 Calculates % of fields filled per record
- 🎯 Helps identify high-quality data
- 💡 Useful for data quality assessment
- 📊 Aggregated stats in Summary sheet

```
Example values: 65%, 80%, 92%
```

### 6. **Enhanced Logging System**
- 📋 Comprehensive logging to file and console
- ⏰ Timestamped entries
- 🔍 Tracks all operations
- 🐛 Helps debug issues

```
Log file: collected_data/collector.log
Format: YYYY-MM-DD HH:MM:SS [LEVEL] Message
```

### 7. **Extended Data Fields**
New columns added to exports:
- **Latitude & Longitude**: Geographic coordinates
- **Data Completeness**: Quality percentage score
- **Collected On**: Precise timestamp (with seconds)

### 8. **Improved Spreadsheet Exports**

#### Summary Sheet Features:
- 📊 Category breakdown with counts
- 📈 Data quality statistics:
  - Total records
  - Records with phone
  - Records with email
  - Records with website
  - Records with rating
  - Average data completeness

#### Formatting Improvements:
- ✨ Dynamic column width calculation
- 🎨 Professional color scheme
- 🔗 Clickable hyperlinks for websites/maps
- 📌 Frozen header rows
- 🎯 Better alignment and readability
- 📝 Record count in title row

### 9. **Better Error Handling**
- 🛡️ Try-catch blocks throughout
- 📝 Descriptive error messages
- 🔄 Graceful degradation
- 🚨 Critical errors logged and reported

### 10. **Enhanced CLI Support**
New command-line options:

```bash
# Basic usage
python datacollect.py -q "coffee shop" -l "Lahore" -n 50

# Multiple queries and locations
python datacollect.py -q "restaurant,cafe" -l "Karachi,Islamabad" -n 30

# With caching
python datacollect.py -q "hotel" -l "DHA Lahore" -n 100 --cache

# Custom API key
python datacollect.py -q "shop" -l "Lahore" -k "YOUR_API_KEY"

# CSV only output
python datacollect.py -q "gym" -l "Lahore" -f csv
```

Available arguments:
- `-q, --query`: Business type (supports comma-separated)
- `-l, --location`: City/area (supports comma-separated)
- `-n, --max`: Maximum results per search
- `-k, --apikey`: Google Maps API key
- `-f, --format`: Output format (csv, xlsx, or both)
- `--cache`: Use cached data if available
- `--no-log`: Suppress log file output

---

## 📊 New Data Columns

### Standard Columns (Enhanced):
| Column | Enhancement |
|--------|-------------|
| Name | Limited to 100 chars, normalized |
| Phone | Validated & cleaned |
| Email | Tested for valid format |
| Website | URL normalized with protocol |
| Business Status | Better error handling |

### New Columns:
| Column | Description |
|--------|-------------|
| Latitude | Geographic coordinate |
| Longitude | Geographic coordinate |
| Data Completeness | % of fields filled (0-100%) |
| Collected On | Timestamp with seconds |

---

## 🔧 Configuration Options

Located at top of script:

```python
GOOGLE_MAPS_API_KEY = ""         # Your API key
OUTPUT_DIR = "collected_data"    # Output folder
MAX_RESULTS = 60                 # Per search
CACHE_DIR = ".cache"             # Cache location
LOG_FILE = "collector.log"       # Log file
RETRY_ATTEMPTS = 3               # Retry count
RETRY_DELAY = 1                  # Initial delay (seconds)
REQUEST_TIMEOUT = 15             # HTTP timeout (seconds)
```

---

## 📈 Typical Workflow

### Interactive Mode:
```
1. Run: python datacollect.py
2. Enter business type: "coffee shop"
3. Enter location: "Lahore, karachi"
4. Enter max results: 50
5. Enable cache: y
6. Choose format: 1 (Both)
7. Files saved with automatic deduplication
```

### Batch Mode:
```bash
python datacollect.py \
  -q "restaurant,cafe,bakery" \
  -l "Lahore,Karachi,Islamabad" \
  -n 50 \
  --cache \
  -f both
```

---

## 📁 Output Structure

```
collected_data/
├── collector.log                      # Application log
├── coffee_shop_Lahore_20260325_143015.csv
├── coffee_shop_Lahore_20260325_143015.xlsx
├── restaurant_Karachi_20260325_143030.xlsx
└── .cache/
    ├── cache_coffee_shop_Lahore.json
    └── cache_restaurant_Karachi.json
```

---

## 🔍 Example CSV Output

```csv
Name,Category,Location,Address,Phone,Email,Website,Rating,Total Reviews,Latitude,Longitude,Data Completeness,Collected On
"Brew Café",coffee shop,Lahore,"123 Main St, Lahore",+92-42-1234567,info@brew.com,https://brew.com,4.8,250,31.5204,74.3587,92%,2026-03-25 14:30:15
"Coffee Corner",coffee shop,Lahore,"Main Market",+92-42-2345678,,https://corner.pk,4.5,180,31.5210,74.3590,75%,2026-03-25 14:30:20
```

---

## 📊 Example XLSX Features

### Business Data Sheet:
- Professional header with title row
- Alternating row colors (light blue/white)
- Clickable hyperlinks for websites
- Frozen header row for easy scrolling
- Proper column widths
- Centered alignment for numeric fields

### Summary Sheet:
- Category breakdown table
- Data quality statistics
- Total record count
- Email/phone coverage percentages
- Average completeness score

---

## 🐛 Troubleshooting

### "No data collected"
- Verify internet connection
- Check location spelling
- Try different business type
- Enable cache: `-–cache`

### API Rate Limits
- Script automatically retries with backoff
- Check log file for details
- Consider adding delays between searches

### Geocoding Failed
- Use more specific location name
- Try city name instead of area
- Check spelling and capitalization

### File Permission Error
- Ensure `collected_data/` folder exists
- Check write permissions
- Clear cache if issues persist

---

## 🎯 Performance Tips

1. **Use Cache**: Dramatically speeds up re-runs
   ```bash
   python datacollect.py -q "cafe" -l "Lahore" --cache
   ```

2. **Limit Results**: Start small, increase if needed
   ```bash
   -n 50  # Instead of 60
   ```

3. **Batch Multiple Locations**: More efficient
   ```bash
   -l "Lahore,Karachi,Islamabad"
   ```

4. **Use Free Mode**: If no API key (slower but free)
   - Requires: `pip install beautifulsoup4`

---

## 📝 Version History

### v2.0 (Current)
- ✨ Data validation & normalization
- 🔄 Retry logic with exponential backoff
- 🔍 Duplicate detection
- 💾 Caching system
- 📈 Data completeness scoring
- 📋 Enhanced logging
- 🗺️ Latitude/Longitude fields
- 📊 Advanced summary statistics
- 🎯 Better error handling
- 🔧 Enhanced CLI support

### v1.0
- Basic Google Places API integration
- Free OSM scraping mode
- CSV/XLSX export
- Interactive mode

---

## 📄 License & Support

For issues or improvements, check the log file:
```
collected_data/collector.log
```

---

## 🚀 Quick Start

### Installation:
```bash
pip install requests openpyxl googlemaps
```

### Run:
```bash
python datacollect.py
```

### Or with parameters:
```bash
python datacollect.py -q "coffee shop" -l "Lahore" -n 50 --cache
```

---

**Updated: March 25, 2026**
**Version: 2.0 (Enhanced Edition)**
