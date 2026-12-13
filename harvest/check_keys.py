"""Check every SUBQ_KEY_n with one tiny request. Prints only the key NAME and the result (never the key)."""
import json, os, sys, urllib.error, urllib.request
from .subq import URL, load_keys

def one(key, model):
    body = {"model": model, "messages": [{"role": "user", "content": "Reply with: ok"}], "max_tokens": 20, "reasoning_effort": "low"}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            json.load(r); return "OK", ""
    except urllib.error.HTTPError as e:
        try: err = json.loads(e.read().decode("utf-8", "replace")).get("error") or {}
        except Exception: err = {}
        code = (err.get("code") or err.get("type") or "") if isinstance(err, dict) else str(err)
        kind = {401: "auth (bad key)", 402: "no credit", 429: "rate limit (key works; retry later)"}.get(e.code, "")
        if e.code == 403: kind = {"model_not_allowed": "model not allowed for this key", "org_suspended": "account suspended"}.get(code, "forbidden")
        return "FAIL", f"HTTP {e.code} {code} {kind}".strip()
    except Exception as e:
        return "FAIL", f"network: {type(e).__name__}"

def main():
    models = sys.argv[1:] or ["subq-savant-1.4"]
    keys = load_keys()
    lines = ["| key | model | result | detail |", "|---|---|---|---|"]
    if not keys: lines.append("| (none) | | FAIL | no SUBQ_KEY_* secret found |")
    for name, key in keys:
        for m in models:
            ok, why = one(key, m); lines.append(f"| {name} | {m} | {ok} | {why} |")
    out = "\n".join(lines); print(out)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s: open(s, "a").write("### SubQ key check\n\n" + out + "\n\nSubQ's API shows no remaining-credit number; see each account's SubQ dashboard for the balance.\n")

if __name__ == "__main__":
    main()
