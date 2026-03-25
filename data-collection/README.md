# 📊 Data Collection Tools

Scripts for collecting and processing data from various sources (web scraping, APIs, etc.).

## 📦 Files

### `datacollect.py`
Main data collection script for gathering information from web sources.

**Features:**
- ✅ Web scraping capability
- ✅ Data processing and storage
- ✅ CSV/Excel export
- ✅ Automated data pipeline

**Usage:**
```bash
python datacollect.py
```

## 📁 Collected Data

Located in `collected_data/` folder:

### Current Datasets

1. **Coffee Shop Data - DHA, Lahore**
   - `coffee_shop_dha_20260325_0830.csv`
   - `coffee_shop_dha_20260325_0830.xlsx`

2. **Coffee Shop Data - Lahore**
   - `coffee_shop_Lahore_20260325_0822.csv`
   - `coffee_shop_Lahore_20260325_0822.xlsx`

3. **Real Estate Data - Lahore**
   - `real_estate_and_builder_lahore_20260325_0841.csv`
   - `real_estate_and_builder_lahore_20260325_0841.xlsx`

## 🎯 Data Collection Workflow

1. **Configure** - Set collection parameters
2. **Collect** - Run datacollect.py to gather data
3. **Process** - Data is automatically processed
4. **Export** - Results saved as CSV and XLSX
5. **Analyze** - Use for analysis and reporting

## 📊 Output Format

- **CSV Format** - Lightweight, Excel-compatible
- **XLSX Format** - Excel workbook with formatting
- **Timestamp** - Each file includes collection date/time

## 💡 Tips

- Check `collected_data/` folder for historical data
- New collections create new timestamped files
- Both CSV and XLSX versions are saved
- Data is automatically validated before export

## 🔧 Configuration

Edit `datacollect.py` to customize:
- Data sources
- Collection parameters
- Output formats
- Filtering rules

---

**Status:** ✅ Active Data Collector
