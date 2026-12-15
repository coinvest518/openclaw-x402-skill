#!/usr/bin/env python3
"""x402 Bazaar agent: discover, inspect, and pay for x402 services.

Browse/search/inspect need no keys. Paid calls need EVM_PRIVATE_KEY in the
environment or a local .env (dedicated small-balance Base wallet only) and
respect MAX_SPEND_PER_CALL (default 0.10 USDC). Never paste a private key
into a chat; it belongs only in your own .env.
"""
import base64, json, os, re, secrets, sys, time, urllib.request, urllib.error

DISCOVERY = [
    "https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources",
    "https://facilitator.payai.network/discovery/resources",
]
USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

def load_env():
    if os.path.exists(".env"):
        for line in open(".env"):
            m = re.match(r'\s*([A-Z_][A-Z0-9_]*)\s*=\s*"?([^"\n]*)"?', line)
            if m: os.environ.setdefault(m.group(1), m.group(2))

def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "openclaw-x402-skill/1.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def fetch_catalog(limit=2000):
    items, seen = [], set()
    for base in DISCOVERY:
        try:
            data = get_json(f"{base}?limit={limit}")
        except Exception as e:
            print(f"(catalog {base} unavailable: {e})", file=sys.stderr); continue
        for it in data.get("items", data.get("resources", [])):
            url = it.get("resource") or it.get("url")
            if url and url not in seen:
                seen.add(url); items.append(it)
    return items

def price_usd(it):
    for a in it.get("accepts", []):
        amt = a.get("amount") or a.get("maxAmountRequired")
        if amt is not None:
            try: return int(amt) / 1_000_000
            except (TypeError, ValueError): pass
    return None

def show(items, title):
    print(f"x402 Bazaar — {len(items)} services ({title})\n")
    for i, it in enumerate(items[:25], 1):
        p = price_usd(it)
        print(f"{i:2}. {(it.get('description') or it.get('resource',''))[:80]}")
        print(f"    URL:   {it.get('resource')}")
        print(f"    Type:  {it.get('type','http')}   Price: {'$%.6f USDC' % p if p is not None else 'see 402'}")
    if len(items) > 25: print(f"    …and {len(items)-25} more")

def inspect(url):
    req = urllib.request.Request(url, headers={"User-Agent": "openclaw-x402-skill/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"{r.status} OK (no payment required)\n{r.read()[:2000].decode('utf-8','replace')}")
            return None
    except urllib.error.HTTPError as e:
        if e.code != 402:
            print(f"{e.code} {e.reason}\n{e.read()[:1000].decode('utf-8','replace')}"); return None
        hdr = e.headers.get("PAYMENT-REQUIRED") or e.headers.get("payment-required")
        body = e.read()
        reqs = None
        if hdr:
            reqs = json.loads(base64.b64decode(hdr))
        elif body:
            try: reqs = json.loads(body)
            except ValueError: pass
        print(f"402 Payment Required — {url}")
        for a in (reqs or {}).get("accepts", []):
            amt = a.get("amount") or a.get("maxAmountRequired")
            print(f"  scheme={a.get('scheme')} network={a.get('network')} "
                  f"amount=${int(amt)/1e6:.6f} USDC payTo={a.get('payTo')}")
        return reqs

def pay_and_call(url):
    load_env()
    key = os.environ.get("EVM_PRIVATE_KEY")
    if not key:
        print("EVM_PRIVATE_KEY not set — add it to your local .env (dedicated agent wallet). Browse/inspect need no key."); return 1
    cap = float(os.environ.get("MAX_SPEND_PER_CALL", "0.10"))
    reqs = inspect(url)
    if not reqs: return 0
    offer = next((a for a in reqs.get("accepts", [])
                  if a.get("network") in ("eip155:8453", "base") and a.get("scheme") == "exact"), None)
    if not offer:
        print("No Base exact-scheme offer; this skill pays Base USDC only."); return 1
    amount = int(offer.get("amount") or offer["maxAmountRequired"])
    if amount / 1e6 > cap:
        print(f"Spend limit exceeded: ${amount/1e6:.6f} > MAX_SPEND_PER_CALL ${cap}. Refusing."); return 1
    try:
        from eth_account import Account
        from eth_account.messages import encode_typed_data
    except ImportError:
        print("Paid calls need eth-account: pip install -r requirements.txt"); return 1
    acct = Account.from_key(key)
    now = int(time.time())
    auth = {"from": acct.address, "to": offer["payTo"], "value": amount,
            "validAfter": 0, "validBefore": now + int(offer.get("maxTimeoutSeconds", 300)),
            "nonce": "0x" + secrets.token_hex(32)}
    extra = offer.get("extra") or {}
    typed = {"types": {
                "EIP712Domain": [{"name": "name", "type": "string"}, {"name": "version", "type": "string"},
                                 {"name": "chainId", "type": "uint256"}, {"name": "verifyingContract", "type": "address"}],
                "TransferWithAuthorization": [{"name": "from", "type": "address"}, {"name": "to", "type": "address"},
                    {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
                    {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]},
             "primaryType": "TransferWithAuthorization",
             "domain": {"name": extra.get("name", "USD Coin"), "version": extra.get("version", "2"),
                        "chainId": 8453, "verifyingContract": offer.get("asset", USDC_BASE)},
             "message": auth}
    signed = acct.sign_message(encode_typed_data(full_message=typed))
    payload = {"x402Version": reqs.get("x402Version", 2), "resource": reqs.get("resource"),
               "accepted": offer,
               "payload": {"signature": "0x" + signed.signature.hex().removeprefix("0x"),
                           "authorization": {**auth, "value": str(amount),
                                             "validAfter": str(auth["validAfter"]),
                                             "validBefore": str(auth["validBefore"])}}}
    header = base64.b64encode(json.dumps(payload).encode()).decode()
    req = urllib.request.Request(url, headers={"User-Agent": "openclaw-x402-skill/1.1",
                                               "PAYMENT-SIGNATURE": header, "X-PAYMENT": header})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f"Paid ${amount/1e6:.6f} USDC on Base — {r.status} OK")
            print(r.read()[:4000].decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        print(f"Payment rejected: {e.code}\n{e.read()[:2000].decode('utf-8','replace')}"); return 1
    return 0

def main(argv):
    cmd = " ".join(argv).strip().lower()
    if not cmd or cmd in ("-h", "--help"):
        print(__doc__); print('Examples: agent.py "list services" | "find weather" | "services under 0.01" | "inspect <url>" | "call <url>"'); return 0
    m_url = re.search(r"https?://\S+", " ".join(argv)); url = m_url.group(0) if m_url else None
    if "inspect" in cmd and url:
        inspect(url); return 0
    if ("call" in cmd or "pay" in cmd) and url:
        return pay_and_call(url)
    items = fetch_catalog()
    m = re.search(r"under\s+([0-9.]+)", cmd)
    if m:
        cap = float(m.group(1))
        show([i for i in items if (price_usd(i) or 9e9) <= cap], f"under ${cap}"); return 0
    if "mcp" in cmd:
        show([i for i in items if i.get("type") == "mcp"], "MCP tools"); return 0
    if "http" in cmd:
        show([i for i in items if i.get("type", "http") == "http"], "HTTP services"); return 0
    kw = re.sub(r"\b(list|find|search|for|services?|apis?|x402|bazaar|the|cheapest|show|me)\b", " ", cmd).split()
    if kw:
        hits = [i for i in items if all(k in json.dumps(i).lower() for k in kw)]
        show(hits, " ".join(kw)); return 0
    show(items, "all"); return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
