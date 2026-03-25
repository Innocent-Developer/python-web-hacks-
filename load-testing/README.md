# 🔥 Load Testing Tools

Professional-grade async load tester for APIs with continuous monitoring, real-time logs, and multi-URL support.

## 📦 Files

### `loadtester.py`
Main async load tester script. Hits APIs repeatedly with detailed metrics.

**Features:**
- ✅ Continuous mode (run forever)
- ✅ Single or multiple URLs
- ✅ Real-time verbose logging
- ✅ Per-URL statistics
- ✅ Color-coded status indicators
- ✅ CSV export
- ✅ Custom headers & JSON payloads
- ✅ Ramp-up support

**Usage:**
```bash
# Single API, 30 seconds
python loadtester.py https://api.example.com -c 10 -d 30

# Continuous mode
python loadtester.py https://api.example.com --continuous -c 5

# Multiple APIs, real-time logs
python loadtester.py url1 url2 url3 -c 10 -d 60 --verbose
```

### `batch_loadtester.py`
Run multiple load tests from a JSON configuration file.

**Features:**
- ✅ JSON-based test configuration
- ✅ Run tests sequentially
- ✅ Perfect for automation

**Usage:**
```bash
# Generate sample config
python batch_loadtester.py

# Run tests from config
python batch_loadtester.py test_config.json
```

## 🚀 Quick Start Commands

### Health Check (5 seconds)
```bash
python loadtester.py https://api.example.com -c 5 -d 5
```

### Standard Load Test (60 seconds)
```bash
python loadtester.py https://api.example.com -c 20 -d 60
```

### Continuous Monitoring
```bash
python loadtester.py https://api.example.com --continuous -c 3 --verbose
```

### Stress Test (Find Breaking Point)
```bash
python loadtester.py https://api.example.com --continuous -c 100 --verbose
```

### Multi-Endpoint Comparison
```bash
python loadtester.py \
  https://api.example.com/endpoint1 \
  https://api.example.com/endpoint2 \
  -c 10 -d 120
```

### Save Metrics
```bash
python loadtester.py https://api.example.com -c 20 -d 60 --export metrics.csv
```

## 📖 Documentation

See `../docs/` for:
- **GETTING_STARTED.md** - 60-second quick start
- **README_LOADTESTER.md** - Complete overview
- **LOADTESTER_EXAMPLES.md** - 30+ real-world examples
- **UPGRADE_SUMMARY.md** - Feature details

## 🎯 Output Metrics

- **Total Requests** - Total number of requests sent
- **Success Rate** - Percentage of successful requests
- **RPS** - Requests per second
- **Latency** - Response time (average, P50, P90, P95, P99)
- **Per-URL Stats** - Separate metrics for each endpoint

## ⚙️ Command Reference

| Flag | Purpose |
|------|---------|
| `-c N` | Concurrent workers |
| `-d N` | Duration (seconds) |
| `-m METHOD` | HTTP method |
| `--continuous` | Run forever |
| `--verbose` | Show every request |
| `--export FILE` | Save to CSV |
| `--header "Key: Value"` | Custom header |
| `--json '...'` | JSON payload |
| `--interval N` | Delay between requests |

## 📊 Real-World Examples

**Monitor Pakistan Real Estate API:**
```bash
python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
  --continuous -c 10 --verbose
```

**Benchmark Multiple Services:**
```bash
python loadtester.py \
  https://service1.api.com/endpoint \
  https://service2.api.com/endpoint \
  -c 20 -d 300 --export benchmark.csv
```

**Find API Breaking Point:**
```bash
# Gradually increase load
for workers in 10 50 100 200; do
  python loadtester.py https://api.example.com -c $workers -d 60
done
```

## 💡 Tips

- Start with low concurrency (`-c 5`) before increasing
- Use `--verbose` only for debugging (noisy with high concurrency)
- Always test staging environment first, not production
- Export metrics for trend analysis and reporting
- Use `Ctrl+C` to stop continuous mode gracefully

---

**Status:** ✅ Production Ready
