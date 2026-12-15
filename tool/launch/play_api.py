#!/usr/bin/env python3
"""Minimal Google Play Developer API client using the RevenueCat service account.

    WORDWIZARD_REVENUECAT_SA_JSON_B64=... python3 tool/launch/play_api.py GET <path>
    ... python3 tool/launch/play_api.py POST <path> '<json body>'

<path> is relative to /androidpublisher/v3/applications/com.willcharlesgill.wordwizard
(e.g. "subscriptions", "onetimeproducts"). Standard library + openssl only;
the key comes from the environment and is never written out except to a
0600 temp file for signing, deleted at once. Used by create_play_products.py.
"""
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

PACKAGE = "com.willcharlesgill.wordwizard"
BASE = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}"


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=")


def token():
    sa = json.loads(base64.b64decode(os.environ["WORDWIZARD_REVENUECAT_SA_JSON_B64"]))
    now = int(time.time())
    head = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claims = _b64(json.dumps({
        "iss": sa["client_email"], "scope": "https://www.googleapis.com/auth/androidpublisher",
        "aud": "https://oauth2.googleapis.com/token", "iat": now, "exp": now + 600}).encode())
    fd, path = tempfile.mkstemp()
    try:
        os.write(fd, sa["private_key"].encode()); os.close(fd)
        sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", path],
                             input=head + b"." + claims, capture_output=True, check=True).stdout
    finally:
        os.remove(path)
    jwt = (head + b"." + claims + b"." + _b64(sig)).decode()
    data = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                   "assertion": jwt}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))["access_token"]


def call(method, path, body=None, tok=None, query=None):
    url = f"{BASE}/{path}" if path else BASE
    if query:
        url += "?" + urllib.parse.urlencode(query)
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {tok or token()}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except ValueError:
            return e.code, {}


if __name__ == "__main__":
    m, p = sys.argv[1], sys.argv[2]
    b = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
    status, out = call(m, p, b)
    print(status, json.dumps(out, indent=1)[:3000])
