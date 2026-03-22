# Python Hacks Suite - Complete Documentation

**Version:** 2.0  
**Date:** March 22, 2026  
**Author:** Security Tools Collection  
**License:** Educational & Research Use Only

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Project Structure](#project-structure)
5. [Tool 1: IP Geolocation Tracker](#tool-1-ip-geolocation-tracker)
6. [Tool 2: Web Analyzer v2](#tool-2-web-analyzer-v2)
7. [Tool 3: Domain Recon Tool](#tool-3-domain-recon-tool)
8. [Tool 4: Web View Booster](#tool-4-web-view-booster)
9. [Integration Guide](#integration-guide)
10. [Troubleshooting](#troubleshooting)

---

## 📚 Project Overview

The **Python Hacks Suite** is a comprehensive security intelligence toolkit containing four powerful automation scripts for web reconnaissance, IP geolocation, domain analysis, and traffic generation. Each tool is designed to work independently while also complementing the others in a complete workflow.

### Purpose & Use Cases

- **Penetration Testing**: Gather intelligence on target systems before testing
- **Security Auditing**: Identify vulnerabilities in web applications and infrastructure
- **OSINT Research**: Conduct open-source intelligence gathering
- **Traffic Analysis**: Understand website traffic patterns and server configurations
- **Infrastructure Mapping**: Discover subdomains, email addresses, and tech stacks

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
pip install requests rich colorama geoip2 maxminddb-geolite2

# Or install individually per tool (see below)
```

### Step 3: Verify Installation

```bash
# Test Python version
python --version

# Verify key packages
python -c "import requests, rich; print('✓ Dependencies OK')"
```

### Step 4: Configuration

All tools create `.iplist_cache/` directory in your home folder for caching data.

---

## 📁 Project Structure

```
python hacks/
├── iplist.py                    # IP Geolocation tracker
├── web-stacks.py                # Web analyzer & security auditor
├── web-trafice-bot.py           # Domain recon & OSINT tool
├── webview.py                   # Web traffic booster
├── PROJECT_DOCUMENTATION.md     # This file
├── sample_ips.txt              # Example IP list (optional)
└── sample_domains.txt          # Example domains (optional)
```

---

## 🌐 Tool 1: IP Geolocation Tracker

**File:** `iplist.py`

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

### Installation

```bash
pip install requests rich colorama
```

### Usage Examples

#### Single IP Lookup
```bash
python iplist.py 8.8.8.8
```

#### Multiple IP Lookups
```bash
python iplist.py 8.8.8.8 1.1.1.1 9.9.9.9
```

#### Lookup from File
```bash
python iplist.py --file ips.txt --export results.json
```

#### Filter by Country
```bash
python iplist.py --country "United States" --export us_ips.json
```

#### Filter by City
```bash
python iplist.py --city "New York" --export ny_ips.json
```

#### Export as CSV
```bash
python iplist.py 8.8.8.8 --export output.csv --format csv
```

#### Export as XML
```bash
python iplist.py 8.8.8.8 --export output.xml --format xml
```

#### View Cache Statistics
```bash
python iplist.py --stats
```

#### Clear Cache
```bash
python iplist.py --clear-cache
```

#### Force Refresh (Skip Cache)
```bash
python iplist.py 8.8.8.8 --refresh
```

#### Custom API Delay (Avoid Rate Limiting)
```bash
python iplist.py --file ips.txt --delay 1.5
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

**Single IP (Table Display)**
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

**Multiple IPs (Table Format)**
```
┏━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━┓
┃ IP        ┃ Country    ┃ City    ┃ Region    ┃ ISP      ┃ Coords    ┃
┣━━━━━━━━━━━╋━━━━━━━━━━━━╋━━━━━━━━━╋━━━━━━━━━━━╋━━━━━━━━━━╋━━━━━━━━━━━┫
┃ 8.8.8.8   ┃ US        ┃ Mtn View┃ CA        ┃ Google   ┃ 37.4, -122┃
```

### Cache Location

- **Database**: `~/.iplist_cache/ips.db`
- **Logs**: `~/.iplist_cache/iplist.log`
- **JSON Cache**: `~/.iplist_cache/ip_cache.json`

### API Rate Limits

| Provider | Rate Limit | Type |
|----------|-----------|------|
| ipapi.co | 1,000/day | Total |
| ip-api.com | 45/min | Concurrent |
| ipinfo.io | 50,000/month | Total |
| geoip-db | Unlimited | - |

---

## 🔒 Tool 2: Web Analyzer v2

**File:** `web-stacks.py`

### Purpose

Comprehensive security auditing tool for websites and servers. Analyzes infrastructure, identifies vulnerabilities, detects WAF/proxies, and fingerprints technology stacks.

### Key Features

✅ **Input Flexibility**
- Accept URLs (https://example.com)
- Accept IP addresses (8.8.8.8)
- Accept hostnames (example.com)
- Automatic protocol detection

✅ **Network Scanning**
- Port scanning (80+ common/dangerous ports)
- Banner grabbing (SSH, FTP, HTTP)
- Firewall detection
- Service identification
- Concurrent scanning (60 workers)

✅ **DNS Analysis**
- DNS resolution
- Reverse DNS lookups
- MX record detection
- WHOIS information extraction

✅ **Security Headers Audit**
- HSTS (HTTP Strict Transport Security)
- CSP (Content-Security-Policy)
- X-Content-Type-Options
- X-Frame-Options
- X-XSS-Protection
- Referrer-Policy
- Permissions-Policy

✅ **Web Application Scanning**
- API endpoint discovery
- GraphQL detection
- Swagger/OpenAPI detection
- Admin panel detection
- Common path enumeration
- Sensitive file discovery

✅ **Technology Fingerprinting**
- Frontend frameworks (React, Vue, Angular, Next.js, Svelte)
- Backend frameworks (Express, Django, Flask, Rails, Spring)
- Server software (Nginx, Apache, IIS, Caddy)
- CMS platforms (WordPress, Drupal, Joomla, Magento)
- Databases (MySQL, PostgreSQL, MongoDB, Redis)
- CDN/Proxy detection (Cloudflare, CloudFront, AWS S3)
- Analytics services (Google Analytics, Facebook Pixel)
- Payment processors (Stripe, PayPal)

✅ **Cookie & Authentication Analysis**
- Session cookie flags (HttpOnly, Secure, SameSite)
- Authentication method detection
- Session handling assessment
- Cookie security scoring

✅ **CORS & CSP Analysis**
- CORS header validation
- Allowed origins verification
- CSP directive analysis
- Policy strength assessment

✅ **SSL/TLS Analysis**
- Certificate validation
- Cipher suite detection
- TLS version checking
- Certificate key size verification
- Self-signed certificate detection

✅ **Infrastructure Analysis**
- Load balancer detection
- WAF identification
- Reverse proxy detection
- Server architecture analysis

✅ **Data Protection Scanning**
- Email address detection
- API key detection (potential leaks)
- AWS credential detection
- Private key detection
- Configuration file discovery

✅ **Port Intelligence Database**
- 40+ known port signatures
- Risk assessment per port
- Service-specific recommendations
- Dangerous ports flagged (23, 21, 135, 445, 3306, 5432, 6379, 27017, etc.)

✅ **Real-time Dashboard**
- Color-coded output
- Security scoring (0-100)
- Risk indicators
- Progress tracking

### Installation

```bash
pip install requests
# Built-in libraries used: ssl, socket, re, json, concurrent.futures
```

### Usage Examples

#### Audit Website URL
```bash
python web-stacks.py https://example.com
```

#### Audit IP Address
```bash
python web-stacks.py 192.168.1.1
```

#### Audit Hostname
```bash
python web-stacks.py example.com
```

#### Analyze with HTTP Only
```bash
python web-stacks.py http://example.com
```

### Output Categories

The tool produces a comprehensive report with sections:

1. **Basic Information**
   - URL/IP resolved
   - DNS resolution
   - Hostname reverse lookup

2. **Port Analysis**
   - Open ports detected
   - Service identification
   - Risk assessment per port
   - Security recommendations

3. **SSL/TLS Security**
   - Certificate validity
   - TLS version support
   - Cipher strength
   - Expiration date

4. **Security Headers**
   - Missing headers highlighted
   - Header compliance status
   - Security score

5. **Technology Stack**
   - Web server (Nginx, Apache, IIS)
   - Backend framework (Node.js, Python, Java)
   - Frontend framework (React, Vue)
   - CMS/Platform detected
   - Database system identified

6. **API Endpoints**
   - GraphQL endpoints
   - Swagger documentation
   - REST API discovery
   - Endpoint accessibility

7. **Authentication**
   - Login pages detected
   - Session management analysis
   - LDAP/OAuth detection

8. **WAF Detection**
   - Firewall signatures
   - Protection indicators
   - Bypass techniques identified

9. **Infrastructure**
   - Load balancer status
   - CDN detection
   - Proxy presence
   - Server architecture

10. **Data Exposure**
    - Exposed credentials
    - Email addresses
    - Configuration files
    - Accessible backups

### Dangerous Ports Reference

These ports pose significant security risks if exposed:

| Port | Service | Risk | Recommendation |
|------|---------|------|-----------------|
| 21 | FTP | Critical | Disable; use SFTP |
| 23 | Telnet | Critical | Disable immediately |
| 135 | MSRPC | High | Block externally |
| 445 | SMB | Critical | Block externally |
| 1433 | MSSQL | Critical | Never expose publicly |
| 3306 | MySQL | Critical | Use firewall/tunnel |
| 3389 | RDP | High | Restrict by IP, use VPN |
| 5432 | PostgreSQL | Critical | Use firewall/tunnel |
| 6379 | Redis | Critical | Require auth; firewall |
| 27017 | MongoDB | Critical | Require auth; firewall |

### Scoring System

- **90-100**: Excellent security posture
- **70-89**: Good, minor issues to address
- **50-69**: Fair, significant gaps exist
- **30-49**: Weak, critical vulnerabilities
- **0-29**: Critical risk, immediate action needed

---

## 🎯 Tool 3: Domain Recon Tool

**File:** `web-trafice-bot.py`

### Purpose

Advanced OSINT (Open-Source Intelligence) platform for comprehensive domain analysis. Combines multiple techniques to map infrastructure, discover assets, and identify attack surface.

### Key Features

✅ **Subdomain Enumeration**
- Built-in wordlist (750+ subdomains)
- DNS brute-force with socket resolution
- Certificate Transparency (CT) log parsing
- HackerTarget API integration
- Multi-threaded enumeration (50 workers)

✅ **DNS Intelligence**
- A, AAAA, MX, NS records
- TXT, CNAME, SOA records
- CAA, DMARC, SPF records
- Google DNS-over-HTTPS API
- Concurrent multi-record queries

✅ **Email Harvesting**
- Extract emails from pages
- Crawl contact/team pages
- Filter business vs freemail
- Remove noise domains (GitHub, CDN, etc.)
- Regex-based email detection

✅ **Geolocation Analysis**
- IP geolocation per subdomain
- Country identification
- Flag emoji display
- ISP/Organization lookup

✅ **WHOIS Intelligence**
- Domain registration info
- Registrant details
- Creation/expiry dates
- Nameserver information
- DNSSEC status
- Registrar identification

✅ **Technology Stack Detection**
- Frontend frameworks (React, Vue, Angular, Next.js)
- Backend frameworks (Node.js, Python, Java, Ruby)
- CMS platforms (WordPress, Shopify, Wix)
- Hosting providers (AWS, Google Cloud, Azure)
- Analytics services
- CDN services

✅ **Security Analysis**
- SSL/TLS certificate check
- DMARC/SPF/DKIM verification
- Email security assessment
- Security headers audit
- CVE vulnerability detection (headers)

✅ **Certificate Transparency**
- Parse crt.sh data
- Extract subdomains from CT logs
- Identify new domain registrations
- Track certificate history

✅ **Port Detection**
- Check common service ports
- Identify accessible services
- Port accessibility analysis

✅ **WHOIS Parser**
- Extract registrar info
- Parse creation dates
- Identify registrant organization
- Extract nameservers
- Detect DNSSEC usage

### Installation

```bash
pip install requests
# Built-in libraries used: socket, ssl, urllib, json, re, concurrent.futures
```

### Usage Examples

#### Full Domain Analysis
```bash
python web-trafice-bot.py example.com
```

#### Subdomain Enumeration Only
```bash
python web-trafice-bot.py example.com --subdomains-only
```

#### Email Harvesting
```bash
python web-trafice-bot.py example.com --emails-only
```

#### WHOIS Lookup
```bash
python web-trafice-bot.py example.com --whois-only
```

#### DNS Records
```bash
python web-trafice-bot.py example.com --dns-only
```

#### Quick Scan (No Subdomains)
```bash
python web-trafice-bot.py example.com --quick
```

### Subdomain Wordlist

Built-in wordlist includes common subdomains:

```
www, mail, ftp, smtp, pop, imap, webmail, remote, vpn
admin, panel, dashboard, cpanel, whm, plesk, phpmyadmin
api, api2, api3, graphql, webhook, swagger
dev, development, staging, test, testing, qa, uat, sandbox
prod, production, live, beta, alpha, preview, demo
app, mobile, m, web, static, assets, cdn
blog, news, media, gallery, shop, store, checkout
login, auth, sso, oauth, ldap
help, support, docs, wiki, kb, faq
status, monitor, metrics, grafana, kibana
db, database, mysql, postgres, mongodb, redis
files, upload, download, backup
secure, security, proxy
ns, dns, mx, email, exchange
cloud, aws, azure, gcp
jenkins, ci, cd, git, gitlab, github
jira, confluence, slack
wordpress, wp, v1, v2, v3
images, video, media, forum, community
affiliate, partner, crm, erp, hr
internal, intranet, extranet
(750+ total subdomains)
```

### Output Sections

1. **Domain Summary**
   - Registrant info
   - Registration dates
   - Registrar details

2. **DNS Records**
   - All record types
   - Nameservers
   - Mail servers
   - SPF/DMARC records

3. **Subdomains**
   - Found subdomains
   - IP addresses per subdomain
   - Geolocation
   - Service identification

4. **Email Harvesting**
   - Business emails (company domain)
   - External emails (found on pages)
   - Contact information

5. **Technology Stack**
   - Server software
   - Backend framework
   - Frontend framework
   - Hosting provider
   - Analytics services

6. **Security Assessment**
   - SSL/TLS status
   - Email security (DMARC/SPF)
   - Security headers
   - Overall risk score

7. **Infrastructure Map**
   - Architectural diagram
   - Service relationships
   - Data flow visualization

### API Rate Limits

| Source | Limit | Notes |
|--------|-------|-------|
| crt.sh | ~unlimited | Certificate transparency |
| HackerTarget | 100/day | Free tier |
| Google DNS | Very generous | DoH API |
| WHOIS | Varies | Per registry |

### Email Filtering

- **Excluded Freemail Providers**: Gmail, Yahoo, Outlook, Hotmail, AOL, ProtonMail, etc.
- **Excluded Noise Domains**: GitHub, Sentry.io, Cloudflare, jQuery, schema.org, etc.
- **Business Emails**: Prioritized over external contacts

---

## 📊 Tool 4: Web View Booster

**File:** `webview.py`

### Purpose

Lightweight traffic generation utility for testing page views, monitoring visit counts, and generating website traffic with configurable patterns.

### Key Features

✅ **Chrome Tab Automation**
- Opens tabs in Chrome browser
- Falls back to default browser if Chrome unavailable
- Cross-platform support (Windows, macOS, Linux)
- Staggered opening to appear natural

✅ **Configurable Timing**
- Minimum delay between opens (default: 5 seconds)
- Maximum delay between opens (default: 10 seconds)
- Random interval generation

✅ **Real-time Dashboard**
- Live view counter
- Progress bar with percentage
- Views-per-minute rate calculation
- Time elapsed tracking
- ETA calculation
- Next tab countdown

✅ **Statistics Collection**
- Track all opened URLs
- Timestamp per view
- Session duration
- Average rate
- Total views sent

✅ **Graceful Interruption**
- Keyboard interrupt handling (Ctrl+C)
- View count preservation on stop
- Summary report on exit

### Installation

```bash
pip install rich
```

### Browser Detection

Automatically detects Chrome on:
- Windows: `C:/Program Files/Google/Chrome/Application/chrome.exe`
- macOS: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- Linux: `google-chrome`, `chromium-browser`

Falls back to system default browser if Chrome not found.

### Usage Examples

#### Basic Usage (Default: 100 views, 5-10s intervals)
```bash
python webview.py https://example.com
```

#### Boost with 200 Views
```bash
python webview.py example.com --views 200
```

#### Custom Delays (1-3 seconds)
```bash
python webview.py example.com --min 1 --max 3
```

#### Shorter Interval (3-6 seconds)
```bash
python webview.py example.com --views 150 --min 3 --max 6
```

#### Longer Interval (10-20 seconds)
```bash
python webview.py example.com --views 50 --min 10 --max 20
```

#### Specify Views Only
```bash
python webview.py example.com -v 500
```

#### Short Notation
```bash
python webview.py example.com -v 100 -n 2 -x 5
```

### Command Line Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `URL` | - | STRING | Required | Target URL (http/https) |
| `--views` | `-v` | INT | 100 | Total views to send |
| `--min` | `-n` | INT | 5 | Minimum delay (seconds) |
| `--max` | `-x` | INT | 10 | Maximum delay (seconds) |

### Output Display

**Real-time Dashboard:**
```
🚀 Web View Booster — targeting https://example.com

Opening 100 tabs | delay 5–10s

🌐  URL              https://example.com
👁  Views Sent       45 / 100
📊  Progress         ████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 45.0%
⚡  Rate             72.5 views/min
⏱  Elapsed          00:00:37
🏁  ETA              00:00:23
⏳  Next tab in      3.2s
🔀  Interval         5–10 seconds
```

**Summary Report:**
```
✅ Session Summary
┌─────────────────────────────────┐
│ URL              example.com     │
│ Total Views      100             │
│ Total Time       01:23:45        │
│ Avg Rate         71.2 views/min  │
│ Interval Used    5–10 seconds    │
└─────────────────────────────────┘
```

### Input Flexibility

- Accept full URLs: `https://example.com`
- Accept without protocol: `example.com` (auto-adds https://)
- Accept without domain: Adds path to HTTPS URL

### Validation

- `--min` must be at least 1 second
- `--max` must be greater than or equal to `--min`
- URL validation with protocol detection

---

## 🔗 Integration Guide

### Workflow: Complete Reconnaissance

**Step 1: Domain Reconnaissance**
```bash
# Get domain info, subdomains, emails, whois
python web-trafice-bot.py target.com
```

**Step 2: IP Geolocation**
```bash
# Get geolocation of discovered subdomains' IPs
python iplist.py ip1 ip2 ip3 --export subdomains_geoip.json
```

**Step 3: Security Audit**
```bash
# Analyze main domain security
python web-stacks.py target.com > audit_report.txt
```

**Step 4: Traffic Generation (Optional)**
```bash
# Generate traffic to target if authorized
python webview.py target.com --views 100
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
```

### Automation Script

Create `recon.sh` for complete automated reconnaissance:

```bash
#!/bin/bash
DOMAIN=$1

echo "[*] Starting reconnaissance for $DOMAIN"

echo "[*] Step 1: Domain analysis..."
python web-trafice-bot.py $DOMAIN > domain_report.txt

echo "[*] Step 2: Security audit..."
python web-stacks.py $DOMAIN > security_audit.txt

echo "[*] Step 3: Summary report"
cat domain_report.txt security_audit.txt > final_report.txt

echo "[✓] Reconnaissance complete!"
```

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "ModuleNotFoundError: No module named 'requests'"

**Solution:**
```bash
pip install requests
```

#### 2. "ModuleNotFoundError: No module named 'rich'"

**Solution:**
```bash
pip install rich
```

#### 3. SSL Certificate Verification Failed

**Cause:** Firewall/proxy blocking
**Solution:** (Already handled in code with SSL verification disabled for safety)

#### 4. DNS Resolution Timeout

**Cause:** Network connectivity or DNS server issues
**Solution:**
```bash
# Try again with longer timeout
python web-trafice-bot.py domain.com --timeout 15
```

#### 5. Port Scanning Too Slow

**Cause:** Default timeout is high
**Solution:** Use IP analyzer instead on specific ports

#### 6. Chrome Not Found (webview.py)

**Solution:** 
- Install Chrome/Chromium
- Or let it fall back to default browser
- Verify path: `C:/Program Files/Google/Chrome/Application/chrome.exe`

#### 7. Rate Limited (429 errors)

**Cause:** Too many API requests too fast
**Solution:**
```bash
# Increase delay between requests
python iplist.py --file ips.txt --delay 2.0
```

#### 8. Database Locked Error

**Cause:** Two instances accessing cache simultaneously
**Solution:**
```bash
# Wait a few seconds or clear cache
python iplist.py --clear-cache
```

#### 9. API Provider Down

**Cause:** ipapi.co or other provider temporarily unavailable
**Solution:** Tool automatically tries fallback providers

#### 10. No Permission to Write Cache

**Cause:** File permissions issue
**Solution:**
```bash
# Manually set cache directory
mkdir -p ~/.iplist_cache
chmod 755 ~/.iplist_cache
```

### Performance Optimization

**For Large Batch Operations:**

```bash
# Reduce concurrency to avoid rate limits
python web-trafice-bot.py domain.com --threads 10

# Increase delays between API calls
python iplist.py --file 1000_ips.txt --delay 2.0

# Use progress tracking
python web-stacks.py domain.com --verbose
```

**Memory Management:**

```bash
# Process IPs in chunks
split -l 100 large_ip_list.txt part_
for part in part_*; do
  python iplist.py --file $part --export result_$part.json
done
```

---

## 📝 Output Examples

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
  "org": "GOOGLE",
  "timezone": "America/Los_Angeles",
  "is_vpn": false,
  "is_proxy": false,
  "provider": "ipapi.co"
}
```

### Domain Recon Output
```
DOMAIN RECON REPORT - example.com
═════════════════════════════════

📋 DOMAIN INFORMATION
Registrar: GoDaddy
Registered: 2015-03-14
Expires: 2026-03-14
Registrant: John Doe, Example Corp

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
2. Review tool-specific documentation
3. Check API provider status pages
4. Monitor network connectivity

### API Provider Resources

- **ipapi.co**: https://ipapi.co/
- **ip-api.com**: https://ip-api.com/docs
- **ipinfo.io**: https://ipinfo.io/
- **crt.sh**: https://crt.sh/
- **HackerTarget**: https://api.hackertarget.com/

### Related Tools

- Nmap (Port scanning)
- Shodan (IP/service search)
- Censys (Certificate search)
- SecurityTrails (DNS history)
- Whois CLI (Domain information)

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
| 2.0 | Mar 2026 | Enhanced IP tracker, security improvements |
| 1.5 | Feb 2026 | Added XML export, performance optimization |
| 1.0 | Jan 2026 | Initial release |

---

## 📄 License

Educational & Research Use Only  
For authorized security testing and learning purposes

---

**Last Updated:** March 22, 2026  
**Total Tools:** 4  
**Total Features:** 150+  
**Supported Platforms:** Windows, macOS, Linux
