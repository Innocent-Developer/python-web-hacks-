# 🔥 Load Tester - Enhanced Version

A powerful, lightweight **async load tester** for APIs with continuous monitoring, real-time logs, and multi-URL support.

## 🚀 Quick Start

### Single URL (10 seconds)
```bash
python loadtester.py https://api.example.com/endpoint -c 10 -d 10
```

### Single URL (Continuous mode - infinite)
```bash
python loadtester.py https://api.example.com/endpoint --continuous -c 5
```

### Multiple URLs (test different endpoints simultaneously)
```bash
python loadtester.py \
  https://api.example.com/users \
  https://api.example.com/products \
  https://api.example.com/orders \
  -c 5 -d 30
```

### Real-time verbose logging
```bash
python loadtester.py https://api.example.com --continuous -c 3 --verbose
```

---

## 📋 Usage Patterns

### 1️⃣ **Basic Single API Load Test**
Test one endpoint for 30 seconds with 20 concurrent workers:
```bash
python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties -c 20 -d 30
```
**Output shows:**
- Total requests sent
- Success/Failure counts
- Response time percentiles (P50, P90, P95, P99)
- Average latency

---

### 2️⃣ **Continuous Mode - Run Until You Stop**
Hit the API continuously (breaks only on Ctrl+C):
```bash
python loadtester.py https://api.example.com --continuous -c 5
```

---

### 3️⃣ **Multiple APIs - Compare Performance**
Test multiple endpoints and get separate stats for each:
```bash
python loadtester.py \
  https://api.example.com/fast-endpoint \
  https://api.example.com/slow-endpoint \
  https://api.example.com/auth-endpoint \
  -c 5 -d 60 --verbose
```

**Output includes:**
- Per-URL statistics
- Success rate per endpoint
- Individual latency metrics

---

### 4️⃣ **Verbose Real-time Logs**
See EVERY request in real-time with timestamps:
```bash
python loadtester.py https://api.example.com --continuous -c 2 --verbose
```

**Each line shows:**
```
09:15:30 | W1 | [200] | 0.145s | https://api.example.com/endpoint
09:15:30 | W2 | [200] | 0.152s | https://api.example.com/endpoint
```
- `09:15:30` = Timestamp
- `W1/W2` = Worker ID
- `[200]` = HTTP Status (color-coded: Green=2xx, Blue=3xx, Yellow=4xx, Red=5xx)
- `0.145s` = Response time
- URL = Target endpoint

---

### 5️⃣ **POST Requests with JSON Data**
```bash
python loadtester.py https://api.example.com/submit \
  -m POST \
  --json '{"name":"test","value":123}' \
  -c 10 -d 15
```

---

### 6️⃣ **Custom Headers**
```bash
python loadtester.py https://api.example.com \
  --header "Authorization: Bearer token123" \
  --header "X-Custom-Header: value" \
  -c 5 -d 20
```

---

### 7️⃣ **Ramp-up Period**
Gradually increase load over 10 seconds instead of starting instantly:
```bash
python loadtester.py https://api.example.com \
  -c 50 \
  --ramp-time 10 \
  -d 60
```

---

### 8️⃣ **Export Metrics to CSV**
Save all metrics for later analysis:
```bash
python loadtester.py https://api.example.com \
  -c 10 -d 30 \
  --export metrics.csv
```

---

### 9️⃣ **Slow Down Requests (add delay between requests)**
```bash
python loadtester.py https://api.example.com \
  -c 5 \
  --interval 0.5 \
  -d 30
```
Each worker will wait 0.5 seconds between requests.

---

### 🔟 **Custom Live Stats Display Interval**
Update stats display every 20 seconds instead of 10:
```bash
python loadtester.py https://api.example.com \
  --continuous \
  -c 5 \
  --display-interval 20
```

---

## 🎯 Real-World Scenarios

### Scenario 1: Load Test Your Production API (with auth)
```bash
python loadtester.py https://api.yourcompany.com/v1/data \
  --header "Authorization: Bearer YOUR_TOKEN" \
  -c 50 \
  -d 60 \
  --verbose \
  --export production_load_test.csv
```

---

### Scenario 2: Compare Three Different Endpoints
```bash
python loadtester.py \
  https://api.example.com/endpoint1 \
  https://api.example.com/endpoint2 \
  https://api.example.com/endpoint3 \
  -c 10 \
  -d 120 \
  --display-interval 15
```

The final report will show:
- Overall statistics
- **Per-URL Statistics** with success rate and individual latency metrics

---

### Scenario 3: Stress Test (continuous mode)
```bash
python loadtester.py https://api.example.com --continuous -c 100
```
Run until the API breaks or you press Ctrl+C. Perfect for finding breaking points!

---

### Scenario 4: POST API with Payload
```bash
python loadtester.py https://api.example.com/submit \
  -m POST \
  --json '{"email":"test@example.com","age":25}' \
  -c 20 \
  -d 30
```

---

## 📊 Understanding the Report

### Final Report Example:
```
════════════════════════════════════════════════════════════════════════════════
📊 FINAL REPORT
════════════════════════════════════════════════════════════════════════════════

Total Requests: 1500
Success: 1485
Failed: 15
Elapsed Time: 30.5s
Overall RPS: 49.18
Avg Latency: 0.2145s
P50: 0.1823s (50th percentile)
P90: 0.3456s (90th percentile)  ← 90% of requests below this
P95: 0.4128s (95th percentile)  ← 95% of requests below this
P99: 0.6789s (99th percentile)  ← 99% of requests below this

────────────────────────────────────────────────────────────────────────────────
Per-URL Statistics
────────────────────────────────────────────────────────────────────────────────

https://api.example.com/fast
  Requests: 750 | Success: 745 | Failed: 5 (99.3%)
  Avg Latency: 0.1523s | P95: 0.2456s

https://api.example.com/slow
  Requests: 750 | Success: 740 | Failed: 10 (98.7%)
  Avg Latency: 0.2767s | P95: 0.5234s
```

---

## ⚙️ Command Line Reference

| Flag | Purpose | Example |
|------|---------|---------|
| `-c, --concurrency` | Number of workers per URL | `-c 50` |
| `-d, --duration` | Test duration (seconds) | `-d 60` |
| `-m, --method` | HTTP method | `-m POST` |
| `-t, --timeout` | Request timeout | `-t 10` |
| `--interval` | Delay between requests | `--interval 0.5` |
| `--ramp-time` | Gradual ramp-up period | `--ramp-time 10` |
| `--display-interval` | Stats display frequency | `--display-interval 20` |
| `--json` | JSON payload | `--json '{"key":"value"}'` |
| `--data` | Form data | `--data 'key=value'` |
| `--header` | Custom headers | `--header "Auth: token"` |
| `--export` | Export to CSV | `--export results.csv` |
| `--continuous` | Run forever | `--continuous` |
| `--verbose` | Show every request | `--verbose` |
| `--insecure` | Skip SSL verification | `--insecure` |

---

## 💡 Tips & Tricks

### Tip 1: Monitor API in Real-Time
```bash
# Verbose mode + low update interval = real-time monitoring
python loadtester.py https://api.example.com --continuous -c 5 --verbose
```

### Tip 2: Stress Test Multiple Endpoints
```bash
# Test 3 endpoints simultaneously with 20 workers each (60 total)
python loadtester.py url1 url2 url3 -c 20 -d 120
```

### Tip 3: Gradually Increase Load
```bash
# Start slow, reach 100 workers over 30 seconds
python loadtester.py https://api.example.com -c 100 --ramp-time 30 -d 120
```

### Tip 4: Test API Rate Limiting
```bash
# Continuous requests to see how API responds under pressure
python loadtester.py https://api.example.com --continuous -c 50 --verbose
```

### Tip 5: Save Results for Later
```bash
# Export metrics and review analysis later
python loadtester.py https://api.example.com -c 50 -d 60 --export test_results.csv
# Now analyze test_results.csv in Excel or Python
```

---

## 🔧 Troubleshooting

**Q: Getting "Too Many Requests" (429)?**
- A: The API has rate limiting. Use `--interval 0.5` to add delays between requests.

**Q: Getting "Connection Timeout"?**
- A: Increase timeout: `-t 30` for 30-second timeout

**Q: Want more realistic delays?**
- A: Add an interval: `--interval 0.1` adds 100ms between each request per worker

**Q: Script freezing?**
- A: Press `Ctrl+C` to stop anytime. In continuous mode, this gracefully exits.

---

## 🎓 Example Commands for Your Use Case

```bash
# Test your Pakistan real estate API
python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
  -c 10 --continuous --verbose

# Test with multiple property types
python loadtester.py \
  https://api.madadgaar.com.pk/api/getAllProperties \
  https://api.madadgaar.com.pk/api/getProperties?type=house \
  https://api.madadgaar.com.pk/api/getProperties?type=apartment \
  -c 5 -d 120

# Export performance metrics
python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
  -c 20 -d 60 --export api_performance.csv --verbose
```

---

## ✨ Features

✅ **Async/Concurrency** - Hit multiple endpoints simultaneously  
✅ **Real-time Logs** - See every request with status and latency  
✅ **Multi-URL Support** - Test multiple endpoints at once  
✅ **Per-URL Stats** - Compare performance across endpoints  
✅ **Continuous Mode** - Run indefinitely until you stop  
✅ **Percentile Latency** - P50, P90, P95, P99 metrics  
✅ **Post/Get Support** - Test any HTTP method  
✅ **Export CSV** - Save all metrics for analysis  
✅ **Custom Headers** - Add authorization, custom headers  
✅ **Colored Output** - Easy-to-read terminal output  
✅ **Ramp-up** - Gradually increase load  

---

## 📝 License

FREE to use and modify!
