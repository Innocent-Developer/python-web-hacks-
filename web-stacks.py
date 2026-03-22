#!/usr/bin/env python3
"""
Web Analyzer v2 - Advanced Website & Server Security Auditor
Supports: URLs, IP addresses, VPS/server analysis
Usage: python web_analyzer_v2.py <url_or_ip>
"""

import sys, re, ssl, socket, json, struct
import urllib.request, urllib.error, urllib.parse
from html.parser import HTMLParser
from datetime import datetime
import concurrent.futures
import time

# ─────────────────────────────────────────────
# Colors
# ─────────────────────────────────────────────
class C:
    RESET="\033[0m"; BOLD="\033[1m"; DIM="\033[2m"
    RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"
    CYAN="\033[96m"; MAGENTA="\033[95m"; BLUE="\033[94m"
    GRAY="\033[90m"; WHITE="\033[97m"; ORANGE="\033[38;5;208m"
    BG_RED="\033[41m"; BG_GREEN="\033[42m"

def banner():
    print(f"""{C.CYAN}{C.BOLD}
  ██╗    ██╗███████╗██████╗      █████╗ ███╗   ██╗ █████╗ ██╗  ██╗   ██╗███████╗███████╗██████╗
  ██║    ██║██╔════╝██╔══██╗    ██╔══██╗████╗  ██║██╔══██╗██║  ╚██╗ ██╔╝╚══███╔╝██╔════╝██╔══██╗
  ██║ █╗ ██║█████╗  ██████╔╝    ███████║██╔██╗ ██║███████║██║   ╚████╔╝   ███╔╝ █████╗  ██████╔╝
  ██║███╗██║██╔══╝  ██╔══██╗    ██╔══██║██║╚██╗██║██╔══██║██║    ╚██╔╝   ███╔╝  ██╔══╝  ██╔══██╗
  ╚███╔███╔╝███████╗██████╔╝    ██║  ██║██║ ╚████║██║  ██║███████╗██║   ███████╗███████╗██║  ██║
   ╚══╝╚══╝ ╚══════╝╚═════╝     ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝   ╚══════╝╚══════╝╚═╝  ╚═╝
{C.RESET}{C.GRAY}  v2.0  ·  URL / IP / VPS / Server  ·  Full Stack Security Audit{C.RESET}
{C.GRAY}  ══════════════════════════════════════════════════════════════{C.RESET}
""")

def section(title, icon="◆"):
    print(f"\n{C.BOLD}{C.CYAN}{icon}  {title}{C.RESET}")
    print(f"{C.GRAY}{'─'*64}{C.RESET}")

def ok(msg):     print(f"  {C.GREEN}✔{C.RESET}  {msg}")
def warn(msg):   print(f"  {C.YELLOW}⚠{C.RESET}  {msg}")
def bad(msg):    print(f"  {C.RED}✘{C.RESET}  {C.RED}{msg}{C.RESET}")
def crit(msg):   print(f"  {C.BG_RED}{C.WHITE} CRITICAL {C.RESET}  {C.RED}{C.BOLD}{msg}{C.RESET}")
def info(msg):   print(f"  {C.BLUE}→{C.RESET}  {msg}")
def item(msg):   print(f"  {C.GRAY}│{C.RESET}  {msg}")
def subhead(msg):print(f"\n  {C.MAGENTA}{C.BOLD}▸ {msg}{C.RESET}")

# ─────────────────────────────────────────────
# Input Detection: URL vs IP
# ─────────────────────────────────────────────
def is_ip(s):
    parts = s.split(".")
    if len(parts)==4:
        try:
            return all(0<=int(p)<=255 for p in parts)
        except: pass
    return False

def normalize_input(raw):
    raw = raw.strip()
    # Remove protocol for hostname extraction
    stripped = re.sub(r'^https?://', '', raw)
    host = stripped.split("/")[0].split(":")[0]
    
    if is_ip(host):
        # IP input — try https first, fall back to http
        return {
            "url_https": f"https://{stripped}",
            "url_http":  f"http://{stripped}",
            "host":      host,
            "ip":        host,
            "is_ip":     True,
            "scheme":    "https"
        }
    else:
        if not raw.startswith("http"):
            raw = "https://" + raw
        parsed = urllib.parse.urlparse(raw)
        return {
            "url_https": raw,
            "url_http":  raw.replace("https://","http://"),
            "host":      parsed.netloc or host,
            "ip":        None,
            "is_ip":     False,
            "scheme":    parsed.scheme
        }

# ─────────────────────────────────────────────
# DNS Resolution
# ─────────────────────────────────────────────
def dns_resolve(host):
    result = {"ips": [], "hostname": host, "ptr": None}
    try:
        infos = socket.getaddrinfo(host, None)
        result["ips"] = list(dict.fromkeys(i[4][0] for i in infos))
    except Exception as e:
        result["error"] = str(e)
    # Reverse DNS
    if result["ips"]:
        try:
            result["ptr"] = socket.gethostbyaddr(result["ips"][0])[0]
        except: pass
    return result

# ─────────────────────────────────────────────
# Port Scanner (TCP connect)
# ─────────────────────────────────────────────
PORT_DB = {
    21:   ("FTP",         "File transfer – often unencrypted. Disable if unused."),
    22:   ("SSH",         "Secure Shell – ensure key-only auth, disable root login."),
    23:   ("Telnet",      "INSECURE – plaintext protocol. Should be disabled immediately."),
    25:   ("SMTP",        "Mail transfer – ensure TLS required, restrict to authenticated users."),
    53:   ("DNS",         "DNS resolver – restrict recursion to internal IPs only."),
    80:   ("HTTP",        "Unencrypted web – redirect all to HTTPS."),
    110:  ("POP3",        "Mail retrieval – use only with TLS."),
    111:  ("RPC",         "Remote Procedure Call – restrict or disable externally."),
    135:  ("MSRPC",       "Windows RPC – block externally."),
    139:  ("NetBIOS",     "Windows file sharing – block externally."),
    143:  ("IMAP",        "Mail access – use only with TLS."),
    161:  ("SNMP",        "Network mgmt – use SNMPv3 with auth, restrict access."),
    389:  ("LDAP",        "Directory service – use LDAPS (636) instead."),
    443:  ("HTTPS",       "Encrypted web – good. Ensure TLS 1.2+."),
    445:  ("SMB",         "Windows file sharing – block externally, ransomware target."),
    465:  ("SMTPS",       "Encrypted mail – good."),
    587:  ("SMTP/TLS",    "Mail submission – good if auth required."),
    636:  ("LDAPS",       "Encrypted LDAP – good."),
    993:  ("IMAPS",       "Encrypted IMAP – good."),
    995:  ("POP3S",       "Encrypted POP3 – good."),
    1433: ("MSSQL",       "SQL Server – NEVER expose publicly. Use firewall rules."),
    1521: ("Oracle DB",   "Oracle database – NEVER expose publicly."),
    2082: ("cPanel HTTP", "cPanel – use HTTPS (2083) only."),
    2083: ("cPanel HTTPS","cPanel admin – restrict by IP."),
    2086: ("WHM HTTP",    "WHM – use HTTPS (2087) only."),
    2087: ("WHM HTTPS",   "WHM admin – restrict by IP."),
    3000: ("Dev Server",  "Node/dev server – should not be exposed in production."),
    3306: ("MySQL",       "Database – NEVER expose publicly. Use firewall/SSH tunnel."),
    3389: ("RDP",         "Remote Desktop – high risk. Restrict by IP, use VPN."),
    4444: ("Metasploit",  "⚠ Known attacker/backdoor port – investigate immediately."),
    5000: ("Dev/Flask",   "Dev server – should not be exposed in production."),
    5432: ("PostgreSQL",  "Database – NEVER expose publicly. Use firewall."),
    5900: ("VNC",         "Remote desktop – restrict by IP, use VPN."),
    5984: ("CouchDB",     "NoSQL database – NEVER expose without auth."),
    6379: ("Redis",       "Cache/DB – NEVER expose publicly without auth. Critical risk."),
    6443: ("K8s API",     "Kubernetes API – restrict to trusted IPs only."),
    7001: ("WebLogic",    "Oracle WebLogic – known RCE vulnerabilities, patch immediately."),
    8080: ("HTTP Alt",    "Alternate web – check if dev/admin, ensure auth."),
    8081: ("HTTP Alt",    "Alternate web – check if dev/admin, ensure auth."),
    8443: ("HTTPS Alt",   "Alternate HTTPS – check purpose."),
    8888: ("Jupyter/Dev", "Jupyter Notebook or dev server – restrict access."),
    9200: ("Elasticsearch","DB – NEVER expose publicly. Critical data leak risk."),
    9300: ("Elasticsearch","Elasticsearch cluster – restrict to internal network."),
    27017:("MongoDB",     "Database – NEVER expose publicly. Thousands of breaches."),
    27018:("MongoDB",     "MongoDB shard – restrict to internal network."),
    28017:("MongoDB HTTP","MongoDB HTTP – disable this interface entirely."),
}

DANGEROUS_PORTS = {23, 21, 135, 139, 445, 1433, 3306, 3389, 5432, 5900,
                   6379, 9200, 27017, 4444, 7001, 28017, 5984}

def scan_port(host, port, timeout=1.5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except: return False

def scan_ports(host):
    open_ports = []
    ports = list(PORT_DB.keys())
    # Add extra common high ports
    extra = [8000,8008,8181,9090,9999,10000,10250,11211,15672,50070]
    all_ports = sorted(set(ports + extra))
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=60) as ex:
        futures = {ex.submit(scan_port, host, p): p for p in all_ports}
        for f in concurrent.futures.as_completed(futures):
            p = futures[f]
            if f.result():
                open_ports.append(p)
    return sorted(open_ports)

# ─────────────────────────────────────────────
# Banner Grabbing
# ─────────────────────────────────────────────
def grab_banner(host, port, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            try:
                data = s.recv(1024)
                return data.decode("utf-8", errors="replace").strip()[:200]
            except: return ""
    except: return ""

def grab_ssh_version(host, timeout=3):
    return grab_banner(host, 22, timeout)

def grab_ftp_banner(host, timeout=3):
    return grab_banner(host, 21, timeout)

# ─────────────────────────────────────────────
# Firewall Detection
# ─────────────────────────────────────────────
def detect_firewall(headers, body, open_ports, host):
    clues = []
    indicators = []
    
    # WAF detection from headers
    waf_patterns = {
        "Cloudflare WAF":     ["cf-ray", "cf-cache-status", "__cfduid", "cloudflare"],
        "AWS WAF":            ["x-amzn-requestid", "x-amz-cf-id", "x-cache.*cloudfront"],
        "Sucuri WAF":         ["x-sucuri-id", "sucuri"],
        "Imperva/Incapsula":  ["x-iinfo", "incap_ses", "visid_incap"],
        "Akamai WAF":         ["x-check-cacheable", "akamai"],
        "F5 BIG-IP":          ["bigipserver", "f5_sviehlo"],
        "ModSecurity":        ["mod_security", "modsec"],
        "Barracuda WAF":      ["barra_counter_session"],
        "Fortiweb":           ["fortiwafsid"],
        "Nginx WAF":          ["nginx"],
        "Varnish Cache":      ["x-varnish", "via.*varnish"],
    }
    
    combined = " ".join(f"{k}:{v}" for k,v in headers.items()).lower() + " " + body[:3000].lower()
    
    for waf, patterns in waf_patterns.items():
        for p in patterns:
            if re.search(p, combined, re.IGNORECASE):
                clues.append(waf)
                break
    
    # Check for typical WAF blocking responses
    if any(kw in body[:5000].lower() for kw in ["access denied", "blocked", "security check", "captcha", "ddos"]):
        indicators.append("WAF blocking page detected")
    
    # Port-based firewall inference
    db_ports_open = [p for p in [3306,5432,27017,6379,9200,1433] if p in open_ports]
    if not db_ports_open:
        indicators.append("Database ports filtered (firewall likely active)")
    
    if 22 in open_ports and 23 not in open_ports:
        indicators.append("Telnet blocked (good firewall practice)")
    
    return clues, indicators

# ─────────────────────────────────────────────
# API Security Detection
# ─────────────────────────────────────────────
API_PATHS = [
    "/api", "/api/v1", "/api/v2", "/api/v3",
    "/graphql", "/graphiql", "/playground",
    "/swagger", "/swagger-ui.html", "/swagger-ui/",
    "/api-docs", "/openapi.json", "/openapi.yaml",
    "/redoc", "/.well-known/openapi",
    "/api/users", "/api/user", "/api/admin",
    "/api/config", "/api/debug", "/api/health",
    "/api/status", "/api/version", "/api/info",
    "/v1", "/v2", "/v3",
    "/rest", "/rest/api/2",
    "/wp-json/wp/v2/users",
    "/wp-json/wp/v2/posts",
]

def probe_api(base_url):
    found = []
    base = base_url.rstrip("/")
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    def _check(path):
        url = base + path
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5, context=ctx) as r:
                ct = r.headers.get("Content-Type","")
                body = r.read(512).decode("utf-8","replace")
                auth_hdr = r.headers.get("WWW-Authenticate","")
                return {"path":path,"status":r.status,"content_type":ct,
                        "auth":bool(auth_hdr),"sample":body[:120]}
        except urllib.error.HTTPError as e:
            if e.code in (401,403):
                return {"path":path,"status":e.code,"content_type":"","auth":True,"sample":""}
            if e.code == 200:
                return {"path":path,"status":200,"content_type":"","auth":False,"sample":""}
        except: pass
        return None
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        futures = {ex.submit(_check, p): p for p in API_PATHS}
        for f in concurrent.futures.as_completed(futures):
            r = f.result()
            if r:
                found.append(r)
    return sorted(found, key=lambda x: x["path"])

# ─────────────────────────────────────────────
# Backend / Server Fingerprinting
# ─────────────────────────────────────────────
BACKEND_PATTERNS = {
    # Web servers
    "Nginx":        [r"nginx", r"server: nginx"],
    "Apache":       [r"apache", r"server: apache"],
    "IIS":          [r"microsoft-iis", r"iis/"],
    "LiteSpeed":    [r"litespeed"],
    "Caddy":        [r"caddy"],
    "Gunicorn":     [r"gunicorn"],
    "uWSGI":        [r"uwsgi"],
    "Tomcat":       [r"apache-coyote", r"tomcat"],
    "Jetty":        [r"jetty"],
    "WEBrick":      [r"webrick"],
    # Languages
    "PHP":          [r"x-powered-by: php", r"\.php", r"PHPSESSID"],
    "Python":       [r"python", r"django", r"flask", r"wsgi"],
    "Node.js":      [r"x-powered-by: express", r"node\.js"],
    "Java":         [r"jsessionid", r"java", r"j_spring"],
    "Ruby":         [r"x-powered-by: phusion passenger", r"rack"],
    "Go":           [r"go-http", r"gorilla"],
    ".NET":         [r"x-aspnet", r"x-powered-by: asp\.net", r"__viewstate"],
    # Databases (via error messages or headers)
    "MySQL":        [r"mysql", r"you have an error in your sql"],
    "PostgreSQL":   [r"postgresql", r"pg_"],
    "MongoDB":      [r"mongodb", r"bson"],
    "Redis":        [r"redis"],
    "SQLite":       [r"sqlite"],
    # Reverse proxies / CDN
    "Cloudflare":   [r"cf-ray", r"cloudflare"],
    "Nginx Proxy":  [r"x-forwarded-for", r"via: nginx"],
    "HAProxy":      [r"haproxy"],
    "Varnish":      [r"x-varnish", r"via.*varnish"],
}

def fingerprint_backend(body, headers):
    found = []
    combined = " ".join(f"{k}:{v}" for k,v in headers.items()) + " " + body[:5000]
    for tech, patterns in BACKEND_PATTERNS.items():
        for p in patterns:
            if re.search(p, combined, re.IGNORECASE):
                found.append(tech)
                break
    return list(dict.fromkeys(found))

# ─────────────────────────────────────────────
# Data Protection Checks
# ─────────────────────────────────────────────
def check_data_protection(body, headers, url):
    issues = []
    good   = []
    
    # HTTPS check
    if url.startswith("https://"):
        good.append("Site served over HTTPS (data in transit encrypted)")
    else:
        issues.append(("CRITICAL", "No HTTPS", "All data transmitted in plaintext. Install SSL/TLS immediately."))
    
    # HSTS
    hsts = headers.get("Strict-Transport-Security","")
    if "max-age" in hsts:
        good.append(f"HSTS enabled: {hsts[:60]}")
        if "includesubdomains" in hsts.lower():
            good.append("HSTS includes subdomains")
        if "preload" in hsts.lower():
            good.append("HSTS preload enabled")
    else:
        issues.append(("HIGH","No HSTS header","Browsers may allow HTTP connections. Add Strict-Transport-Security."))
    
    # Sensitive data in HTML
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, body)
    if emails:
        issues.append(("MEDIUM", f"Email addresses exposed in HTML ({len(emails)} found)",
                       "Obfuscate emails or use contact forms to prevent harvesting."))
    
    # Private keys / tokens in HTML
    secret_patterns = [
        (r'(?:api[_-]?key|apikey)\s*[:=]\s*["\']?([A-Za-z0-9_\-]{16,})', "API key"),
        (r'(?:secret|token)\s*[:=]\s*["\']?([A-Za-z0-9_\-]{20,})',       "Secret/Token"),
        (r'(?:password|passwd|pwd)\s*[:=]\s*["\']?([^\s"\'<>]{6,})',      "Password"),
        (r'-----BEGIN (?:RSA )?PRIVATE KEY-----',                          "Private Key"),
        (r'(?:aws_access_key_id|AKIA)[A-Z0-9]{16}',                       "AWS Key"),
        (r'ghp_[A-Za-z0-9]{36}',                                           "GitHub Token"),
        (r'sk-[A-Za-z0-9]{32,}',                                           "OpenAI/Stripe Key"),
    ]
    for pattern, label in secret_patterns:
        if re.search(pattern, body, re.IGNORECASE):
            issues.append(("CRITICAL", f"{label} potentially exposed in page source",
                           f"Immediately remove {label} from frontend code. Store secrets server-side only."))
    
    # Directory listing
    if re.search(r'Index of /', body) or re.search(r'<title>Index of', body, re.IGNORECASE):
        issues.append(("HIGH", "Directory listing enabled",
                       "Disable directory listing in server config. Add 'Options -Indexes' (Apache) or 'autoindex off' (Nginx)."))
    else:
        good.append("No directory listing detected")
    
    # Error info leakage
    error_patterns = [r'stack trace', r'debug mode', r'traceback', r'exception in thread',
                      r'syntax error', r'sql syntax', r'mysql error', r'ORA-\d{5}',
                      r'Warning: .*\bPHP\b', r'Parse error:']
    for ep in error_patterns:
        if re.search(ep, body, re.IGNORECASE):
            issues.append(("HIGH", "Server error/debug information leaked in response",
                           "Disable debug mode in production. Use custom error pages."))
            break
    else:
        good.append("No debug/error info leaked in response")
    
    # Mixed content
    if url.startswith("https://") and re.search(r'src=["\']http://', body):
        issues.append(("MEDIUM","Mixed content (HTTP resources on HTTPS page)",
                       "Update all resource URLs to HTTPS or protocol-relative (//example.com/...)."))
    
    # Content-Type
    ct = headers.get("Content-Type","")
    if "text/html" in ct and "charset" not in ct.lower():
        issues.append(("LOW","Content-Type missing charset declaration",
                       "Add charset: Content-Type: text/html; charset=UTF-8"))
    
    # Referrer Policy
    rp = headers.get("Referrer-Policy","")
    if not rp:
        issues.append(("MEDIUM","No Referrer-Policy header",
                       "Add: Referrer-Policy: strict-origin-when-cross-origin"))
    
    # Feature / Permissions policy
    pp = headers.get("Permissions-Policy", headers.get("Feature-Policy",""))
    if not pp:
        issues.append(("LOW","No Permissions-Policy header",
                       "Add: Permissions-Policy: geolocation=(), camera=(), microphone=()"))
    else:
        good.append(f"Permissions-Policy set: {pp[:60]}")
    
    return issues, good

# ─────────────────────────────────────────────
# Authentication & Session Checks
# ─────────────────────────────────────────────
def check_auth(body, headers, open_ports, cookies):
    issues = []
    good   = []
    
    # Admin interfaces exposed
    admin_keywords = ["phpmyadmin", "adminer", "pgadmin", "kibana", "grafana",
                      "jenkins", "sonarqube", "portainer", "rancher", "vault"]
    for kw in admin_keywords:
        if kw in body.lower():
            issues.append(("HIGH", f"Admin/management tool reference found: {kw}",
                           f"Ensure {kw} is protected by IP restriction, VPN, or strong auth."))
    
    # HTTP Basic Auth in use
    www_auth = headers.get("WWW-Authenticate","")
    if "basic" in www_auth.lower():
        issues.append(("MEDIUM","HTTP Basic Authentication in use",
                       "Basic Auth sends credentials Base64-encoded (not encrypted). Use form-based auth over HTTPS or OAuth2."))
    
    # Default credentials hint
    if 80 in open_ports or 443 in open_ports:
        if any(x in body.lower() for x in ["default password","admin/admin","user:password","test:test"]):
            issues.append(("CRITICAL","Default credentials hint found in page",
                           "Change all default credentials immediately."))
    
    # Login form analysis
    login_forms = [f for f in body.lower().split("<form") if "password" in f]
    for lf in login_forms:
        if "autocomplete" not in lf:
            issues.append(("LOW","Login form missing autocomplete=off on password field",
                           'Add autocomplete="new-password" to password inputs.'))
        if "http://" in lf:
            issues.append(("CRITICAL","Login form submits to HTTP endpoint",
                           "Change form action to HTTPS immediately."))
    
    # Session cookies
    for c in cookies:
        if not c["httponly"]:
            issues.append(("HIGH",f"Session cookie '{c['name']}' missing HttpOnly",
                           "Add HttpOnly flag to prevent XSS from stealing sessions."))
        if not c["secure"]:
            issues.append(("HIGH",f"Session cookie '{c['name']}' missing Secure flag",
                           "Add Secure flag so cookies only transmit over HTTPS."))
        if not c["samesite"]:
            issues.append(("MEDIUM",f"Cookie '{c['name']}' missing SameSite (CSRF risk)",
                           "Add SameSite=Strict or Lax."))
        else:
            good.append(f"Cookie '{c['name']}' has SameSite: {c['samesite']}")
    
    # Rate limiting headers
    rl_headers = ["X-RateLimit-Limit","X-Rate-Limit-Limit","RateLimit-Limit","Retry-After"]
    if any(headers.get(h) for h in rl_headers):
        good.append("Rate limiting headers detected")
    else:
        issues.append(("MEDIUM","No rate limiting headers detected",
                       "Implement rate limiting on auth endpoints to prevent brute-force."))
    
    return issues, good

# ─────────────────────────────────────────────
# CORS Check
# ─────────────────────────────────────────────
def check_cors(headers):
    issues = []
    good   = []
    acao = headers.get("Access-Control-Allow-Origin","")
    acac = headers.get("Access-Control-Allow-Credentials","")
    acam = headers.get("Access-Control-Allow-Methods","")
    
    if not acao:
        good.append("No CORS headers (restrictive by default)")
    elif acao == "*":
        if acac.lower() == "true":
            issues.append(("CRITICAL","CORS wildcard (*) with credentials=true",
                           "This is a critical misconfiguration. Never combine Allow-Origin:* with Allow-Credentials:true."))
        else:
            issues.append(("MEDIUM","CORS allows all origins (*)",
                           "Restrict CORS to specific trusted domains."))
    else:
        good.append(f"CORS restricted to: {acao}")
    
    if acam and "DELETE" in acam and "PUT" in acam:
        issues.append(("LOW","CORS allows DELETE/PUT methods broadly",
                       "Restrict allowed methods to minimum required."))
    
    return issues, good

# ─────────────────────────────────────────────
# CSP Analysis
# ─────────────────────────────────────────────
def analyze_csp(headers):
    issues = []
    good   = []
    csp = headers.get("Content-Security-Policy","")
    
    if not csp:
        issues.append(("HIGH","No Content-Security-Policy header",
                       "Implement CSP to prevent XSS: Content-Security-Policy: default-src 'self'"))
        return issues, good
    
    good.append(f"CSP present: {csp[:80]}...")
    
    # Check for unsafe directives
    if "unsafe-inline" in csp:
        issues.append(("HIGH","CSP contains 'unsafe-inline' (XSS risk)",
                       "Remove unsafe-inline. Use nonces or hashes instead."))
    if "unsafe-eval" in csp:
        issues.append(("HIGH","CSP contains 'unsafe-eval' (code injection risk)",
                       "Remove unsafe-eval. Avoid eval() in JavaScript."))
    if "default-src *" in csp or "script-src *" in csp:
        issues.append(("HIGH","CSP uses wildcard (*) for script sources",
                       "Specify exact trusted domains instead of *."))
    
    good_directives = ["default-src", "script-src", "style-src", "img-src"]
    for d in good_directives:
        if d not in csp:
            issues.append(("MEDIUM", f"CSP missing '{d}' directive",
                           f"Add '{d}' to CSP for complete protection."))
    
    return issues, good

# ─────────────────────────────────────────────
# Infrastructure / Server Analysis
# ─────────────────────────────────────────────
def analyze_infrastructure(open_ports, host, headers):
    findings = []
    
    # OS fingerprint hint from open ports
    if 135 in open_ports or 139 in open_ports or 445 in open_ports or 3389 in open_ports:
        findings.append(("info","OS Hint: Windows Server (RPC/SMB/RDP ports open)"))
    elif 22 in open_ports and 111 not in open_ports:
        findings.append(("info","OS Hint: Linux/Unix server (SSH present, no RPC)"))
    
    # Web server
    server = headers.get("Server","")
    if server:
        findings.append(("warn", f"Server header exposed: {server}  (remove to reduce fingerprinting)"))
    
    # Check for cloud providers
    powered = headers.get("X-Powered-By","")
    if powered:
        findings.append(("warn",f"X-Powered-By exposes stack: {powered}"))
    
    # Dangerous exposed services
    for p in open_ports:
        if p in DANGEROUS_PORTS:
            name, advice = PORT_DB.get(p, (str(p),""))
            findings.append(("danger", f"Port {p} ({name}) is PUBLICLY OPEN – {advice}"))
    
    # Positive findings
    if 443 in open_ports and 80 not in open_ports:
        findings.append(("good","Port 80 (HTTP) closed – only HTTPS available"))
    if 22 in open_ports:
        ssh_ver = grab_ssh_version(host)
        if ssh_ver:
            findings.append(("info",f"SSH banner: {ssh_ver[:100]}"))
            if "openssh" in ssh_ver.lower():
                ver_match = re.search(r'OpenSSH_(\d+\.\d+)', ssh_ver)
                if ver_match:
                    ver = float(ver_match.group(1))
                    if ver < 8.0:
                        findings.append(("warn",f"OpenSSH {ver} may have known CVEs. Upgrade to 9.x+"))
    
    return findings

# ─────────────────────────────────────────────
# Existing helpers (fetch, SSL, headers, etc.)
# ─────────────────────────────────────────────
def fetch(url, timeout=12):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={
        "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language":"en-US,en;q=0.5"
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            body = r.read().decode("utf-8", errors="replace")
            return r, body, None
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8","replace")
        except: body=""
        return e, body, str(e)
    except Exception as e:
        return None, "", str(e)

def head_request(url, timeout=5):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return r, None
    except urllib.error.HTTPError as e:
        return e, str(e)
    except Exception as e:
        return None, str(e)

def check_ssl(hostname):
    result = {}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                result["protocol"]  = ssock.version()
                result["cipher"]    = ssock.cipher()[0]
                result["issuer"]    = dict(x[0] for x in cert.get("issuer",[]))
                result["subject"]   = dict(x[0] for x in cert.get("subject",[]))
                result["not_after"] = cert.get("notAfter","")
                result["sans"]      = [v for t,v in cert.get("subjectAltName",[]) if t=="DNS"]
                result["valid"]     = True
    except ssl.SSLCertVerificationError as e:
        result["valid"]=False; result["error"]=str(e)
    except Exception as e:
        result["valid"]=None; result["error"]=str(e)
    return result

def audit_cookies(headers):
    raw = headers.get("Set-Cookie","")
    if not raw: return []
    cookies=[]
    for cs in raw.split("\n"):
        cs=cs.strip()
        if not cs: continue
        parts=[p.strip() for p in cs.split(";")]
        name=parts[0].split("=")[0]
        flags=[p.lower() for p in parts[1:]]
        cookies.append({"name":name,
                        "httponly":any("httponly" in f for f in flags),
                        "secure":any(f=="secure" for f in flags),
                        "samesite":next((f for f in flags if "samesite" in f),None)})
    return cookies

SECURITY_HEADERS = {
    "Strict-Transport-Security":{"desc":"HSTS","check":lambda v:"max-age" in v.lower(),"rec":"max-age=31536000; includeSubDomains; preload"},
    "Content-Security-Policy":  {"desc":"CSP (XSS protection)","check":lambda v:bool(v),"rec":"default-src 'self'; script-src 'self'"},
    "X-Content-Type-Options":   {"desc":"MIME sniffing block","check":lambda v:"nosniff" in v.lower(),"rec":"nosniff"},
    "X-Frame-Options":          {"desc":"Clickjacking block","check":lambda v:v.lower() in("deny","sameorigin"),"rec":"SAMEORIGIN"},
    "X-XSS-Protection":         {"desc":"XSS filter","check":lambda v:v.startswith("1"),"rec":"1; mode=block"},
    "Referrer-Policy":          {"desc":"Referrer control","check":lambda v:bool(v),"rec":"strict-origin-when-cross-origin"},
    "Permissions-Policy":       {"desc":"Browser feature control","check":lambda v:bool(v),"rec":"geolocation=(), camera=(), microphone=()"},
    "Cache-Control":            {"desc":"Response caching","check":lambda v:bool(v),"rec":"no-store (for sensitive pages)"},
}

def audit_security_headers(headers):
    results=[]
    for hdr,meta in SECURITY_HEADERS.items():
        val=headers.get(hdr,"")
        if val and meta["check"](val): results.append(("ok",hdr,val,meta["desc"],meta["rec"]))
        elif val:                      results.append(("warn",hdr,val,meta["desc"],meta["rec"]))
        else:                          results.append(("bad",hdr,"",meta["desc"],meta["rec"]))
    leaking=[(h,headers[h]) for h in ["Server","X-Powered-By","X-AspNet-Version","X-Generator"] if headers.get(h)]
    return results, leaking

COMMON_PATHS = [
    "/admin","/administrator","/admin/login","/wp-admin","/login","/signin",
    "/dashboard","/panel","/cpanel","/phpmyadmin","/adminer",
    "/robots.txt","/sitemap.xml","/.env","/.git/config","/.git/HEAD",
    "/.htaccess","/web.config","/wp-config.php","/config.json","/config.php",
    "/package.json","/composer.json","/.gitignore","/.npmrc","/.dockerignore",
    "/Dockerfile","/docker-compose.yml","/docker-compose.yaml",
    "/api","/api/v1","/api/v2","/graphql","/swagger","/swagger-ui.html","/openapi.json",
    "/security.txt","/.well-known/security.txt","/humans.txt",
    "/backup","/backup.zip","/backup.tar.gz","/db.sql","/dump.sql","/.DS_Store",
    "/logs","/error_log","/access.log","/wp-json","/xmlrpc.php","/wp-login.php",
    "/actuator","/actuator/env","/actuator/health","/actuator/mappings",
    "/metrics","/health","/status","/info","/debug","/console","/env","/heapdump",
    "/.aws/credentials","/.ssh/id_rsa","/etc/passwd","/proc/self/environ",
]

def probe_paths(base_url, paths):
    found=[]
    base=base_url.rstrip("/")
    def _chk(path):
        r,e = head_request(base+path, timeout=5)
        if r is None: return None
        code = r.status if hasattr(r,"status") else r.code
        if code in (200,301,302,403,401):
            ct = r.headers.get("Content-Type","") if hasattr(r,"headers") else ""
            return {"path":path,"status":code,"ct":ct}
        return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        futures={ex.submit(_chk,p):p for p in paths}
        for f in concurrent.futures.as_completed(futures):
            r=f.result()
            if r: found.append(r)
    return sorted(found, key=lambda x:x["path"])

# ─────────────────────────────────────────────
# HTML Parser
# ─────────────────────────────────────────────
class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]; self.scripts=[]; self.stylesheets=[]
        self.images=[]; self.forms=[]; self.meta={}; self.comments=[]
        self._form={}; self._in_form=False
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="a" and d.get("href"):            self.links.append(d["href"])
        elif tag=="script":                        self.scripts.append(d.get("src","") or "[inline]")
        elif tag=="link" and "stylesheet" in d.get("rel",""):
                                                   self.stylesheets.append(d.get("href",""))
        elif tag=="img":                           self.images.append(d.get("src",""))
        elif tag=="meta":
            n=d.get("name",d.get("property",""))
            if n: self.meta[n]=d.get("content","")
        elif tag=="form": self._in_form=True; self._form=d
    def handle_endtag(self,tag):
        if tag=="form" and self._in_form:
            self.forms.append(self._form); self._in_form=False
    def handle_comment(self,data):
        if data.strip(): self.comments.append(data.strip())

def build_tree(links, base_host):
    internal=set(); external=set()
    for l in links:
        if not l or l.startswith(("#","mailto:","javascript:","tel:")): continue
        if l.startswith("//"): l="https:"+l
        if l.startswith("/"): internal.add(l)
        elif l.startswith("http"):
            p=urllib.parse.urlparse(l)
            if p.netloc==base_host: internal.add(p.path or "/")
            else: external.add(p.netloc)
        else: internal.add("/"+l)
    return sorted(internal), sorted(external)

def render_tree(paths):
    nodes={}
    for p in paths:
        parts=[x for x in p.split("/") if x]
        cur=nodes
        for part in parts: cur=cur.setdefault(part,{})
    def _draw(d,prefix=""):
        keys=sorted(d.keys())
        for i,k in enumerate(keys):
            con="└── " if i==len(keys)-1 else "├── "
            icon="📄" if not d[k] else "📁"
            print(f"  {prefix}{C.GRAY}{con}{C.RESET}{icon} {k}")
            if d[k]:
                ext="    " if i==len(keys)-1 else "│   "
                _draw(d[k],prefix+ext)
    print(f"  {C.BLUE}🌐 /{C.RESET}")
    _draw(nodes)

# ─────────────────────────────────────────────
# Score & Report
# ─────────────────────────────────────────────
def score_label(s):
    if s>=85: return f"{C.GREEN}A  ({s}/100){C.RESET}"
    if s>=70: return f"{C.YELLOW}B  ({s}/100){C.RESET}"
    if s>=50: return f"{C.YELLOW}C  ({s}/100){C.RESET}"
    if s>=30: return f"{C.RED}D  ({s}/100){C.RESET}"
    return          f"{C.RED}{C.BOLD}F  ({s}/100){C.RESET}"

def print_issues(issues, good=[]):
    ORDER=["CRITICAL","HIGH","MEDIUM","LOW"]
    COLS={"CRITICAL":C.RED,"HIGH":C.RED,"MEDIUM":C.YELLOW,"LOW":C.BLUE}
    for sev,issue,fix in sorted(issues, key=lambda x: ORDER.index(x[0])):
        col=COLS.get(sev,C.GRAY)
        print(f"\n  {col}[{sev}]{C.RESET} {C.BOLD}{issue}{C.RESET}")
        print(f"  {C.GRAY}  ↳ Fix:{C.RESET} {fix}")
    for g in good:
        ok(g)

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    banner()
    if len(sys.argv)<2:
        print(f"  {C.YELLOW}Usage:{C.RESET}  python web_analyzer_v2.py <url_or_ip>")
        print(f"  {C.GRAY}  e.g.  python web_analyzer_v2.py https://example.com")
        print(f"         python web_analyzer_v2.py 192.168.1.100")
        print(f"         python web_analyzer_v2.py example.com{C.RESET}")
        sys.exit(1)

    target_info = normalize_input(sys.argv[1])
    host    = target_info["host"]
    is_ip_t = target_info["is_ip"]
    url     = target_info["url_https"]
    start   = time.time()

    print(f"  {C.BOLD}Target  :{C.RESET} {C.WHITE}{sys.argv[1]}{C.RESET}")
    print(f"  {C.BOLD}Host    :{C.RESET} {C.WHITE}{host}{C.RESET}")
    print(f"  {C.BOLD}Mode    :{C.RESET} {'IP/Server scan' if is_ip_t else 'Web URL scan'}")
    print(f"  {C.BOLD}Time    :{C.RESET} {C.GRAY}{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}{C.RESET}")

    # ══ 1. DNS / IP Resolution ══════════════════
    section("DNS & Network Info", "🌍")
    dns = dns_resolve(host)
    if dns.get("error"):
        bad(f"DNS resolution failed: {dns['error']}")
    else:
        for ip in dns["ips"]:
            ok(f"Resolves to: {ip}")
        if dns.get("ptr"):
            info(f"Reverse DNS (PTR): {dns['ptr']}")
    
    actual_ip = (dns["ips"][0] if dns["ips"] else host)
    scan_host = actual_ip if not is_ip_t else host

    # ══ 2. Port Scan ════════════════════════════
    section("Port Scan  (TCP connect)", "🔌")
    print(f"  {C.GRAY}Scanning {len(PORT_DB)+10} ports on {scan_host} …{C.RESET}")
    open_ports = scan_ports(scan_host)
    
    STATUS_COL = lambda p: C.RED if p in DANGEROUS_PORTS else (C.GREEN if p in (443,465,993,995,587,636) else C.YELLOW)
    for p in open_ports:
        name, advice = PORT_DB.get(p, (f"Port {p}", "Unknown service"))
        risk = f"  {C.RED}⚠ RISK{C.RESET}" if p in DANGEROUS_PORTS else ""
        print(f"  {STATUS_COL(p)}[OPEN]{C.RESET}  {C.BOLD}{p:5}{C.RESET}  {name:<22}{risk}")
    
    if not open_ports:
        warn("No common ports responded (heavily firewalled or host offline)")
    
    closed_db = [p for p in [3306,5432,27017,6379,9200,1433,3389] if p not in open_ports]
    if closed_db:
        ok(f"Sensitive DB/admin ports closed: {', '.join(map(str,closed_db))}")

    # ══ 3. Fetch Web Page ═══════════════════════
    section("Web Page Fetch", "🌐")
    # Try HTTPS first, then HTTP
    resp, body, err = fetch(url)
    if (not body or err) and url.startswith("https://"):
        warn(f"HTTPS failed ({err}), trying HTTP …")
        url = target_info["url_http"]
        resp, body, err = fetch(url)
    
    web_available = bool(body)
    headers = {}
    if resp:
        for k in resp.headers: headers[k] = resp.headers[k]
    
    if web_available:
        code = resp.status if hasattr(resp,"status") else resp.code
        ok(f"HTTP {code}  —  {len(body):,} bytes  —  {url}")
    else:
        warn(f"No web service detected: {err}")
        print(f"\n  {C.GRAY}(Continuing with port/server analysis only …){C.RESET}")

    # ══ 4. SSL / TLS ════════════════════════════
    section("SSL / TLS Certificate", "🔒")
    ssl_info = {}
    if 443 in open_ports:
        ssl_info = check_ssl(scan_host)
        if ssl_info.get("valid"):
            ok(f"Valid TLS certificate")
            ok(f"Protocol : {ssl_info['protocol']}   Cipher: {ssl_info['cipher']}")
            ok(f"Issuer   : {ssl_info['issuer'].get('organizationName','?')}")
            ok(f"Subject  : {ssl_info['subject'].get('commonName','?')}")
            ok(f"Expires  : {ssl_info['not_after']}")
            sans = ssl_info.get("sans",[])
            if sans:
                info(f"SANs     : {', '.join(sans[:6])}")
            after = ssl_info.get("not_after","")
            if after:
                try:
                    exp = datetime.strptime(after, "%b %d %H:%M:%S %Y %Z")
                    days = (exp - datetime.utcnow()).days
                    if days < 30: bad(f"Certificate expires in {days} days!")
                    elif days < 90: warn(f"Certificate expires in {days} days — plan renewal")
                    else: ok(f"Certificate valid for {days} more days")
                except: pass
        elif ssl_info.get("valid") is False:
            bad(f"Invalid/untrusted certificate: {ssl_info.get('error','')}")
        else:
            warn(f"SSL check issue: {ssl_info.get('error','')}")
    else:
        bad("Port 443 closed — no HTTPS/TLS available")
        ssl_info["valid"] = None

    # ══ 5. Tech Stack ═══════════════════════════
    section("Technology Stack & Backend", "⚙️")
    stack = fingerprint_backend(body if web_available else "", headers)
    if stack:
        for t in stack: info(t)
    else:
        warn("No specific backend technology detected")

    # ══ 6. Firewall / WAF Detection ═════════════
    section("Firewall & WAF Detection", "🧱")
    waf_found, fw_indicators = detect_firewall(
        headers, body if web_available else "", open_ports, scan_host)
    if waf_found:
        for w in waf_found: ok(f"WAF/CDN detected: {C.GREEN}{w}{C.RESET}")
    else:
        warn("No WAF/CDN signature detected — consider adding one (Cloudflare, AWS WAF, etc.)")
    for fi in fw_indicators:
        info(fi)

    # ══ 7. Infrastructure Analysis ══════════════
    section("Infrastructure & Server Analysis", "🖥️")
    infra = analyze_infrastructure(open_ports, scan_host, headers)
    for kind, msg in infra:
        if kind=="good":   ok(msg)
        elif kind=="warn": warn(msg)
        elif kind=="danger": bad(msg)
        else: info(msg)

    if web_available:
        # ══ 8. Site Structure ═══════════════════
        section("Site Structure (HTML links)", "🗂️")
        parser = SiteParser()
        parser.feed(body)
        parsed_url = urllib.parse.urlparse(url)
        internal, external = build_tree(parser.links, parsed_url.netloc)
        
        print(f"\n  {C.BOLD}Internal Paths  ({len(internal)}){C.RESET}")
        if internal: render_tree(internal)
        else: warn("No internal links found on this page")
        
        if external:
            print(f"\n  {C.BOLD}External Domains  ({len(external)}){C.RESET}")
            for d in external[:20]: item(f"🔗 {d}")
        
        info(f"Scripts: {len(parser.scripts)}  │  Stylesheets: {len(parser.stylesheets)}  │  Images: {len(parser.images)}  │  Forms: {len(parser.forms)}")
        if parser.comments:
            warn(f"{len(parser.comments)} HTML comments (may leak info):")
            for c in parser.comments[:3]: item(f"{C.GRAY}{c[:100]}{C.RESET}")

        # ══ 9. Path Probe ═══════════════════════
        section("Common Path & File Probe", "🔍")
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        print(f"  {C.GRAY}Checking {len(COMMON_PATHS)} paths …{C.RESET}")
        discovered = probe_paths(base_url, COMMON_PATHS)
        SC = {200:C.GREEN,301:C.CYAN,302:C.CYAN,401:C.YELLOW,403:C.YELLOW}
        for d in discovered:
            col=SC.get(d["status"],C.GRAY)
            danger_flag = f"  {C.RED}⚠ SENSITIVE{C.RESET}" if d["path"] in [
                "/.env","/.git/config","/wp-config.php","/config.php",
                "/phpmyadmin","/backup","/dump.sql","/.DS_Store",
                "/actuator/env","/heapdump","/.ssh/id_rsa","/etc/passwd"
            ] else ""
            print(f"  {col}[{d['status']}]{C.RESET}  {d['path']}{danger_flag}")
        if not discovered: ok("No common sensitive paths responded")

        # ══ 10. API Security ════════════════════
        section("API Endpoint Detection & Security", "🔌")
        print(f"  {C.GRAY}Probing {len(API_PATHS)} API paths …{C.RESET}")
        api_found = probe_api(base_url)
        if api_found:
            for a in api_found:
                auth_icon = f"  {C.GREEN}[AUTH]{C.RESET}" if a["auth"] else f"  {C.RED}[OPEN]{C.RESET}"
                is_json   = "json" in a.get("content_type","").lower()
                ct_tag    = f"  {C.CYAN}JSON{C.RESET}" if is_json else ""
                print(f"  [{a['status']}]  {a['path']}{auth_icon}{ct_tag}")
                if not a["auth"] and a["status"]==200:
                    item(f"{C.YELLOW}⚠ Unauthenticated API endpoint — verify this is intentional{C.RESET}")
        else:
            info("No API endpoints detected")

        # ══ 11. Security Headers ════════════════
        section("Security Headers Audit", "🛡️")
        hdr_results, leaking = audit_security_headers(headers)
        for st,hdr,val,desc,rec in hdr_results:
            dv=f"  {C.GRAY}{val[:65]}{C.RESET}" if val else ""
            if st=="ok":   ok(f"{hdr}{dv}")
            elif st=="warn": warn(f"{hdr}{dv}  ← weak value")
            else: bad(f"MISSING  {hdr}  —  {desc}")
        if leaking:
            print()
            warn("Stack info leaked via headers:")
            for h,v in leaking: item(f"{C.RED}{h}: {v}{C.RESET}")

        # ══ 12. CSP Analysis ════════════════════
        section("Content Security Policy (CSP) Analysis", "📋")
        csp_issues, csp_good = analyze_csp(headers)
        print_issues(csp_issues, csp_good)

        # ══ 13. CORS ════════════════════════════
        section("CORS Configuration", "🌐")
        cors_issues, cors_good = check_cors(headers)
        print_issues(cors_issues, cors_good)

        # ══ 14. Cookie Audit ════════════════════
        section("Cookie Security Audit", "🍪")
        cookies = audit_cookies(headers)
        if cookies:
            for c in cookies:
                flags=[]
                flags.append(f"{C.GREEN}HttpOnly{C.RESET}" if c["httponly"] else f"{C.RED}No-HttpOnly{C.RESET}")
                flags.append(f"{C.GREEN}Secure{C.RESET}"   if c["secure"]   else f"{C.RED}No-Secure{C.RESET}")
                flags.append(f"{C.GREEN}{c['samesite']}{C.RESET}" if c["samesite"] else f"{C.RED}No-SameSite{C.RESET}")
                print(f"  🍪  {C.BOLD}{c['name']:<25}{C.RESET}  {' · '.join(flags)}")
        else:
            info("No Set-Cookie headers on main page")
        
        # ══ 15. Data Protection ═════════════════
        section("Backend Data Protection", "🔐")
        dp_issues, dp_good = check_data_protection(body, headers, url)
        print_issues(dp_issues, dp_good)

        # ══ 16. Auth & Session ══════════════════
        section("Authentication & Session Security", "🔑")
        auth_issues, auth_good = check_auth(body, headers, open_ports, cookies)
        print_issues(auth_issues, auth_good)

        # ══ 17. Meta / SEO ══════════════════════
        section("Meta / SEO Tags", "🏷️")
        for m in ["description","robots","viewport","og:title","twitter:card","generator"]:
            v=parser.meta.get(m,"")
            if v: info(f"{m}: {C.GRAY}{v[:80]}{C.RESET}")
            else: warn(f"Missing: {m}")
    else:
        cookies = []
        discovered = []
        hdr_results = []
        leaking = []

    # ══ 18. Master Score & Report ════════════════
    section("🏆  Security Score & Summary", "📊")
    
    score = 100
    all_issues = []
    
    # Port risks
    for p in open_ports:
        if p in DANGEROUS_PORTS:
            score -= 15
            n,a = PORT_DB.get(p,(str(p),""))
            all_issues.append(("HIGH", f"Dangerous port open: {p} ({n})", a))
    
    # SSL
    if ssl_info.get("valid") is False: score-=20
    elif ssl_info.get("valid") is None: score-=15
    
    # WAF
    if not waf_found: score-=5
    
    # Headers
    if web_available:
        critical_hdrs={"Content-Security-Policy","Strict-Transport-Security","X-Content-Type-Options","X-Frame-Options"}
        for st,hdr,val,desc,rec in hdr_results:
            if st=="bad":
                score -= 8 if hdr in critical_hdrs else 3
                all_issues.append(("HIGH" if hdr in critical_hdrs else "MEDIUM",
                                   f"Missing header: {hdr}", f"Add: {hdr}: {rec}"))
        for h,v in leaking:
            score-=4
            all_issues.append(("MEDIUM",f"Header leaks info: {h}: {v}",f"Remove the {h} header."))
        
        # Sensitive paths
        sensitive_open=[d for d in discovered if d["path"] in [
            "/.env","/.git/config","/wp-config.php","/phpmyadmin","/dump.sql",
            "/actuator/env","/heapdump","/.ssh/id_rsa"]]
        for d in sensitive_open:
            score-=20
            all_issues.append(("CRITICAL",f"Sensitive path accessible: {d['path']}",
                               "Block via firewall/server config immediately."))
        
        # Cookies
        for c in cookies:
            if not c["httponly"]: score-=5; all_issues.append(("HIGH",f"Cookie missing HttpOnly: {c['name']}","Add HttpOnly flag."))
            if not c["secure"]:   score-=5; all_issues.append(("HIGH",f"Cookie missing Secure: {c['name']}","Add Secure flag."))
        
        all_issues += dp_issues + csp_issues + cors_issues + auth_issues
    
    score = max(0, score)
    
    # Print sorted issues
    if all_issues:
        ORDER=["CRITICAL","HIGH","MEDIUM","LOW"]
        COLS={"CRITICAL":C.RED,"HIGH":C.RED,"MEDIUM":C.YELLOW,"LOW":C.BLUE}
        seen=set()
        for sev,issue,fix in sorted(all_issues,key=lambda x:ORDER.index(x[0]) if x[0] in ORDER else 4):
            if issue in seen: continue
            seen.add(issue)
            col=COLS.get(sev,C.GRAY)
            print(f"\n  {col}[{sev}]{C.RESET} {C.BOLD}{issue}{C.RESET}")
            print(f"  {C.GRAY}  ↳{C.RESET} {fix}")
    else:
        ok("No significant issues found!")
    
    elapsed = time.time()-start
    print(f"\n{C.GRAY}{'─'*64}{C.RESET}")
    print(f"\n  {C.BOLD}Security Score: {score_label(score)}{C.RESET}")
    bar_len=48; filled=int(bar_len*score/100)
    col=C.GREEN if score>=70 else(C.YELLOW if score>=50 else C.RED)
    bar=f"{col}{'█'*filled}{C.GRAY}{'░'*(bar_len-filled)}{C.RESET}"
    print(f"  [{bar}] {score}%")
    print(f"\n  {C.GRAY}Scan completed in {elapsed:.1f}s{C.RESET}")
    print(f"\n{C.GRAY}{'─'*64}{C.RESET}")
    print(f"{C.RED}  ⚠  Only scan systems you own or have written permission to test.{C.RESET}\n")

if __name__=="__main__":
    main()