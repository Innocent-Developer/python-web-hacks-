#!/usr/bin/env python3
"""
Batch Load Tester - Run multiple load tests sequentially or save for later.

This script allows you to:
1. Define multiple API endpoints in a JSON config
2. Run load tests on each one automatically
3. Combine results

Usage:
    python batch_loadtester.py                    # Generate sample config
    python batch_loadtester.py test_config.json   # Run tests from config
"""

import json
import subprocess
import sys
import os
from datetime import datetime


# Sample configuration
SAMPLE_CONFIG = {
    "tests": [
        {
            "name": "Real Estate API - Get All Properties",
            "url": "https://api.madadgaar.com.pk/api/getAllProperties",
            "method": "GET",
            "concurrency": 10,
            "duration": 30,
            "verbose": False,
            "export": "results/madadgaar_all_properties.csv"
        },
        {
            "name": "Real Estate API - Get Houses",
            "url": "https://api.madadgaar.com.pk/api/getProperties?type=house",
            "method": "GET",
            "concurrency": 10,
            "duration": 30,
            "verbose": False,
            "export": "results/madadgaar_houses.csv"
        },
        {
            "name": "Real Estate API - Get Apartments",
            "url": "https://api.madadgaar.com.pk/api/getProperties?type=apartment",
            "method": "GET",
            "concurrency": 10,
            "duration": 30,
            "verbose": False,
            "export": "results/madadgaar_apartments.csv"
        }
    ]
}


def create_sample_config(filename="test_config.json"):
    """Generate a sample configuration file"""
    with open(filename, "w") as f:
        json.dump(SAMPLE_CONFIG, f, indent=2)
    print(f"✅ Sample config created: {filename}")
    print("   Edit this file to add your own API endpoints and run:")
    print(f"   python batch_loadtester.py {filename}")


def load_config(filename):
    """Load configuration from JSON"""
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {filename}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON in {filename}")
        sys.exit(1)


def run_test(test_config):
    """Run a single load test"""
    name = test_config.get("name", test_config["url"])
    url = test_config["url"]
    method = test_config.get("method", "GET")
    concurrency = test_config.get("concurrency", 10)
    duration = test_config.get("duration", 60)
    verbose = test_config.get("verbose", False)
    export = test_config.get("export")
    headers = test_config.get("headers", {})
    json_data = test_config.get("json")
    data = test_config.get("data")

    print(f"\n{'=' * 80}")
    print(f"🔥 Running: {name}")
    print(f"{'=' * 80}")
    print(f"URL: {url}")
    print(f"Method: {method}")
    print(f"Concurrency: {concurrency}")
    print(f"Duration: {duration}s")

    # Build command
    cmd = ["python", "loadtester.py", url, "-c", str(concurrency), "-d", str(duration), "-m", method]

    # Add headers
    for key, value in headers.items():
        cmd.extend(["--header", f"{key}: {value}"])

    # Add JSON data
    if json_data:
        cmd.extend(["--json", json.dumps(json_data)])

    # Add form data
    if data:
        cmd.extend(["--data", data])

    # Add export
    if export:
        os.makedirs(os.path.dirname(export) or ".", exist_ok=True)
        cmd.extend(["--export", export])

    # Add verbose flag
    if verbose:
        cmd.append("--verbose")

    # Run the test
    result = subprocess.run(cmd)
    return result.returncode == 0


def run_batch_tests(config_file):
    """Run all tests from config"""
    config = load_config(config_file)

    tests = config.get("tests", [])
    if not tests:
        print("❌ No tests defined in config")
        sys.exit(1)

    print(f"\n🚀 Starting Batch Load Tests")
    print(f"📊 Total tests: {len(tests)}")
    print(f"⏱️  Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    results = []
    for i, test in enumerate(tests, 1):
        print(f"\n[{i}/{len(tests)}]", end=" ")
        success = run_test(test)
        results.append({
            "name": test.get("name", test["url"]),
            "success": success
        })

    # Summary
    print(f"\n\n{'=' * 80}")
    print("📊 BATCH TEST SUMMARY")
    print(f"{'=' * 80}")

    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful

    for r in results:
        status = "✅" if r["success"] else "❌"
        print(f"{status} {r['name']}")

    print(f"\n✅ Passed: {successful}/{len(results)}")
    print(f"❌ Failed: {failed}/{len(results)}")
    print(f"⏱️  Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


def main():
    if len(sys.argv) < 2:
        # Generate sample config if no argument provided
        print("Batch Load Tester")
        print("=" * 50)
        create_sample_config()
        return

    config_file = sys.argv[1]

    if config_file in ["-h", "--help", "-?"]:
        print("""
Batch Load Tester - Run multiple load tests

Usage:
    python batch_loadtester.py                    # Generate sample config
    python batch_loadtester.py config.json        # Run tests from config

Config file format (JSON):
{
    "tests": [
        {
            "name": "Test Name",
            "url": "https://api.example.com",
            "method": "GET",
            "concurrency": 10,
            "duration": 30,
            "verbose": false,
            "export": "results/test.csv"
        }
    ]
}
        """)
        return

    run_batch_tests(config_file)


if __name__ == "__main__":
    main()
