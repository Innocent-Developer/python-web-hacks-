# Python Hacks Suite - Complete Documentation

**Version:** 3.0 (Enhanced Load Testing)  
**Date:** March 25, 2026  
**Author:** Security Tools Collection  
**License:** Educational & Research Use Only

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [PROJECT STRUCTURE](#project-structure)
5. [🔥 LOAD TESTING SUITE (NEW)](#load-testing-suite-new)
6. [Tool 1: IP Geolocation Tracker](#tool-1-ip-geolocation-tracker)
7. [Tool 2: Web Analyzer v2](#tool-2-web-analyzer-v2)
8. [Tool 3: Domain Recon Tool](#tool-3-domain-recon-tool)
9. [Tool 4: Web View Booster](#tool-4-web-view-booster)
10. [Integration Guide](#integration-guide)
11. [Troubleshooting](#troubleshooting)

---

## 📚 Project Overview

The **Python Hacks Suite v3.0** is a comprehensive security intelligence and load testing toolkit containing six powerful automation scripts for:
- **API Performance Testing** (new!)
- **Web Reconnaissance**
- **IP Geolocation**
- **Domain Analysis**
- **Traffic Generation**
- **Infrastructure Mapping**

Each tool is designed to work independently while also complementing the others in a complete workflow.

### Purpose & Use Cases

- **Penetration Testing**: Gather intelligence on target systems before testing
- **Security Auditing**: Identify vulnerabilities in web applications and infrastructure
- **OSINT Research**: Conduct open-source intelligence gathering
- **Traffic Analysis**: Understand website traffic patterns and server configurations
- **Infrastructure Mapping**: Discover subdomains, email addresses, and tech stacks
- **API Performance Testing** (NEW): Load test APIs, monitor health, benchmark performance

### Ethical Considerations

⚠️ **IMPORTANT**: All tools in this suite should only be used on systems you own or have explicit written permission to test. Unauthorized access to computer systems is illegal.

---

## 🔧 System Requirements

### Minimum Requirements

- **Python**: 3.8 or higher
- **OS**: Windows, macOS, or Linux
- **RAM**: 2GB minimum (4GB recommended)
- **Internet**: Active connection required for API queries

### Tested Platforms

- Windows 10/11 (PowerShell)
- macOS 11+ (Zsh/Bash)
- Linux (Ubuntu 20.04+, CentOS 8+)

---

## 📦 Installation

### Step 1: Clone/Download Project

```bash
# Navigate to project directory
cd "python hacks"
```

### Step 2: Install Dependencies

```bash
# Install all required packages
pip install --upgrade pip
pip install requests rich colorama geoip2 maxminddb-geolite2 aiohttp

# Or install individually per tool (see below)
```

### Step 3: Verify Installation

```bash
# Test Python version
python --version

# Verify key packages
python -c "import requests, rich, aiohttp; print('✓ Dependencies OK')"
```

### Step 4: Configuration

All tools create `.iplist_cache/` directory in your home folder for caching data.

---

## 📁 PROJECT STRUCTURE

```
python hacks/
│
├── 🔥 load-testing/                  [API Load Testing Suite]
│   ├── loadtester.py                 [Main async load tester]
│   ├── batch_loadtester.py           [Run tests from JSON config]
│   ├── README.md                     [Load testing documentation]
│   ├── AUTO_RESTART_GUIDE.md         [Auto-restart feature guide]
│   ├── BLINKING_MODE_GUIDE.md        [Minimal output mode guide]
│   └── collected_results/            [Test results & exports]
│
├── 📊 data-collection/               [Web Data Gathering]
│   ├── datacollect.py                [Data collection script]
│   ├── collected_data/               [Results folder]
│   │   ├── coffee_shop_dha*.csv
│   │   ├── coffee_shop_Lahore*.csv
│   │   └── real_estate*.csv
│   └── README.md                     [Documentation]
│
├── 🌐 ip-management/                 [IP Tools]
│   ├── iplist.py                     [IP geolocation tracker]
│   └── README.md                     [Documentation]
│
├── 🚀 web-traffic/                   [Traffic Generation]
│   ├── web-trafice-bot.py            [Domain recon & OSINT]
│   └── README.md                     [Documentation]
│
├── 👁️ web-view/                      [Web Analysis]
│   ├── webview.py                    [Web viewer & monitor]
│   └── README.md                     [Documentation]
│
├── 🏗️ web-stacks/                    [Tech Stack Detection]
│   ├── web-stacks.py                 [Infrastructure analyzer]
│   └── README.md                     [Documentation]
│
├── 📖 docs/                          [Central Documentation Hub]
│   ├── GETTING_STARTED.md            [60-second quick start]
│   ├── README_LOADTESTER.md          [Complete overview]
│   ├── LOADTESTER_EXAMPLES.md        [30+ real-world examples]
│   ├── UPGRADE_SUMMARY.md            [Feature breakdown]
│   └── LOADTESTER_QUICK_EXAMPLES.py  [Copy/paste commands]
│
├── PROJECT_STRUCTURE.md              [Folder organization guide]
├── QUICK_REFERENCE.txt               [Quick lookup guide]
├── README.md                         [This file]
└── README_LOADTESTER.md              [Original load tester docs]
```

---

## 🔥 LOAD TESTING SUITE (NEW)

### Overview

Production-grade async load tester for APIs with continuous monitoring, real-time statistics, and intelligent auto-restart features.

### ✨ Key Features

✅ **Continuous Mode** - Run indefinitely, auto-restart after each test  
✅ **Blinking Mode** - Minimal terminal output (default), 90% less spam  
✅ **Multi-URL Testing** - Test 3+ endpoints simultaneously  
✅ **Real-time Statistics** - Live RPS, success/fail counts  
✅ **Auto-Restart** - Automatic test cycles without manual intervention  
✅ **Per-URL Metrics** - Separate stats for each endpoint  
✅ **CSV Export** - Save metrics for analysis  
✅ **Color-Coded Output** - Green/Yellow/Red status indicators  
✅ **Safe from Accidental Stops** - Ctrl+C requires 5 presses to exit  
✅ **Custom Headers & JSON** - Test authenticated APIs, POST requests  

### Quick Start

```bash
# Navigate to load-testing folder
cd load-testing

# Basic test (blinking mode - clean output)
python loadtester.py https://api.example.com -c 10 -d 60

# Continuous monitoring
python loadtester.py https://api.example.com --continuous -c 5

# Real-time verbose logging
python loadtester.py https://api.example.com -c 5 -d 30 --verbose

# Multiple APIs comparison
python loadtester.py url1 url2 url3 -c 10 -d 120

# With authentication header
python loadtester.py https://api.example.com --header "Authorization: Bearer token" -c 20 -d 60

# Save metrics to CSV
python loadtester.py https://api.example.com -c 20 -d 60 --export results.csv
```

### Blinking Mode (Default)

**What You See:**
```
🔥 LOAD TEST STARTED
URLs: https://api.example.com
Concurrency per URL: 10
Duration: 60s
Real-time logs: OFF (Blinking mode - minimal output)

⠙ RPS: 98 | OK: 98 | FAIL: 0 | 12s
⠹ RPS: 102 | OK: 102 | FAIL: 0 | 13s
⠸ RPS: 97 | OK: 97 | FAIL: 0 | 14s
```

**Benefits:**
- ✅ Minimal terminal output (90% less spam)
- ✅ Real-time metrics (RPS, OK, FAIL, elapsed time)
- ✅ Professional appearance
- ✅ Easy to monitor continuously

### Verbose Mode (Optional)

Enable with `--verbose` flag:

```bash
python loadtester.py https://api.example.com -c 5 -d 30 --verbose
```

**What You See:**
```
10:45:32 | W1 | [200] | 0.145s | https://api.example.com
10:45:32 | W2 | [200] | 0.152s | https://api.example.com
10:45:32 | W3 | [200] | 0.148s | https://api.example.com
10:45:33 | W1 | [200] | 0.149s | https://api.example.com
```

### Auto-Restart Feature

**How It Works:**
1. Test runs for specified duration
2. Test **auto-stops** when duration ends
3. Waits 5 seconds
4. **Auto-restarts** automatically (Restart #2, #3, etc.)
5. Continues until you force exit

**Exit Methods:**
- **Option 1:** Press Ctrl+C **5 times** (requires 5 presses to exit)
- **Option 2:** Close terminal directly (immediate exit)

**Example:**
```
✓ Test completed

⏳ Test completed. Auto-restarting in 5 seconds...

🔄 AUTO-RESTARTING TEST... (Restart #2)

🚀 Worker 1 targeting https://api.example.com started
⠙ RPS: 95 | OK: 95 | FAIL: 0 | 2s
```

### Command Reference

| Command | Purpose |
|---------|---------|
| `python loadtester.py https://api.example.com -c 10 -d 60` | Basic test, 10 workers, 60 seconds |
| `--continuous` | Run forever (auto-restart) |
| `--verbose` | Show every request in detail |
| `--blinking` | Minimal output (default) |
| `-c N` | N concurrent workers |
| `-d N` | Duration in seconds |
| `-m METHOD` | HTTP method (GET, POST, etc.) |
| `--json '{"key":"value"}'` | Send JSON payload |
| `--header "Key: Value"` | Add custom header |
| `--export file.csv` | Save metrics to CSV |
| `--timeout N` | Request timeout (seconds) |
| `--ramp-time N` | Gradually ramp up over N seconds |

### Output Metrics

**In Blinking Mode:**
- **⠋ (Spinner)** - Rotating animation showing activity
- **RPS** - Requests Per Second (current)
- **OK** - Success count (in green)
- **FAIL** - Failure count (in red)
- **Time** - Elapsed seconds

**In Final Report:**
```
Total Requests: 1500
Success: 1485
Failed: 15
Avg Latency: 0.2145s
P50: 0.1823s
P90: 0.3456s
P95: 0.4128s
P99: 0.6789s
```

### Real-World Examples

**Scenario 1: Monitor Production API**
```bash
cd load-testing
python loadtester.py https://api.yourcompany.com -c 10 --continuous
# Keeps testing indefinitely, shows blinking spinner with live stats
```

**Scenario 2: Performance Benchmark**
```bash
python loadtester.py https://api.fast.com https://api.slow.com -c 20 -d 300 --export benchmark.csv
# Tests both endpoints for 5 minutes, exports results
```

**Scenario 3: Stress Test (Find Breaking Point)**
```bash
python loadtester.py https://api.example.com --continuous -c 100 --verbose
# Hits with 100 workers, shows every request until you stop (Ctrl+C × 5)
```

### Documentation

- **[AUTO_RESTART_GUIDE.md](load-testing/AUTO_RESTART_GUIDE.md)** - Auto-restart feature details
- **[BLINKING_MODE_GUIDE.md](load-testing/BLINKING_MODE_GUIDE.md)** - Blinking mode explained
- **[README.md](load-testing/README.md)** - Complete load testing documentation

---

## 🌐 Tool 1: IP Geolocation Tracker

**File:** `ip-management/iplist.py`

### Purpose

Track IP address locations, ISP information, coordinates, and geolocation data with intelligent caching and multiple API providers.

### Key Features

✅ **Multi-Provider API System**
- ipapi.co (1000 req/day free)
- ip-api.com (45 req/min free)
- ipinfo.io (50,000 req/month free)
- geoip-db (unlimited free)
- Automatic fallback between providers

✅ **Advanced Database**
- SQLite persistent caching (30-day expiry)
- Country and city-based filtering
- Statistics dashboard
- Indexed queries for fast lookups

✅ **Data Collection**
- Country & country code
- City & region
- Latitude/longitude coordinates
- ISP and organization name
- Timezone information
- VPN/Proxy detection

✅ **Export Capabilities**
- JSON format (structured, API-ready)
- CSV format (Excel-compatible)
- XML format (enterprise systems)

✅ **Batch Processing**
- Lookup multiple IPs at once
- Progress bar with ETA
- Rate-limit aware delays
- Concurrent processing

### Quick Start

```bash
cd ip-management

# Single IP lookup
python iplist.py 8.8.8.8

# Multiple IPs
python iplist.py 8.8.8.8 1.1.1.1 9.9.9.9

# From file, export as JSON
python iplist.py --file ips.txt --export results.json

# Filter by country
python iplist.py --country "United States" --export us_ips.json

# View cache stats
python iplist.py --stats
```

### Command Line Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--file` | `-f` | PATH | - | File containing IPs (one per line) |
| `--export` | `-e` | PATH | - | Export results to file |
| `--format` | - | STRING | json | Export format: json, csv, xml |
| `--country` | - | STRING | - | Filter cached IPs by country |
| `--city` | - | STRING | - | Filter cached IPs by city |
| `--stats` | - | FLAG | - | Show cache statistics |
| `--clear-cache` | - | FLAG | - | Clear all cached data |
| `--refresh` | - | FLAG | - | Force refresh all lookups |
| `--delay` | - | FLOAT | 0.5 | Delay between API requests (seconds) |

### Output Format

```
🔍  IP Address         8.8.8.8
🌍  Country           United States (US)
🏙  City              Mountain View
📍  Region            California
📊  Coordinates       37.386025, -122.084095
🏢  ISP/Org           Google LLC
⏰  Timezone          America/Los_Angeles
🔧  Provider          ipapi.co
```

---

## 🔒 Tool 2: Web Analyzer v2

**File:** `web-stacks/web-stacks.py`

### Purpose

Comprehensive security auditing tool for websites and servers. Analyzes infrastructure, identifies vulnerabilities, detects WAF/proxies, and fingerprints technology stacks.

### Key Features

✅ **Network Scanning**
- Port scanning (80+ common/dangerous ports)
- Banner grabbing (SSH, FTP, HTTP)
- Firewall detection
- Service identification

✅ **DNS Analysis**
- DNS resolution
- Reverse DNS lookups
- MX record detection
- WHOIS information

✅ **Security Headers Audit**
- HSTS, CSP, X-Content-Type-Options
- X-Frame-Options, X-XSS-Protection
- Referrer-Policy, Permissions-Policy

✅ **Technology Fingerprinting**
- Frontend frameworks (React, Vue, Angular)
- Backend frameworks (Node.js, Django, Flask)
- CMS platforms (WordPress, Drupal, Shopify)
- Database systems and CDN detection

✅ **SSL/TLS Analysis**
- Certificate validation
- Cipher suite detection
- TLS version checking
- Certificate key size verification

✅ **API Endpoint Discovery**
- GraphQL detection
- Swagger/OpenAPI discovery
- Admin panel detection
- Sensitive file discovery

### Quick Start

```bash
cd web-stacks

# Full analysis
python web-stacks.py https://example.com

# IP address analysis
python web-stacks.py 192.168.1.1

# Save to file
python web-stacks.py example.com > report.txt
```

---

## 🎯 Tool 3: Domain Recon Tool

**File:** `web-traffic/web-trafice-bot.py`

### Purpose

Advanced OSINT platform for comprehensive domain analysis, subdomain enumeration, email harvesting, and infrastructure mapping.

### Key Features

✅ **Subdomain Enumeration**
- Built-in wordlist (750+ subdomains)
- DNS brute-force with socket resolution
- Certificate Transparency (CT) log parsing
- Multi-threaded enumeration

✅ **Email Harvesting**
- Extract emails from pages
- Crawl contact/team pages
- Filter business vs freemail
- Remove noise/CDN domains

✅ **DNS Intelligence**
- A, AAAA, MX, NS records
- TXT, CNAME, SOA, CAA records
- DMARC, SPF records
- Concurrent multi-record queries

✅ **WHOIS Intelligence**
- Domain registration info
- Registrant details
- Creation/expiry dates
- Nameserver information

✅ **Technology Stack Detection**
- Frontend & backend frameworks
- CMS platforms
- Hosting providers (AWS, Google Cloud, Azure)
- CDN & analytics detection

✅ **Security Analysis**
- SSL/TLS certificate check
- DMARC/SPF/DKIM verification
- Email security assessment
- CVE vulnerability detection

### Quick Start

```bash
cd web-traffic

# Full analysis
python web-trafice-bot.py example.com

# Subdomains only
python web-trafice-bot.py example.com --subdomains-only

# Email harvesting
python web-trafice-bot.py example.com --emails-only

# Quick scan
python web-trafice-bot.py example.com --quick
```

---

## 📊 Tool 4: Web View Booster

**File:** `web-view/webview.py`

### Purpose

Lightweight traffic generation utility for testing page views, monitoring visit counts, and generating website traffic with configurable patterns.

### Key Features

✅ **Chrome Tab Automation**
- Opens tabs in Chrome browser
- Falls back to default browser if Chrome unavailable
- Cross-platform support
- Staggered opening to appear natural

✅ **Configurable Timing**
- Minimum/maximum delay between opens
- Random interval generation
- Customizable view count

✅ **Real-time Dashboard**
- Live view counter
- Progress bar with percentage
- Views-per-minute rate
- Time elapsed tracking
- ETA calculation

✅ **Statistics Collection**
- Track all opened URLs
- Timestamp per view
- Session duration
- Average rate calculations

### Quick Start

```bash
cd web-view

# Basic usage (100 views, 5-10s intervals)
python webview.py https://example.com

# 200 views
python webview.py example.com --views 200

# Custom delays (1-3 seconds)
python webview.py example.com --min 1 --max 3

# Short notation
python webview.py example.com -v 100 -n 2 -x 5
```

### Command Line Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `URL` | - | STRING | Required | Target URL (http/https) |
| `--views` | `-v` | INT | 100 | Total views to send |
| `--min` | `-n` | INT | 5 | Minimum delay (seconds) |
| `--max` | `-x` | INT | 10 | Maximum delay (seconds) |

---

## 🔗 Integration Guide

### Complete Reconnaissance Workflow

**Step 1: Domain Reconnaissance**
```bash
cd web-traffic
python web-trafice-bot.py target.com
```

**Step 2: IP Geolocation**
```bash
cd ../ip-management
python iplist.py ip1 ip2 ip3 --export subdomains_geoip.json
```

**Step 3: Security Audit**
```bash
cd ../web-stacks
python web-stacks.py target.com > audit_report.txt
```

**Step 4: Load Testing (If Authorized)**
```bash
cd ../load-testing
python loadtester.py target.com -c 10 -d 60 --export load_test.csv
```

### Data Pipeline

```
web-trafice-bot.py (Get subdomains/IPs)
        ↓
    [Extract IPs]
        ↓
iplist.py (Geolocate IPs)
        ↓
    [Create IP list]
        ↓
web-stacks.py (Security audit)
        ↓
    [Generate Report]
        ↓
loadtester.py (Performance test - if authorized)
```

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "ModuleNotFoundError: No module named 'requests'"

**Solution:**
```bash
pip install requests
```

#### 2. "ModuleNotFoundError: No module named 'aiohttp'"

**Solution:**
```bash
pip install aiohttp
```

#### 3. Load Tester: "Got no IPv6"

**Solution:** This is a warning, tool still works. Run without IPv6:
```bash
python loadtester.py https://api.example.com --insecure
```

#### 4. SSL Certificate Verification Failed

**Cause:** Firewall/proxy blocking  
**Solution:** Already handled in code with SSL verification disabled for safety

#### 5. Load Tester: Slow Performance

**Cause:** High concurrency or network issues  
**Solution:**
```bash
# Reduce concurrency
python loadtester.py https://api.example.com -c 5 -d 30

# Add request delay
python loadtester.py https://api.example.com -c 10 --interval 0.5
```

#### 6. DNS Resolution Timeout

**Cause:** Network connectivity or DNS server issues  
**Solution:**
```bash
# Increase timeout
python web-trafice-bot.py domain.com --timeout 15
```

#### 7. Rate Limited (429 errors)

**Cause:** Too many API requests too fast  
**Solution:**
```bash
# Increase delay between requests
python iplist.py --file ips.txt --delay 2.0
```

#### 8. Chrome Not Found (webview.py)

**Solution:**
- Install Chrome/Chromium
- Or let it fall back to default browser

#### 9. Database Locked Error

**Cause:** Two instances accessing cache simultaneously  
**Solution:**
```bash
python iplist.py --clear-cache
```

#### 10. Load Tester: Terminal Encoding Error

**Solution:** Encoding is auto-fixed. If issues persist:
```bash
# Set UTF-8 encoding
$env:PYTHONIOENCODING = "utf-8"
python loadtester.py https://api.example.com
```

### Performance Optimization

**For Large Batch Operations:**

```bash
# Reduce concurrency to avoid rate limits
python web-trafice-bot.py domain.com --threads 10

# Increase delays between API calls
python iplist.py --file 1000_ips.txt --delay 2.0

# Use blinking mode for load testing (less output overhead)
python loadtester.py https://api.example.com -c 50 -d 300
```

---

## 📝 Output Examples

### Load Test Report
```
🔥 LOAD TEST STARTED
URLs: https://api.example.com
Method: GET
Concurrency per URL: 20
Duration: 60s

⠙ RPS: 98 | OK: 98 | FAIL: 0 | 12s

════════════════════════════════════════════════════════════
📊 FINAL REPORT
════════════════════════════════════════════════════════════

Total Requests: 5850
Success: 5823
Failed: 27
Elapsed Time: 60.5s
Overall RPS: 96.61
Avg Latency: 0.2145s
P50: 0.1823s
P90: 0.3456s
P95: 0.4128s
P99: 0.6789s
```

### IP Geolocation Output
```json
{
  "ip": "8.8.8.8",
  "country": "United States",
  "country_code": "US",
  "city": "Mountain View",
  "region": "California",
  "latitude": 37.386025,
  "longitude": -122.084095,
  "isp": "Google LLC",
  "timezone": "America/Los_Angeles",
  "is_vpn": false,
  "provider": "ipapi.co"
}
```

### Domain Recon Report
```
DOMAIN RECON REPORT - example.com
═════════════════════════════════

📋 DOMAIN INFORMATION
Registrar: GoDaddy
Registered: 2015-03-14
Expires: 2026-03-14

🌍 SUBDOMAINS FOUND (42)
✓ www.example.com (1.2.3.4)
✓ api.example.com (1.2.3.5)
✓ mail.example.com (1.2.3.6)
✓ admin.example.com (1.2.3.7)

📧 EMAILS FOUND (15)
✓ contact@example.com
✓ info@example.com
✓ support@example.com

🔐 SECURITY SCORE: 72/100
```

---

## 📞 Support & Resources

### Getting Help

1. Check the troubleshooting section above
2. Review tool-specific documentation in each folder
3. Read detailed guides in `/docs` folder
4. Check API provider status pages

### API Provider Resources

- **ipapi.co**: https://ipapi.co/
- **ip-api.com**: https://ip-api.com/docs
- **ipinfo.io**: https://ipinfo.io/
- **crt.sh**: https://crt.sh/
- **HackerTarget**: https://api.hackertarget.com/

### Documentation Files

- **PROJECT_STRUCTURE.md** - Folder organization
- **QUICK_REFERENCE.txt** - Quick lookup
- **docs/** - Detailed guides and examples
- **load-testing/AUTO_RESTART_GUIDE.md** - Auto-restart feature
- **load-testing/BLINKING_MODE_GUIDE.md** - Blinking mode details

---

## ⚖️ Legal & Ethical Notes

### Important Disclaimer

**All tools in this suite are designed for:**
- ✅ Testing systems you own
- ✅ Testing systems with explicit written permission
- ✅ Educational and research purposes
- ✅ Red team exercises (authorized)
- ✅ Security assessment (contracted)

**NOT for:**
- ❌ Unauthorized system access
- ❌ Illegal reconnaissance
- ❌ Malicious activities
- ❌ Privacy violations
- ❌ Data theft

### Legal Compliance

Use of these tools must comply with:
- Computer Fraud and Abuse Act (CFAA) - USA
- Computer Misuse Act 1990 - UK
- GDPR - European Union
- Local laws and regulations

**User assumes all liability for misuse.**

---

## 📊 Version History

| Version | Date | Changes |
|---------|------|---------|
| 3.0 | Mar 2026 | Added production-grade load testing with auto-restart & blinking mode |
| 2.0 | Mar 2026 | Project reorganization into separate folders |
| 1.5 | Feb 2026 | Added XML export, performance optimization |
| 1.0 | Jan 2026 | Initial release |

---

## 📄 License

Educational & Research Use Only  
For authorized security testing and learning purposes

---

## 🚀 Quick Command Reference

### Load Testing
```bash
cd load-testing
python loadtester.py https://api.example.com -c 10 -d 60              # Basic test
python loadtester.py https://api.example.com --continuous -c 5        # Continuous mode
python loadtester.py https://api.example.com -c 5 -d 30 --verbose    # Verbose logging
```

### IP Geolocation
```bash
cd ip-management
python iplist.py 8.8.8.8                                              # Single IP
python iplist.py --file ips.txt --export results.json                 # Batch lookup
```

### Domain Recon
```bash
cd web-traffic
python web-trafice-bot.py example.com                                 # Full scan
python web-trafice-bot.py example.com --subdomains-only             # Subdomains only
```

### Web Analysis
```bash
cd web-stacks
python web-stacks.py https://example.com                             # Full audit
```

### Traffic Generation
```bash
cd web-view
python webview.py https://example.com --views 100                    # Generate traffic
```

---

**Last Updated:** March 25, 2026  
**Total Tools:** 6 (including enhanced load tester)  
**Total Features:** 200+  
**Supported Platforms:** Windows, macOS, Linux

**🎉 Ready to use! Start with the quick command reference above.**
