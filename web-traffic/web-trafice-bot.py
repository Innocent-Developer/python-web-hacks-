#!/usr/bin/env python3
"""
Domain Recon Tool - OSINT & Security Analysis
Analyses subdomains, emails, DNS records, WHOIS, tech stack, geo-location
Usage: python domain_recon.py <domain>
Only use on domains you own or have permission to analyse.
"""

import sys, re, ssl, socket, json, time, os
import urllib.request, urllib.error, urllib.parse
import concurrent.futures
from datetime import datetime
from html.parser import HTMLParser

# ─────────────────────────────────────────────────────────
# Colors
# ─────────────────────────────────────────────────────────
class C:
    R="\033[0m"; B="\033[1m"; DIM="\033[2m"
    RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"
    CYAN="\033[96m"; MAG="\033[95m"; MAGENTA="\033[95m"; BLUE="\033[94m"
    GRAY="\033[90m"; WHITE="\033[97m"; ORANGE="\033[38;5;208m"

def banner():
    print(f"""{C.CYAN}{C.B}
  ██████╗  ██████╗ ███╗   ███╗ █████╗ ██╗███╗   ██╗    ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
  ██╔══██╗██╔═══██╗████╗ ████║██╔══██╗██║████╗  ██║    ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
  ██║  ██║██║   ██║██╔████╔██║███████║██║██╔██╗ ██║    ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
  ██║  ██║██║   ██║██║╚██╔╝██║██╔══██║██║██║╚██╗██║    ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
  ██████╔╝╚██████╔╝██║ ╚═╝ ██║██║  ██║██║██║ ╚████║    ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
  ╚═════╝  ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝    ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝
{C.R}{C.GRAY}  Domain Intelligence · Subdomain Finder · Email Harvester · Security · Geo · Tech Stack{C.R}
{C.GRAY}  ══════════════════════════════════════════════════════════════════════════════════════{C.R}
""")

def section(title, icon="◆"):
    print(f"\n{C.B}{C.CYAN}{icon}  {title}{C.R}")
    print(f"{C.GRAY}{'─'*68}{C.R}")

def ok(m):   print(f"  {C.GREEN}✔{C.R}  {m}")
def warn(m): print(f"  {C.YELLOW}⚠{C.R}  {m}")
def bad(m):  print(f"  {C.RED}✘{C.R}  {C.RED}{m}{C.R}")
def info(m): print(f"  {C.BLUE}→{C.R}  {m}")
def item(m): print(f"  {C.GRAY}│{C.R}  {m}")
def found(m):print(f"  {C.GREEN}◉{C.R}  {m}")

def progress_bar(current, total, label="", width=45):
    pct = current / total if total else 0
    filled = int(width * pct)
    col = C.GREEN if pct > 0.66 else (C.YELLOW if pct > 0.33 else C.CYAN)
    bar = f"{col}{'█'*filled}{C.GRAY}{'░'*(width-filled)}{C.R}"
    print(f"\r  [{bar}] {int(pct*100):3d}%  {label:<30}", end="", flush=True)

def progress_scan(current, total, found_count, label=""):
    pct = current / total if total else 0
    filled = int(45 * pct)
    bar = f"{C.CYAN}{'█'*filled}{C.GRAY}{'░'*(45-filled)}{C.R}"
    print(f"\r  [{bar}] {int(pct*100):3d}%  found:{C.GREEN}{found_count}{C.R}  {label:<20}", end="", flush=True)

# ─────────────────────────────────────────────────────────
# Fetch helpers
# ─────────────────────────────────────────────────────────
def fetch(url, timeout=10, json_mode=False):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    hdrs = {"User-Agent": "Mozilla/5.0 (DomainRecon/2.0)",
            "Accept": "application/json" if json_mode else "text/html,*/*"}
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            raw = r.read().decode("utf-8", errors="replace")
            headers = {k: v for k,v in r.headers.items()}
            return raw, headers, r.status, None
    except urllib.error.HTTPError as e:
        try: body = e.read().decode("utf-8","replace")
        except: body=""
        return body, {}, e.code, str(e)
    except Exception as e:
        return "", {}, 0, str(e)

def fetch_json(url, timeout=8):
    body, hdrs, code, err = fetch(url, timeout=timeout, json_mode=True)
    if err and not body: return None, err
    try: return json.loads(body), None
    except: return None, "JSON parse error"

# ─────────────────────────────────────────────────────────
# DNS helpers (pure socket, no dnspython needed)
# ─────────────────────────────────────────────────────────
def resolve_host(host, timeout=3):
    """Returns list of IPs or empty list."""
    old = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout)
    try:
        infos = socket.getaddrinfo(host, None)
        return list(dict.fromkeys(i[4][0] for i in infos))
    except: return []
    finally: socket.setdefaulttimeout(old)

def reverse_dns(ip, timeout=3):
    old = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout)
    try: return socket.gethostbyaddr(ip)[0]
    except: return None
    finally: socket.setdefaulttimeout(old)

def check_port(host, port, timeout=2):
    try:
        with socket.create_connection((host, port), timeout=timeout): return True
    except: return False

# ─────────────────────────────────────────────────────────
# WHOIS (raw TCP query to whois.iana.org → redirect)
# ─────────────────────────────────────────────────────────
def whois_query(domain, server="whois.iana.org", port=43, timeout=8):
    try:
        with socket.create_connection((server, port), timeout=timeout) as s:
            s.sendall((domain + "\r\n").encode())
            data = b""
            while True:
                chunk = s.recv(4096)
                if not chunk: break
                data += chunk
            text = data.decode("utf-8", errors="replace")
            # Follow refer:
            refer = re.search(r'refer:\s*(\S+)', text)
            if refer and refer.group(1) != server:
                return whois_query(domain, refer.group(1), port, timeout)
            return text
    except Exception as e:
        return f"WHOIS error: {e}"

def parse_whois(text):
    result = {}
    patterns = {
        "registrar":       r'(?:Registrar|registrar):\s*(.+)',
        "creation_date":   r'(?:Creation Date|Created|created):\s*(.+)',
        "expiry_date":     r'(?:Registry Expiry Date|Expiry Date|expires):\s*(.+)',
        "updated_date":    r'(?:Updated Date|last-modified):\s*(.+)',
        "registrant_org":  r'(?:Registrant Organization|org):\s*(.+)',
        "registrant_country": r'(?:Registrant Country|country):\s*(.+)',
        "name_servers":    r'(?:Name Server|nserver):\s*(.+)',
        "dnssec":          r'DNSSEC:\s*(.+)',
        "status":          r'(?:Domain Status|status):\s*(.+)',
        "emails":          r'[\w\.\-]+@[\w\.\-]+\.\w{2,}',
    }
    for key, pat in patterns.items():
        if key == "emails":
            result[key] = list(set(re.findall(pat, text)))
        elif key == "name_servers":
            result[key] = list(set(re.findall(pat, text, re.IGNORECASE)))[:6]
        else:
            m = re.search(pat, text, re.IGNORECASE)
            if m: result[key] = m.group(1).strip()[:80]
    return result

# ─────────────────────────────────────────────────────────
# DNS Record enumeration via Google DNS-over-HTTPS
# ─────────────────────────────────────────────────────────
def dns_query(domain, rtype="A"):
    url = f"https://dns.google/resolve?name={urllib.parse.quote(domain)}&type={rtype}"
    data, err = fetch_json(url, timeout=6)
    if not data: return []
    answers = data.get("Answer", [])
    return [a.get("data","") for a in answers if a.get("type")]

def get_all_dns(domain):
    records = {}
    types = ["A","AAAA","MX","NS","TXT","CNAME","SOA","CAA","DMARC","SPF"]
    
    def _q(t):
        if t == "DMARC": return t, dns_query(f"_dmarc.{domain}", "TXT")
        if t == "SPF":   return t, dns_query(domain, "TXT")
        return t, dns_query(domain, t)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(_q, t): t for t in types}
        for f in concurrent.futures.as_completed(futures):
            t, results = f.result()
            if results: records[t] = results
    return records

# ─────────────────────────────────────────────────────────
# Subdomain Enumeration
# ─────────────────────────────────────────────────────────

# Built-in wordlist (750 common subdomains)
SUBDOMAIN_WORDLIST = """www mail ftp smtp pop pop3 imap webmail remote vpn
admin administrator portal dashboard panel cpanel whm plesk
api api2 api3 apiv1 apiv2 rest graphql webhook
dev dev2 development staging stage stg test testing qa uat sandbox
prod production live beta alpha preview demo
app app2 mobile m web web2 static assets cdn
blog news media gallery shop store cart checkout payment
login auth sso oauth ldap
help support docs documentation wiki kb faq
status monitor monitoring metrics grafana kibana
db database mysql postgres mongodb redis
files upload download backup
secure security vpn2 proxy
ns ns1 ns2 ns3 dns dns1 dns2
mx mx1 mx2 email exchange
cloud aws azure gcp
jenkins ci cd git gitlab github bitbucket
jira confluence slack
wordpress wp wp2
v1 v2 v3 old new
images img video videos media2
forum community social
affiliate partner reseller
crm erp hr
internal intranet extranet
mx2 smtp2 relay bounce
ads tracking analytics stats
office365 sharepoint teams
staging2 test2 uat2
search autocomplete
socket ws wss
health ping alive
public private secret hidden
legacy classic
sandbox2 demo2
gateway broker
push notifications
data export import
logs log syslog
backup2 archive
owa webdisk autodiscover
cpanel2 whm2
report reports reporting
ticket tickets helpdesk
survey form forms
promo promotions marketing
staging3 dev3
aws-dev aws-prod
s3 storage bucket
redis2 cache
queue worker cron
payments billing invoice
members account accounts
profile user users admin2
home start landing
video stream live2
tv podcast rss
jobs careers recruitment
legal privacy terms
contact about team
map maps location
review reviews rating
chat messenger bot
agent desk
""".split()

# Remove duplicates, keep unique
SUBDOMAIN_WORDLIST = list(dict.fromkeys(SUBDOMAIN_WORDLIST))

def bruteforce_subdomains(domain, wordlist, max_workers=50):
    """DNS brute-force via socket resolution with progress bar."""
    found = []
    total = len(wordlist)
    
    def _check(sub):
        host = f"{sub}.{domain}"
        ips = resolve_host(host, timeout=2)
        if ips:
            return {"subdomain": host, "ips": ips}
        return None
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = {ex.submit(_check, s): s for s in wordlist}
        done = 0
        for f in concurrent.futures.as_completed(futures):
            done += 1
            result = f.result()
            if result:
                found.append(result)
            if done % 10 == 0 or done == total:
                progress_scan(done, total, len(found), futures[f] if f in futures else "")
    print()  # newline after progress
    return found

def crtsh_subdomains(domain):
    """Certificate Transparency logs via crt.sh"""
    url = f"https://crt.sh/?q=%.{urllib.parse.quote(domain)}&output=json"
    data, err = fetch_json(url, timeout=12)
    if not data or not isinstance(data, list): return set()
    subs = set()
    for entry in data:
        name = entry.get("name_value","")
        for n in name.split("\n"):
            n = n.strip().lstrip("*.")
            if n.endswith(f".{domain}") or n == domain:
                subs.add(n)
    return subs

def hackertarget_subdomains(domain):
    """HackerTarget free API"""
    url = f"https://api.hackertarget.com/hostsearch/?q={domain}"
    body, _, code, err = fetch(url, timeout=10)
    if err or not body or "error" in body[:50].lower(): return set()
    subs = set()
    for line in body.strip().split("\n"):
        parts = line.split(",")
        if parts and parts[0].endswith(f".{domain}"):
            subs.add(parts[0].strip())
    return subs

# ─────────────────────────────────────────────────────────
# Email Harvesting
# ─────────────────────────────────────────────────────────
EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')

FREEMAIL_DOMAINS = {
    "gmail.com","yahoo.com","hotmail.com","outlook.com","live.com",
    "aol.com","icloud.com","protonmail.com","mail.com","zoho.com",
    "yandex.com","gmx.com","inbox.com","fastmail.com","tutanota.com",
    "yahoo.co.uk","msn.com","me.com","mac.com",
}
NOISE_HOSTS = [
    "example.com","w3.org","sentry.io","cloudflare.com","jquery.com",
    "github.com","google.com","facebook.com","twitter.com","apple.com",
    "schema.org","openxmlformats.org","microsoft.com","adobe.com",
]

def harvest_emails_from_html(body, domain):
    """Parse body and return dict: {domain: set, other: set}."""
    raw = set(EMAIL_RE.findall(body))
    domain_emails = set()
    other_emails  = set()
    for e in raw:
        e = e.lower().strip(".,;:'\")>")
        parts = e.split("@")
        if len(parts) != 2:
            continue
        local, host = parts
        if any(n in host for n in NOISE_HOSTS):
            continue
        if len(local) < 2 or len(host) < 4:
            continue
        if host == domain or host.endswith("." + domain):
            domain_emails.add(e)          # ✅ matches target domain
        elif host not in FREEMAIL_DOMAINS:
            other_emails.add(e)           # third-party, not freemail
    return {"domain": domain_emails, "other": other_emails}

def harvest_emails_from_pages(base_url, domain, max_pages=10):
    """Crawl several pages and return dict: {domain: set, other: set}."""
    visited   = set()
    to_visit  = [
        base_url,
        f"{base_url}/contact",    f"{base_url}/contact-us",
        f"{base_url}/about",      f"{base_url}/about-us",
        f"{base_url}/team",       f"{base_url}/our-team",
        f"{base_url}/staff",      f"{base_url}/people",
        f"{base_url}/support",
    ]
    domain_emails = set()
    other_emails  = set()

    for url in to_visit[:max_pages]:
        if url in visited:
            continue
        visited.add(url)
        body, _, code, err = fetch(url, timeout=8)
        if not body:
            continue
        result = harvest_emails_from_html(body, domain)
        domain_emails |= result["domain"]
        other_emails  |= result["other"]
        # Follow links that look like contact/team/about pages
        links = re.findall(r'href=["\']([^"\']+)["\']', body)
        for l in links:
            if any(kw in l.lower() for kw in ["contact","about","team","staff","people","support"]):
                if l.startswith("/"):
                    to_visit.append(base_url.rstrip("/") + l)
                elif domain in l:
                    to_visit.append(l)

    return {"domain": domain_emails, "other": other_emails}

# ─────────────────────────────────────────────────────────
# Geolocation
# ─────────────────────────────────────────────────────────
def geolocate_ip(ip):
    """Use ip-api.com free tier (no key needed)"""
    data, err = fetch_json(f"http://ip-api.com/json/{ip}?fields=status,country,countryCode,region,regionName,city,zip,lat,lon,isp,org,as,hosting", timeout=6)
    if not data or data.get("status") != "success": return None
    return data

def draw_geo_card(geo, ip):
    if not geo: return
    flag = get_flag(geo.get("countryCode",""))
    print(f"""
  ┌─────────────────────────────────────────────────────┐
  │  {C.B}{C.WHITE}IP Geolocation{C.R}                                      │
  ├─────────────────────────────────────────────────────┤
  │  {C.CYAN}IP       {C.R} {ip:<40}  │
  │  {C.CYAN}Country  {C.R} {flag} {geo.get('country','?'):<37}  │
  │  {C.CYAN}Region   {C.R} {geo.get('regionName','?'):<40}  │
  │  {C.CYAN}City     {C.R} {geo.get('city','?'):<40}  │
  │  {C.CYAN}ZIP      {C.R} {geo.get('zip','?'):<40}  │
  │  {C.CYAN}Lat/Lon  {C.R} {geo.get('lat','?')}, {geo.get('lon','?'):<34}  │
  │  {C.CYAN}ISP      {C.R} {str(geo.get('isp','?'))[:40]:<40}  │
  │  {C.CYAN}Org      {C.R} {str(geo.get('org','?'))[:40]:<40}  │
  │  {C.CYAN}AS       {C.R} {str(geo.get('as','?'))[:40]:<40}  │
  │  {C.CYAN}Hosting  {C.R} {'Yes ⚡' if geo.get('hosting') else 'No (residential/business)':<34}  │
  └─────────────────────────────────────────────────────┘""")

def get_flag(code):
    if not code or len(code) != 2: return "🌐"
    return chr(0x1F1E0 + ord(code[0]) - ord('A')) + chr(0x1F1E0 + ord(code[1]) - ord('A'))

# ─────────────────────────────────────────────────────────
# Tech Stack Fingerprinting
# ─────────────────────────────────────────────────────────
TECH_SIGS = {
    # Frontend
    "React":            [r"react(?:\.min)?\.js", r"__REACT_", r"react-dom"],
    "Vue.js":           [r"vue(?:\.min)?\.js", r"__vue__"],
    "Angular":          [r"angular(?:\.min)?\.js", r"ng-version"],
    "Next.js":          [r"_next/static", r"__NEXT_DATA__"],
    "Nuxt.js":          [r"__nuxt__", r"_nuxt/"],
    "Svelte":           [r"svelte"],
    "jQuery":           [r"jquery(?:\.min)?\.js", r"\bjquery\b"],
    "Bootstrap":        [r"bootstrap(?:\.min)?\.(?:css|js)"],
    "Tailwind":         [r"tailwindcss", r"tailwind\."],
    # CMS
    "WordPress":        [r"wp-content", r"wp-includes", r"/wp-json/"],
    "Drupal":           [r"Drupal\.settings", r"/sites/default/files/"],
    "Joomla":           [r"/media/jui/", r"Joomla!"],
    "Magento":          [r"mage/", r"magento"],
    "Shopify":          [r"cdn\.shopify\.com", r"shopify\.com"],
    "Wix":              [r"wixstatic\.com"],
    "Squarespace":      [r"squarespace\.com"],
    "Webflow":          [r"webflow\.com", r"webflow\.io"],
    "Ghost":            [r"ghost\.org", r"/ghost/"],
    # Backend / Server
    "PHP":              [r"x-powered-by: php", r"\.php\b", r"PHPSESSID"],
    "Python/Django":    [r"csrfmiddlewaretoken", r"django"],
    "Python/Flask":     [r"werkzeug", r"flask"],
    "Node.js/Express":  [r"x-powered-by: express"],
    "Ruby on Rails":    [r"x-powered-by: phusion", r"_rails_"],
    "Java/Spring":      [r"jsessionid", r"x-application-context"],
    "ASP.NET":          [r"__VIEWSTATE", r"x-powered-by: asp\.net"],
    "Go":               [r"go-http"],
    # Web Servers
    "Nginx":            [r"server: nginx"],
    "Apache":           [r"server: apache"],
    "IIS":              [r"server: microsoft-iis"],
    "LiteSpeed":        [r"server: litespeed"],
    "Caddy":            [r"server: caddy"],
    # CDN / Cloud
    "Cloudflare":       [r"cf-ray", r"cloudflare"],
    "AWS CloudFront":   [r"cloudfront\.net", r"x-amz-cf-id"],
    "AWS S3":           [r"amazonaws\.com"],
    "Google Cloud":     [r"x-goog-", r"googlecloud"],
    "Azure":            [r"x-ms-", r"azure\.com"],
    "Fastly":           [r"x-served-by.*cache", r"fastly"],
    "Varnish":          [r"x-varnish", r"via.*varnish"],
    # Analytics
    "Google Analytics": [r"google-analytics\.com", r"gtag\(", r"UA-\d+", r"G-[A-Z0-9]+"],
    "Google Tag Manager":[r"googletagmanager\.com"],
    "Facebook Pixel":   [r"connect\.facebook\.net", r"fbq\("],
    "Hotjar":           [r"hotjar\.com"],
    "Mixpanel":         [r"mixpanel\.com"],
    # Security
    "reCAPTCHA":        [r"recaptcha", r"google\.com/recaptcha"],
    "hCaptcha":         [r"hcaptcha\.com"],
    "Stripe":           [r"js\.stripe\.com"],
    "PayPal":           [r"paypal\.com"],
    "Sentry":           [r"sentry\.io"],
}

def fingerprint_tech(body, headers):
    found = {}
    hdr_str = " ".join(f"{k}:{v}" for k,v in headers.items()).lower()
    combined = body[:50000].lower() + " " + hdr_str
    
    categories = {
        "Frontend Framework": ["React","Vue.js","Angular","Next.js","Nuxt.js","Svelte","jQuery","Bootstrap","Tailwind"],
        "CMS / Platform":     ["WordPress","Drupal","Joomla","Magento","Shopify","Wix","Squarespace","Webflow","Ghost"],
        "Backend / Language": ["PHP","Python/Django","Python/Flask","Node.js/Express","Ruby on Rails","Java/Spring","ASP.NET","Go"],
        "Web Server":         ["Nginx","Apache","IIS","LiteSpeed","Caddy"],
        "CDN / Cloud":        ["Cloudflare","AWS CloudFront","AWS S3","Google Cloud","Azure","Fastly","Varnish"],
        "Analytics":          ["Google Analytics","Google Tag Manager","Facebook Pixel","Hotjar","Mixpanel"],
        "Other":              ["reCAPTCHA","hCaptcha","Stripe","PayPal","Sentry"],
    }
    
    for cat, techs in categories.items():
        for tech in techs:
            if tech in TECH_SIGS:
                for pat in TECH_SIGS[tech]:
                    if re.search(pat, combined, re.IGNORECASE):
                        found.setdefault(cat, []).append(tech)
                        break
    return found

# ─────────────────────────────────────────────────────────
# Security Analysis
# ─────────────────────────────────────────────────────────
def check_email_security(dns_records):
    issues = []
    good   = []
    
    # SPF
    spf = [r for r in dns_records.get("TXT",[]) if "v=spf1" in r.lower()]
    if spf:
        good.append(f"SPF record found: {spf[0][:70]}")
        if "~all" in spf[0]: warn_msg = "SPF uses ~all (softfail) — consider -all (hardfail)"
        elif "-all" in spf[0]: warn_msg = None
        else: warn_msg = "SPF missing -all or ~all directive"
        if warn_msg: issues.append(("MEDIUM", warn_msg, "Use -all to reject unauthorized senders."))
    else:
        issues.append(("HIGH","No SPF record","Add SPF TXT record to prevent email spoofing."))
    
    # DMARC
    dmarc = dns_records.get("DMARC",[])
    if dmarc:
        good.append(f"DMARC record: {dmarc[0][:70]}")
        if "p=none" in dmarc[0].lower():
            issues.append(("MEDIUM","DMARC policy is 'none' (monitoring only)",
                           "Upgrade to p=quarantine or p=reject."))
        elif "p=reject" in dmarc[0].lower():
            good.append("DMARC policy: reject (strongest)")
    else:
        issues.append(("HIGH","No DMARC record",
                       "Add _dmarc TXT record: v=DMARC1; p=reject; rua=mailto:dmarc@yourdomain.com"))
    
    # DKIM (check via common selectors)
    return issues, good

def check_ssl_security(domain):
    issues = []
    good   = []
    ssl_info = {}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                ssl_info["protocol"] = ssock.version()
                ssl_info["cipher"]   = ssock.cipher()[0]
                ssl_info["issuer"]   = dict(x[0] for x in cert.get("issuer",[]))
                ssl_info["subject"]  = dict(x[0] for x in cert.get("subject",[]))
                ssl_info["not_after"]= cert.get("notAfter","")
                ssl_info["sans"]     = [v for t,v in cert.get("subjectAltName",[]) if t=="DNS"]
                ssl_info["valid"]    = True
                
                good.append(f"TLS {ssl_info['protocol']} · {ssl_info['cipher']}")
                good.append(f"Issuer: {ssl_info['issuer'].get('organizationName','?')}")
                good.append(f"Expires: {ssl_info['not_after']}")
                
                if ssl_info["not_after"]:
                    try:
                        exp = datetime.strptime(ssl_info["not_after"], "%b %d %H:%M:%S %Y %Z")
                        days = (exp - datetime.utcnow()).days
                        if days < 14:   issues.append(("CRITICAL",f"Certificate expires in {days} days!","Renew immediately."))
                        elif days < 30: issues.append(("HIGH",f"Certificate expires in {days} days","Plan renewal now."))
                        elif days < 90: issues.append(("LOW",f"Certificate expires in {days} days","Schedule renewal."))
                        else:           good.append(f"Certificate valid for {days} more days")
                    except: pass
                
                if ssl_info["protocol"] in ("TLSv1","TLSv1.1","SSLv3"):
                    issues.append(("HIGH",f"Outdated TLS: {ssl_info['protocol']}",
                                   "Disable TLS 1.0/1.1. Use TLS 1.2+ (prefer TLS 1.3)."))
                
                sans = ssl_info.get("sans",[])
                if sans: good.append(f"SANs: {', '.join(sans[:5])}")
    except ssl.SSLCertVerificationError as e:
        issues.append(("CRITICAL","SSL certificate invalid/untrusted",str(e)))
        ssl_info["valid"] = False
    except Exception as e:
        issues.append(("MEDIUM",f"SSL check failed: {e}","Ensure HTTPS is enabled on port 443."))
        ssl_info["valid"] = None
    return issues, good, ssl_info

def check_security_headers(headers):
    checks = {
        "Strict-Transport-Security": ("HSTS",         lambda v: "max-age" in v.lower()),
        "Content-Security-Policy":   ("CSP",          lambda v: bool(v) and "unsafe-inline" not in v),
        "X-Content-Type-Options":    ("MIME block",   lambda v: "nosniff" in v.lower()),
        "X-Frame-Options":           ("Clickjack",    lambda v: v.lower() in ("deny","sameorigin")),
        "Referrer-Policy":           ("Referrer ctrl",lambda v: bool(v)),
        "Permissions-Policy":        ("Perms policy", lambda v: bool(v)),
    }
    issues = []
    good   = []
    for hdr, (label, chk) in checks.items():
        v = headers.get(hdr,"")
        if v and chk(v): good.append(f"{hdr}: {v[:60]}")
        elif v:          issues.append(("LOW",  f"Weak {label} ({hdr})", f"Review value: {v[:60]}"))
        else:            issues.append(("MEDIUM",f"Missing {hdr} ({label})", f"Add this security header."))
    
    # Info leaking
    for h in ["Server","X-Powered-By","X-AspNet-Version","X-Generator"]:
        if headers.get(h):
            issues.append(("LOW",f"Header exposes info: {h}: {headers[h]}",
                           f"Remove or obfuscate the '{h}' header."))
    return issues, good

# ─────────────────────────────────────────────────────────
# Score
# ─────────────────────────────────────────────────────────
def compute_score(all_issues):
    score = 100
    weights = {"CRITICAL":-25,"HIGH":-12,"MEDIUM":-6,"LOW":-2}
    for sev,*_ in all_issues:
        score += weights.get(sev,0)
    return max(0, score)

def score_bar(score):
    width = 50
    filled = int(width * score / 100)
    col = C.GREEN if score>=75 else (C.YELLOW if score>=50 else C.RED)
    bar = f"{col}{'█'*filled}{C.GRAY}{'░'*(width-filled)}{C.R}"
    grade = "A" if score>=85 else ("B" if score>=70 else ("C" if score>=50 else ("D" if score>=30 else "F")))
    return bar, grade

def print_issues(issues, good=None):
    ORDER = ["CRITICAL","HIGH","MEDIUM","LOW"]
    COLS  = {"CRITICAL":C.RED,"HIGH":C.RED,"MEDIUM":C.YELLOW,"LOW":C.BLUE}
    for sev,issue,fix in sorted(issues, key=lambda x: ORDER.index(x[0]) if x[0] in ORDER else 4):
        col = COLS.get(sev, C.GRAY)
        print(f"\n  {col}[{sev}]{C.R} {C.B}{issue}{C.R}")
        print(f"  {C.GRAY}  ↳ Fix:{C.R} {fix}")
    if good:
        for g in good: ok(g)

# ─────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────
def main():
    banner()
    if len(sys.argv) < 2:
        print(f"  {C.YELLOW}Usage:{C.R}  python domain_recon.py <domain>")
        print(f"  {C.GRAY}  e.g.  python domain_recon.py example.com{C.R}")
        sys.exit(1)
    
    raw = sys.argv[1].strip().lower()
    raw = re.sub(r'^https?://', '', raw).rstrip("/")
    domain = raw.split("/")[0]
    
    base_https = f"https://{domain}"
    base_http  = f"http://{domain}"
    
    start = time.time()
    all_issues = []
    
    print(f"  {C.B}Target :{C.R} {C.WHITE}{domain}{C.R}")
    print(f"  {C.B}Time   :{C.R} {C.GRAY}{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}{C.R}")
    print(f"  {C.GRAY}⚠  Only analyse domains you own or have permission to test.{C.R}")

    # ══ 1. DNS Records ════════════════════════════════════
    section("DNS Records", "🌐")
    print(f"  {C.GRAY}Querying all record types via Google DNS-over-HTTPS …{C.R}")
    dns_records = get_all_dns(domain)
    
    type_order = ["A","AAAA","MX","NS","TXT","CNAME","SOA","CAA","SPF","DMARC"]
    for rtype in type_order:
        recs = dns_records.get(rtype, [])
        if not recs: continue
        print(f"\n  {C.B}{C.CYAN}{rtype:<8}{C.R}")
        for r in recs[:6]:
            item(f"{C.GRAY}{r[:90]}{C.R}")
    
    a_records = dns_records.get("A",[])
    primary_ip = a_records[0] if a_records else None
    
    if primary_ip:
        ok(f"Primary IP: {primary_ip}")
        ptr = reverse_dns(primary_ip)
        if ptr: info(f"Reverse DNS (PTR): {ptr}")
    else:
        bad("No A record found — domain may not resolve")

    # ══ 2. WHOIS ══════════════════════════════════════════
    section("WHOIS Information", "📋")
    print(f"  {C.GRAY}Querying WHOIS …{C.R}")
    whois_raw = whois_query(domain)
    whois = parse_whois(whois_raw)
    
    fields = [
        ("Registrar",   whois.get("registrar","")),
        ("Created",     whois.get("creation_date","")),
        ("Expires",     whois.get("expiry_date","")),
        ("Updated",     whois.get("updated_date","")),
        ("Org",         whois.get("registrant_org","")),
        ("Country",     whois.get("registrant_country","")),
        ("DNSSEC",      whois.get("dnssec","")),
    ]
    for label, value in fields:
        if value: info(f"{label:<12}: {value}")
    
    ns = whois.get("name_servers",[])
    if ns:
        info(f"Name Servers :")
        for n in ns[:4]: item(n)
    
    whois_emails = whois.get("emails",[])
    if whois_emails:
        info(f"WHOIS emails :")
        for e in whois_emails[:5]: item(f"📧 {e}")
    
    # Expiry warning
    expiry_str = whois.get("expiry_date","")
    if expiry_str:
        for fmt in ["%Y-%m-%dT%H:%M:%SZ","%Y-%m-%d","%d-%b-%Y","%Y-%m-%dT%H:%M:%S"]:
            try:
                exp = datetime.strptime(expiry_str[:19], fmt[:len(expiry_str[:19])])
                days = (exp - datetime.utcnow()).days
                if days < 30:   all_issues.append(("CRITICAL",f"Domain expires in {days} days!","Renew domain immediately."))
                elif days < 90: all_issues.append(("HIGH",f"Domain expires in {days} days","Renew soon."))
                else:           ok(f"Domain valid for {days} more days")
                break
            except: pass

    # ══ 3. Geolocation ════════════════════════════════════
    section("IP Geolocation", "📍")
    if primary_ip:
        geo = geolocate_ip(primary_ip)
        draw_geo_card(geo, primary_ip)
        
        # Multiple IPs
        if len(a_records) > 1:
            print(f"\n  {C.B}Additional IPs:{C.R}")
            for ip in a_records[1:5]:
                g = geolocate_ip(ip)
                if g:
                    flag = get_flag(g.get("countryCode",""))
                    item(f"{ip:<18} {flag} {g.get('city','?')}, {g.get('country','?')}  [{g.get('isp','?')[:40]}]")
    else:
        warn("No IP to geolocate")

    # ══ 4. Subdomain Enumeration ══════════════════════════
    section("Subdomain Enumeration", "🔍")
    all_subs = set()
    
    # A. Certificate Transparency (crt.sh)
    print(f"  {C.GRAY}① Certificate Transparency (crt.sh) …{C.R}", end="", flush=True)
    crt_subs = crtsh_subdomains(domain)
    all_subs |= crt_subs
    print(f"  {C.GREEN}found {len(crt_subs)}{C.R}")
    
    # B. HackerTarget
    print(f"  {C.GRAY}② HackerTarget API …{C.R}", end="", flush=True)
    ht_subs = hackertarget_subdomains(domain)
    all_subs |= ht_subs
    print(f"  {C.GREEN}found {len(ht_subs)}{C.R}")
    
    # C. DNS Brute-force
    print(f"  {C.GRAY}③ DNS brute-force ({len(SUBDOMAIN_WORDLIST)} words) …{C.R}")
    bf_results = bruteforce_subdomains(domain, SUBDOMAIN_WORDLIST)
    bf_subs = {r["subdomain"] for r in bf_results}
    all_subs |= bf_subs
    
    # Resolve all discovered subs
    print(f"\n  {C.B}Resolving {len(all_subs)} unique subdomains …{C.R}")
    resolved = []
    subs_list = sorted(all_subs)
    
    # Already have bf_results resolved; resolve crt+ht ones
    resolved_map = {r["subdomain"]: r["ips"] for r in bf_results}
    
    extra_subs = all_subs - bf_subs
    def _res(s):
        ips = resolve_host(s, timeout=2)
        return s, ips
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=40) as ex:
        futures = {ex.submit(_res, s): s for s in extra_subs}
        done = 0
        for f in concurrent.futures.as_completed(futures):
            done += 1
            s, ips = f.result()
            if ips: resolved_map[s] = ips
            progress_scan(done, len(extra_subs), len(resolved_map), s[:20] if s else "")
    if extra_subs: print()
    
    # Print results grouped by IP
    print(f"\n  {C.B}Discovered Subdomains ({len(resolved_map)}){C.R}\n")
    for sub, ips in sorted(resolved_map.items()):
        ip_str = ips[0] if ips else "?"
        # Quick geo tag
        geo = geolocate_ip(ip_str) if ips else None
        flag = get_flag(geo.get("countryCode","")) if geo else "  "
        country = geo.get("country","?")[:18] if geo else "?"
        port_flags = ""
        if check_port(sub, 443, timeout=1): port_flags += f" {C.GREEN}[HTTPS]{C.R}"
        elif check_port(sub, 80, timeout=1): port_flags += f" {C.YELLOW}[HTTP]{C.R}"
        print(f"  {C.GREEN}◉{C.R}  {C.B}{sub:<45}{C.R}  {ip_str:<16}  {flag} {country}{port_flags}")

    # ══ 5. Email Harvesting ═══════════════════════════════
    section("Email Address Harvesting", "📧")
    print(f"  {C.GRAY}Crawling pages for email addresses …{C.R}")
    page_result = harvest_emails_from_pages(base_https, domain)
    if not page_result["domain"] and not page_result["other"]:
        page_result = harvest_emails_from_pages(base_http, domain)

    # Merge with WHOIS emails (classify whois emails too)
    for e in whois_emails:
        e = e.lower().strip()
        parts = e.split("@")
        if len(parts) == 2:
            host = parts[1]
            if host == domain or host.endswith(f".{domain}"):
                page_result["domain"].add(e)
            elif host not in FREEMAIL_DOMAINS:
                page_result["other"].add(e)

    domain_emails = sorted(page_result["domain"])
    other_emails  = sorted(page_result["other"])
    all_emails    = set(domain_emails) | set(other_emails)

    # ── Domain-specific emails (the important ones) ──
    ADMIN_PREFIXES = ["admin","webmaster","info","contact","support","help",
                      "abuse","security","privacy","noreply","no-reply",
                      "sales","billing","legal","hr","careers","jobs",
                      "hello","team","press","media","marketing"]

    if domain_emails:
        admin_d   = [e for e in domain_emails if any(e.startswith(p+"@") or e.startswith(p+".") for p in ADMIN_PREFIXES)]
        personal_d= [e for e in domain_emails if e not in admin_d]

        print(f"\n  {C.B}{C.GREEN}✅ Domain Emails  @{domain}  ({len(domain_emails)} found){C.R}")
        if admin_d:
            print(f"  {C.B}  Generic / Role-based:{C.R}")
            for e in admin_d:
                print(f"  {C.GREEN}◉{C.R}  {C.B}{e}{C.R}")
        if personal_d:
            print(f"  {C.B}  Personal / Staff:{C.R}")
            for e in personal_d[:30]:
                print(f"  {C.CYAN}◉{C.R}  {e}")
    else:
        warn(f"No @{domain} email addresses found in page source")
        info("They may be obfuscated with JS or images — check /contact manually")

    # ── Other (non-freemail) emails found on page ──
    if other_emails:
        print(f"\n  {C.B}{C.YELLOW}⚡ Other Emails Found on Page  ({len(other_emails)}){C.R}")
        info("(These use different domains — may be partners, services, or staff)")
        for e in other_emails[:15]:
            print(f"  {C.YELLOW}◉{C.R}  {e}")

    if not all_emails:
        warn("No email addresses found anywhere on this domain")

    info("Tip: Try /contact, /about, /team, /staff pages for more emails")

    # ══ 6. Tech Stack ═════════════════════════════════════
    section("Technology Stack Detection", "⚙️")
    print(f"  {C.GRAY}Fetching page for fingerprinting …{C.R}")
    body, page_headers, code, err = fetch(base_https)
    if not body:
        body, page_headers, code, err = fetch(base_http)
    
    if body:
        ok(f"HTTP {code}  ({len(body):,} bytes)")
        tech = fingerprint_tech(body, page_headers)
        if tech:
            for cat, techs in tech.items():
                print(f"\n  {C.B}{C.MAGENTA}{cat}{C.R}")
                for t in techs: item(f"{'⚡'} {t}")
        else:
            warn("No common frameworks detected")
        
        # Generator meta
        gen_match = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)["\']', body, re.IGNORECASE)
        if gen_match: info(f"Generator meta: {gen_match.group(1)}")
    else:
        warn(f"Could not fetch web page: {err}")

    # ══ 7. SSL Security ═══════════════════════════════════
    section("SSL / TLS Security", "🔒")
    ssl_issues, ssl_good, ssl_info = check_ssl_security(domain)
    print_issues(ssl_issues, ssl_good)
    all_issues += ssl_issues

    # ══ 8. Security Headers ═══════════════════════════════
    section("HTTP Security Headers", "🛡️")
    if body:
        hdr_issues, hdr_good = check_security_headers(page_headers)
        print_issues(hdr_issues, hdr_good)
        all_issues += hdr_issues
    else:
        warn("No headers available (page fetch failed)")

    # ══ 9. Email Security (SPF/DMARC) ═════════════════════
    section("Email Security (SPF · DMARC · DKIM)", "📨")
    email_issues, email_good = check_email_security(dns_records)
    print_issues(email_issues, email_good)
    all_issues += email_issues
    
    # DKIM selector hints
    dkim_selectors = ["default","google","mail","smtp","dkim","k1","selector1","selector2","mxvault","mandrill","sendgrid","ses"]
    print(f"\n  {C.B}Checking common DKIM selectors …{C.R}")
    dkim_found = []
    for sel in dkim_selectors:
        recs = dns_query(f"{sel}._domainkey.{domain}", "TXT")
        if recs:
            dkim_found.append(sel)
    if dkim_found:
        ok(f"DKIM selectors found: {', '.join(dkim_found)}")
    else:
        warn("No common DKIM selectors found (try: google, default, mail)")

    # ══ 10. Open Ports (quick check) ══════════════════════
    section("Common Port Status", "🔌")
    quick_ports = [21,22,25,80,443,3306,3389,5432,6379,8080,8443,27017]
    print(f"  {C.GRAY}Checking {len(quick_ports)} common ports …{C.R}")
    
    DANGEROUS = {21,23,3306,3389,5432,6379,27017}
    for p in quick_ports:
        if primary_ip:
            is_open = check_port(primary_ip, p, timeout=2)
            if is_open:
                col = C.RED if p in DANGEROUS else C.GREEN
                name = {21:"FTP",22:"SSH",25:"SMTP",80:"HTTP",443:"HTTPS",
                        3306:"MySQL",3389:"RDP",5432:"PostgreSQL",
                        6379:"Redis",8080:"HTTP-Alt",8443:"HTTPS-Alt",27017:"MongoDB"}.get(p,str(p))
                danger = f"  {C.RED}⚠ Should NOT be public{C.R}" if p in DANGEROUS else ""
                print(f"  {col}[OPEN]{C.R}  {p:<6} {name}{danger}")
                if p in DANGEROUS:
                    all_issues.append(("HIGH",f"Port {p} ({name}) publicly open",
                                       "Restrict with firewall rules. Never expose databases publicly."))

    # ══ 11. Final Score ═══════════════════════════════════
    section("📊  Security Score & Summary", "🏆")
    
    score = compute_score(all_issues)
    bar, grade = score_bar(score)
    
    # Category breakdown
    cats = {"CRITICAL": [i for i in all_issues if i[0]=="CRITICAL"],
            "HIGH":     [i for i in all_issues if i[0]=="HIGH"],
            "MEDIUM":   [i for i in all_issues if i[0]=="MEDIUM"],
            "LOW":      [i for i in all_issues if i[0]=="LOW"]}
    
    elapsed = time.time() - start
    
    print(f"""
  ┌──────────────────────────────────────────────────────────────┐
  │  {C.B}Domain Security Report{C.R}                                       │
  │  Domain  : {C.WHITE}{domain:<50}{C.R}│
  │  Scanned : {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'):<50}  │
  ├──────────────────────────────────────────────────────────────┤
  │  Score   : {C.B}{grade}  {score}/100{C.R:<10}                                   │
  │  [{bar}]   │
  ├──────────────────────────────────────────────────────────────┤
  │  {C.RED}Critical : {len(cats['CRITICAL']):<3}{C.R}  {C.RED}High : {len(cats['HIGH']):<3}{C.R}  {C.YELLOW}Medium : {len(cats['MEDIUM']):<3}{C.R}  {C.BLUE}Low : {len(cats['LOW']):<3}{C.R}              │
  │  Subdomains found : {len(resolved_map):<5}                                     │
  │  Emails found     : {len(all_emails):<5}                                     │
  │  Scan time        : {elapsed:.1f}s                                         │
  └──────────────────────────────────────────────────────────────┘""")
    
    if all_issues:
        print(f"\n  {C.B}Top Issues to Fix:{C.R}")
        ORDER=["CRITICAL","HIGH","MEDIUM","LOW"]
        COLS={"CRITICAL":C.RED,"HIGH":C.RED,"MEDIUM":C.YELLOW,"LOW":C.BLUE}
        seen=set()
        for sev,issue,fix in sorted(all_issues,key=lambda x:ORDER.index(x[0]) if x[0] in ORDER else 4):
            if issue in seen: continue
            seen.add(issue)
            col=COLS.get(sev,C.GRAY)
            print(f"\n  {col}[{sev}]{C.R} {C.B}{issue}{C.R}")
            print(f"  {C.GRAY}  ↳{C.R} {fix}")
    
    print(f"\n{C.GRAY}{'─'*68}{C.R}")
    print(f"{C.RED}  ⚠  Only analyse domains you own or have written permission to test.{C.R}\n")

if __name__ == "__main__":
    main()