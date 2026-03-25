🚀 GETTING STARTED - Load Tester Enhanced Edition
================================================

## ⚡ 60-Second Quick Start

### Run Your First Test:
```bash
python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties -c 5 -d 10
```

You'll see:
- Real-time status updates
- Final report with success rate and latency metrics

That's it! You just ran a load test!

---

## 🎯 Common Commands

### 1. Monitor API Continuously
```bash
python loadtester.py https://api.example.com --continuous -c 3
```
Keeps hitting the API forever. Press Ctrl+C to stop.

### 2. See Every Request
```bash
python loadtester.py https://api.example.com --verbose -c 2 -d 20
```
Shows each request with timestamp, status code, and latency.

### 3. Test Multiple APIs
```bash
python loadtester.py \
  https://api.example.com/endpoint1 \
  https://api.example.com/endpoint2 \
  -c 5 -d 30
```
Compare performance across endpoints.

### 4. Stress Test (Find Breaking Point)
```bash
python loadtester.py https://api.example.com --continuous -c 100
```
Start with 100 concurrent workers and watch when it breaks.

### 5. Save Results for Analysis
```bash
python loadtester.py https://api.example.com -c 20 -d 60 --export results.csv
```
Exports metrics to CSV for detailed analysis.

---

## 📖 Full Documentation

- **UPGRADE_SUMMARY.md** - Overview of all new features
- **LOADTESTER_EXAMPLES.md** - Comprehensive usage guide with real-world scenarios
- **LOADTESTER_QUICK_EXAMPLES.py** - Copy/paste ready examples

---

## 🎓 What You Can Do Now

✅ Hit single or multiple APIs  
✅ Run continuous tests (no duration limit)  
✅ Monitor in real-time with verbose logging  
✅ Compare performance across endpoints  
✅ Export results for analysis  
✅ Test with custom headers and JSON payloads  
✅ Gradually ramp up load over time  
✅ Stress test to find breaking points  

---

## 💡 Pro Tip

Start small with `--verbose` to understand the tool:
```bash
python loadtester.py https://api.example.com --verbose -c 2 -d 10
```

Watch the output carefully to see how `--verbose` mode shows every request.

---

## 🆘 Need Help?

- See all options: `python loadtester.py -h`
- Read examples: Open `LOADTESTER_EXAMPLES.md`
- Full guide: Open `UPGRADE_SUMMARY.md`

---

Happy testing! 🎉
