#!/usr/bin/env python3
"""Cloudflare Workers AI image generation (FLUX-1-schnell, gratis).
Usage: python3 generate_image.py "<prompt>" <out.jpg>"""
import json, sys, os, urllib.request, urllib.error

# Butuh CLOUDFLARE_ACCOUNT_ID + CLOUDFLARE_API_TOKEN
# (token: dash.cloudflare.com/profile/api-tokens, izin Workers AI).
ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
MODEL = "@cf/black-forest-labs/flux-1-schnell"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

prompt, out = sys.argv[1], sys.argv[2]
body = json.dumps({"prompt": prompt}).encode("utf-8")
url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL}"
req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": UA}, method="POST")
token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
if not ACCOUNT_ID or not token:
    print("Set dulu: export CLOUDFLARE_ACCOUNT_ID=... CLOUDFLARE_API_TOKEN=...")
    sys.exit(2)
req.add_header("Authorization", "Bearer " + token)
try:
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=180) as resp:
        ctype = resp.headers.get("Content-Type", "")
        raw = resp.read()
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode("utf-8", "replace")[:800])
    sys.exit(1)
if ctype.startswith("application/json") or raw[:1] == b"{":
    import base64
    d = json.loads(raw.decode("utf-8", "replace"))
    img_b64 = (d.get("result") or {}).get("image")
    if img_b64:
        data = base64.b64decode(img_b64)
        open(out, "wb").write(data)
        print(f"saved {out} ({len(data)} bytes, base64 json)")
        sys.exit(0)
    print("JSON response:", raw.decode("utf-8", "replace")[:800])
    sys.exit(1)
open(out, "wb").write(raw)
print(f"saved {out} ({len(raw)} bytes, {ctype})")
