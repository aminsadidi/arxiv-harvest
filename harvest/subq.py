"""SubQ chat-completions client (OpenAI-compatible, https://api.subq.ai/v1) with several keys.

Keys come from repo secrets SUBQ_KEY_1, SUBQ_KEY_2, ... (env vars, or the JSON of all secrets in SECRETS_JSON).
All live keys are used side by side (each key gets PER_KEY parallel slots, because Savant allows 10 concurrent
requests per organization). A key that fails on credit, quota, suspension or auth is dropped and the work moves to
the next key. When no key is left, KeysExhausted is raised so the run can save its progress and stop.
Nothing about the request or answer content is printed.
"""
import json, os, random, threading, time, urllib.error, urllib.request

URL = os.environ.get("SUBQ_URL", "https://api.subq.ai/v1/chat/completions")
DEAD_CODES = {"insufficient_credits", "org_suspended", "model_not_allowed", "invalid_api_key", "quota_exceeded", "billing_hard_limit_reached"}


class KeysExhausted(RuntimeError):
    pass


class Deadline(RuntimeError):
    """The run's time budget is over: stop without counting the paper as failed."""


def load_keys():
    keys = {}
    raw = os.environ.get("SECRETS_JSON")
    if raw:
        try:
            for k, v in json.loads(raw).items():
                if k.upper().startswith("SUBQ_KEY") and v: keys[k.upper()] = v.strip()
        except ValueError:
            pass
    for k, v in os.environ.items():
        if k.upper().startswith("SUBQ_KEY") and v: keys.setdefault(k.upper(), v.strip())
    def order(name):
        tail = name.rsplit("_", 1)[-1]
        return (0, int(tail)) if tail.isdigit() else (1, name)
    return [(n, keys[n]) for n in sorted(keys, key=order)]


class Client:
    def __init__(self, per_key=9):
        self.keys = load_keys()
        if not self.keys: raise KeysExhausted("no SUBQ_KEY_* secret is set")
        self.dead = set(); self.lock = threading.Lock()
        self.slots = {n: threading.Semaphore(per_key) for n, _ in self.keys}
        self.timeout = 600     # seconds one request may wait for an answer
        self.deadline = None   # epoch seconds; requests are not started (or retried) after it
        self.usage = {}   # model -> {"calls", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cached_tokens"}
        print(f"SubQ: {len(self.keys)} key(s) found: {', '.join(n for n, _ in self.keys)}", flush=True)

    def live(self):
        with self.lock: return [(n, k) for n, k in self.keys if n not in self.dead]

    def _kill(self, name, why):
        with self.lock:
            if name not in self.dead:
                self.dead.add(name); print(f"SubQ: key {name} dropped ({why}); {len(self.keys) - len(self.dead)} key(s) left", flush=True)

    def _pick(self):
        live = self.live()
        if not live: raise KeysExhausted("all SubQ keys failed on credit/quota/auth")
        # first live key with a free slot, else wait on the first live key (keeps rotation order: key 1 is used up first)
        for n, k in live:
            if self.slots[n].acquire(blocking=False): return n, k
        n, k = live[0]
        while not self.slots[n].acquire(timeout=5):
            if n in self.dead: return self._pick()
        return n, k

    def _count(self, model, u):
        with self.lock:
            s = self.usage.setdefault(model, {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0, "cached_tokens": 0})
            s["calls"] += 1
            s["prompt_tokens"] += int(u.get("prompt_tokens") or 0)
            s["completion_tokens"] += int(u.get("completion_tokens") or 0)
            s["reasoning_tokens"] += int((u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
            s["cached_tokens"] += int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)

    def chat(self, model, messages, max_tokens=16000, effort=None, json_mode=True, tries=8):
        body = {"model": model, "messages": messages, "max_tokens": max_tokens}
        if effort: body["reasoning_effort"] = effort
        if json_mode: body["response_format"] = {"type": "json_object"}
        last = None; timeouts = 0
        for attempt in range(tries):
            left = (self.deadline - time.time()) if self.deadline else 900
            if left < 30: raise Deadline("run time budget over")
            name, key = self._pick()
            try:
                req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                             headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=min(self.timeout, left)) as r:
                    d = json.load(r)
                self._count(model, d.get("usage") or {})
                ch = (d.get("choices") or [{}])[0]
                return (ch.get("message") or {}).get("content") or "", ch.get("finish_reason")
            except urllib.error.HTTPError as e:
                try: err = json.loads(e.read().decode("utf-8", "replace"))
                except Exception: err = {}
                code = ((err.get("error") or {}).get("code") or (err.get("error") or {}).get("type") or "") if isinstance(err.get("error"), dict) else str(err.get("error") or "")
                last = f"HTTP {e.code} {code}"
                if e.code in (401, 402) or code in DEAD_CODES or (e.code == 403 and code != "rate_limit_exceeded"):
                    self._kill(name, last); continue
                if e.code == 400 and json_mode and "response_format" in json.dumps(err):
                    body.pop("response_format", None); json_mode = False; continue
                if e.code == 400: raise RuntimeError(last)
                time.sleep(min(120, 2 ** attempt + random.random() * 3))   # 429, 5xx
            except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
                last = type(e).__name__
                if isinstance(e, TimeoutError) or "timed out" in str(e): timeouts += 1
                if timeouts >= 3: break   # this request hangs every time: give up on it (the paper is retried in a later run)
                time.sleep(min(60, 2 ** attempt + random.random() * 3))
            finally:
                self.slots[name].release()
        raise RuntimeError(f"SubQ call failed after {tries} tries: {last}")


def parse_json(text):
    t = (text or "").strip()
    if t.startswith("```"): t = t.split("\n", 1)[-1].rsplit("```", 1)[0]
    try: return json.loads(t)
    except ValueError: pass
    for a, b in (("{", "}"), ("[", "]")):
        i, j = t.find(a), t.rfind(b)
        if i >= 0 and j > i:
            try: return json.loads(t[i:j + 1])
            except ValueError: continue
    return None


PRICE = {"subq-savant-1.4": (0.10, 0.50), "subq-snap-1.3": (0.0, 0.0)}   # $ per million tokens (input, output); check SubQ dashboard


def cost(usage):
    tot = 0.0
    for m, s in usage.items():
        pi, po = PRICE.get(m, (0.10, 0.50))
        tot += s["prompt_tokens"] / 1e6 * pi + s["completion_tokens"] / 1e6 * po
    return round(tot, 4)
