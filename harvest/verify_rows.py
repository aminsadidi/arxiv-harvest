"""Step 2 of the data-verification plan: SubQ re-reads each paper and judges every tier-1 row (12 checks, a verdict, reason codes).

Input  DATA/verify/tier1.csv   (row_id + all columns of the final table; built from final/ and the MatRAG catalogues)
Output DATA/verify/results.jsonl (one line per row: the model's verdict + fields, after a mechanical guard)
       DATA/verify/done.jsonl    (one line per paper; a paper in it is not read again)
The guard: a verdict other than needs_human must cite an evidence quote that is in the paper, and for verified/corrected the
(new) value must be in that quote; otherwise the verdict becomes needs_human. Quotes stay in the encrypted data only."""
import concurrent.futures as cf
import csv
import json
import os
import re
import threading
import time
from pathlib import Path

from . import papers as P
from . import subq
from . import verify as V

PROMPT = (Path(__file__).parent / "VERIFY_PROMPT.md").read_text()
VERDICTS = {"verified", "corrected", "downgraded", "rejected", "needs_human"}
LOCK = threading.Lock()


def read_jsonl(p):
    p = Path(p)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def append_jsonl(p, rows):
    with LOCK, open(p, "a", encoding="utf-8") as fh:
        for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def message(paper, rows):
    show = ["row_id", "kind", "calculator", "crystal", "quantity", "property", "component", "param", "value", "unit", "uncertainty", "qualifier",
            "process", "type", "pump_um", "signal_um", "idler_um", "period_um", "order", "length_mm", "wavelength_um", "temperature_c",
            "conditions", "page", "location", "quote", "note", "formula", "method"]
    rl = [{k: r[k] for k in show if r.get(k)} for r in rows]
    parts = [f"# arXiv:{paper['id']} ({paper.get('version', '')})", "", "## Rows to check", json.dumps(rl, ensure_ascii=False, indent=0), "",
             "## PDF text"] + [f"=== PAGE {n} ===\n{t}" for n, t in enumerate(paper["pages"], 1)]
    if paper["tex"]: parts += ["", "## LaTeX source", P.clean_tex(paper["tex"])[:250000]]
    return "\n".join(parts)[:450000]


def where(quote, idx):
    """'pN' / 'tex' when the quote is in the paper (exactly or without markup), else None."""
    sq = V.squash(quote)
    if len(sq) < 8: return None
    for i, pg in enumerate(idx["sq_pages"]):
        if sq in pg: return f"p{i + 1}"
    if sq in idx["sq_tex"]: return "tex"
    aq = V.alnum(quote)
    if len(aq) >= 15:
        for i, pg in enumerate(idx["an_pages"]):
            if aq in pg: return f"p{i + 1}"
        if aq in idx["an_tex"]: return "tex"
    return None


def guard(res, row, idx):
    """Mechanical check of the model's verdict; returns the result with verdict possibly turned into needs_human."""
    v = res.get("verdict", "")
    if v not in VERDICTS: res["verdict"] = "needs_human"; res["guard"] = f"unknown verdict {v!r}"; return res
    if v == "needs_human": return res
    q = res.get("evidence_quote") or ""
    w = where(q, idx)
    if not w: res["guard"] = f"evidence quote not found in paper (model said {v})"; res["verdict"] = "needs_human"; return res
    res["evidence_found"] = w
    if v in ("verified", "corrected", "downgraded"):
        val = res.get("new_value") if v == "corrected" else row.get("value")
        try: x = float(V.norm(str(val)).replace(" ", ""))
        except ValueError: x = None
        if x is None: res["guard"] = f"value {val!r} is not a number (model said {v})"; res["verdict"] = "needs_human"; return res
        if not V.value_in_quote(x, q): res["guard"] = f"value {val} not in evidence quote (model said {v})"; res["verdict"] = "needs_human"
    return res


def judge(aid, paper, rows, client, model, effort):
    idx = V.paper_index(paper)
    txt, fin = client.chat(model, [{"role": "system", "content": PROMPT}, {"role": "user", "content": message(paper, rows)}], max_tokens=48000, effort=effort)
    d = subq.parse_json(txt)
    got = {}
    for r in (d.get("rows") if isinstance(d, dict) else None) or []:
        if isinstance(r, dict) and str(r.get("row_id", "")) in {x["row_id"] for x in rows}:
            got[str(r["row_id"])] = {k: ("" if val is None else val) for k, val in r.items()}
    out = []
    for row in rows:
        res = got.get(row["row_id"])
        if res is None: res = {"row_id": row["row_id"], "verdict": "needs_human", "guard": f"model gave no answer for this row (finish={fin})"}
        else: res = guard(res, row, idx)
        res["arxiv_id"] = aid; res["arxiv_version"] = paper.get("version", ""); res["source"] = "latex" if paper["tex"] else ("pdf" if paper["pages"] else "")
        res["old_value"] = row.get("value", ""); out.append(res)
    return out, fin


def stage_verify(data, client, model, effort, budget_s, T0, log, git_sync, flush_every=20):
    vd = data / "verify"
    rows = list(csv.DictReader(open(vd / "tier1.csv", newline="", encoding="utf-8")))
    done = {r["id"] for r in read_jsonl(vd / "done.jsonl") if r.get("status") == "ok"}
    by = {}
    for r in rows: by.setdefault(r["arxiv_id"], []).append(r)
    todo = [a for a in by if a not in done]
    log(f"verify: {len(rows)} rows in {len(by)} papers, {len(todo)} papers to do (effort {effort})")
    if not todo: return True
    limiter = P.ArxivLimiter(3.1); counts = {"papers": 0, "rows": 0, "errors": 0}; since = [0]; verdicts = {}

    def one(aid):
        if time.time() - T0 > budget_s: return
        t0 = time.time()
        paper = P.get_paper(aid, limiter)
        if not paper["pages"] and not paper["tex"]:
            append_jsonl(vd / "done.jsonl", [{"id": aid, "status": "no_text"}]); return
        res, fin = judge(aid, paper, by[aid], client, model, effort)
        append_jsonl(vd / "results.jsonl", res)
        append_jsonl(vd / "done.jsonl", [{"id": aid, "status": "ok", "rows": len(res), "finish": fin, "seconds": round(time.time() - t0)}])
        with LOCK:
            counts["papers"] += 1; counts["rows"] += len(res); since[0] += 1
            for x in res: verdicts[x["verdict"]] = verdicts.get(x["verdict"], 0) + 1
            sync = since[0] >= flush_every
            if sync: since[0] = 0
        if sync:
            log(f"verify: {counts} verdicts {verdicts} cost~${subq.cost(client.usage)}"); git_sync(data, f"harvest: verify +{flush_every} papers")

    with cf.ThreadPoolExecutor(max(2, 9 * len(client.live()))) as ex:
        futs = {ex.submit(one, a): a for a in todo}
        for fu in cf.as_completed(futs):
            try: fu.result()
            except subq.KeysExhausted: log("verify: SubQ keys exhausted"); raise
            except subq.Deadline: pass
            except Exception as e:
                counts["errors"] += 1; log("verify error:", futs[fu], type(e).__name__, str(e)[:80])
                append_jsonl(vd / "done.jsonl", [{"id": futs[fu], "status": "error", "error": type(e).__name__}])
    log(f"verify: run total {counts} verdicts {verdicts} cost~${subq.cost(client.usage)}")
    git_sync(data, f"harvest: verify {counts['papers']} papers")
    ok = {r["id"] for r in read_jsonl(vd / "done.jsonl") if r.get("status") in ("ok", "no_text")}
    err = {}
    for r in read_jsonl(vd / "done.jsonl"):
        if r.get("status") == "error": err[r["id"]] = err.get(r["id"], 0) + 1
    return all(a in ok or err.get(a, 0) >= 3 for a in by)   # a paper that failed 3 times is left for the report
