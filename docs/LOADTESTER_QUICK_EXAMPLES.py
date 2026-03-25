#!/usr/bin/env python3
"""
QUICK START EXAMPLES - Load Tester

Copy and paste these commands to get started quickly!
"""

# ============================================================================
# 1. SINGLE API - 30 SECOND TEST (Simple Start)
# ============================================================================
# python loadtester.py https://api.example.com -c 10 -d 30


# ============================================================================
# 2. CONTINUOUS MODE - Keep hitting until Ctrl+C (Fire & Forget)
# ============================================================================
# python loadtester.py https://api.example.com --continuous -c 5


# ============================================================================
# 3. MULTIPLE APIs - Test 3 endpoints simultaneously
# ============================================================================
# python loadtester.py \
#   https://api.example.com/users \
#   https://api.example.com/products \
#   https://api.example.com/orders \
#   -c 5 -d 60


# ============================================================================
# 4. VERBOSE LOGGING - See every single request in real-time
# ============================================================================
# python loadtester.py https://api.example.com --continuous -c 3 --verbose
# Output: [HH:MM:SS] | W1 | [200] | 0.145s | https://...


# ============================================================================
# 5. POST REQUEST WITH JSON
# ============================================================================
# python loadtester.py https://api.example.com/submit \
#   -m POST \
#   --json '{"name":"test","value":123}' \
#   -c 10 -d 15


# ============================================================================
# 6. WITH AUTHORIZATION HEADER
# ============================================================================
# python loadtester.py https://api.example.com \
#   --header "Authorization: Bearer YOUR_TOKEN" \
#   --header "X-Custom: value" \
#   -c 20 -d 30


# ============================================================================
# 7. STRESS TEST (Find Breaking Point)
# ============================================================================
# python loadtester.py https://api.example.com --continuous -c 100 --verbose


# ============================================================================
# 8. GRADUAL LOAD INCREASE (Ramp-up over 30 seconds)
# ============================================================================
# python loadtester.py https://api.example.com \
#   -c 50 \
#   --ramp-time 30 \
#   -d 120


# ============================================================================
# 9. SAVE METRICS TO CSV FOR ANALYSIS
# ============================================================================
# python loadtester.py https://api.example.com \
#   -c 20 -d 60 \
#   --export metrics.csv


# ============================================================================
# 10. REAL-WORLD: Pakistan Real Estate API Test
# ============================================================================
# python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
#   -c 20 --continuous --verbose --export madadgaar_test.csv


# ============================================================================
# REAL WORLD SCENARIOS FOR YOUR USE CASE
# ============================================================================

# Scenario A: Quick health check (5 workers, 10 seconds)
# $ python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties -c 5 -d 10

# Scenario B: Standard load test (10 workers, 60 seconds)
# $ python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties -c 10 -d 60

# Scenario C: Heavy load test (50 workers, 120 seconds, save metrics)
# $ python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
#   -c 50 -d 120 --export heavy_load_test.csv

# Scenario D: Continuous monitoring (5 workers, real-time logs, Ctrl+C to stop)
# $ python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
#   --continuous -c 5 --verbose

# Scenario E: Multiple endpoints test (3 endpoints, 10 workers each)
# $ python loadtester.py \
#   https://api.madadgaar.com.pk/api/getAllProperties \
#   https://api.madadgaar.com.pk/api/getProperties?type=house \
#   https://api.madadgaar.com.pk/api/getProperties?type=apartment \
#   -c 10 -d 120

# Scenario F: Stress test with slow ramp-up (gradual increase, save results)
# $ python loadtester.py https://api.madadgaar.com.pk/api/getAllProperties \
#   -c 100 --ramp-time 30 -d 180 --export stress_test_results.csv --verbose
