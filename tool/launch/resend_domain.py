#!/usr/bin/env python3
"""Sets up wcgill.com as a Resend sending domain, with its DNS on Cloudflare.

    RESEND_API_KEY=re_... CLOUDFLARE_API_TOKEN=... python3 tool/launch/resend_domain.py

Idempotent: reuses the Resend domain if it exists, creates only the DNS
records that are missing (DKIM TXT on the root, and the `send.` MX + SPF
Resend uses for bounces, so the root's own mail setup is untouched), then
asks Resend to verify. Prints only record names and statuses, never keys.
Sign-in mail then goes out as "Word Wizard <signin@wcgill.com>" through
smtp.resend.com (supabase/config.toml).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

DOMAIN = os.environ.get("MAIL_DOMAIN", "wcgill.com")
ZONE = os.environ.get("CF_ZONE", "wcgill.com")


def call(method, url, token, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "word-wizard-setup/1.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {url.split('?')[0]}: HTTP {e.code} {e.read()[:300]!r}")


def main():
    resend = os.environ["RESEND_API_KEY"]
    cf = os.environ["CLOUDFLARE_API_TOKEN"]
    rs = "https://api.resend.com"
    domains = call("GET", f"{rs}/domains", resend).get("data", [])
    dom = next((d for d in domains if d["name"] == DOMAIN), None)
    if dom is None:
        dom = call("POST", f"{rs}/domains", resend, {"name": DOMAIN, "region": "us-east-1"})
        print(f"created Resend domain {DOMAIN}")
    dom = call("GET", f"{rs}/domains/{dom['id']}", resend)

    cfa = "https://api.cloudflare.com/client/v4"
    zone = call("GET", f"{cfa}/zones?name={ZONE}", cf)["result"][0]["id"]
    for rec in dom.get("records", []):
        rtype, name, value = rec["type"], rec["name"], rec["value"]
        fqdn = name if name.endswith(ZONE) else f"{name}.{ZONE}"
        have = call("GET", f"{cfa}/zones/{zone}/dns_records?type={rtype}&name={fqdn}", cf)["result"]
        if any(h["content"].strip('"') == value.strip('"') for h in have):
            print(f"ok      {rtype:4} {fqdn}")
            continue
        body = {"type": rtype, "name": fqdn, "content": value, "ttl": 1, "proxied": False}
        if rtype == "MX":
            body["priority"] = int(rec.get("priority", 10))
        call("POST", f"{cfa}/zones/{zone}/dns_records", cf, body)
        print(f"created {rtype:4} {fqdn}")

    call("POST", f"{rs}/domains/{dom['id']}/verify", resend, {})
    for _ in range(20):
        status = call("GET", f"{rs}/domains/{dom['id']}", resend).get("status")
        if status in ("verified", "failed"):
            break
        time.sleep(15)
    print(f"Resend domain {DOMAIN}: {status}")
    return 0 if status == "verified" else 1


if __name__ == "__main__":
    sys.exit(main())
