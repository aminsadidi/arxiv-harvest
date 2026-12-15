"""Whole harvest, resumable. Every state file lives in DATA (a checkout of the harvest-data branch); logs print counts only.

    python -m harvest.run --data DIR [--stage all|search|screen|extract|merge] [--budget-min 320]
                          [--ids 2101.00001,...] [--limit N] [--test NAME]

Stages (each skips work already saved):
  search   arXiv API (1 request / 3.1 s) + OpenAlex full text  -> state/papers.jsonl.gz
  screen   SubQ reads title+abstract in batches                 -> state/screen.jsonl
  extract  queue = kept papers not done before; per paper: PDF from gs://arxiv-dataset, LaTeX from arXiv (one limiter),
           SubQ extracts rows, verify.py logic keeps only rows backed by a verbatim quote -> results/*.csv, state/done.jsonl
  merge    all results + earlier harvest (prior/) deduped        -> final/arxiv_lab.csv, final/arxiv_material.csv
--test NAME: run only on --ids / --limit papers, write to tests/NAME/, never touch the main state.
Exit code 0 always when progress was saved; DATA/status.json says whether work remains (the workflow re-dispatches itself).
"""
import argparse, base64, concurrent.futures as cf, csv, gzip, json, os, re, subprocess, sys, threading, time
from pathlib import Path
from . import papers as P, subq, vault, verify as V

ROOT = Path(__file__).resolve().parent.parent
T0 = time.time()
EXTRACT_PROMPT = (ROOT / "harvest" / "EXTRACT_PROMPT.md").read_text()
SCREEN_PROMPT = """You screen arXiv abstracts for a database of EXPERIMENTAL nonlinear-optical crystal data.
For each paper give one label:
D = the authors report their OWN measured device-level results with a bulk nonlinear crystal, a periodically poled crystal, or a
    waveguide / thin film of such a crystal: phase-matching angle or temperature, QPM period, temperature/angular/spectral
    acceptance, conversion efficiency, OPO/OPA threshold or gain, SPDC pair rate, brightness, spectrum, purity, THz generation...
M = the authors MEASURE material constants of such a crystal: refractive index, Sellmeier, dn/dT, d coefficients, electro-optic
    coefficients, thermal conductivity/expansion, damage threshold, absorption, n2, two-photon absorption, transparency, bandgap...
U = unclear from the abstract but such measured numbers are plausible in the paper
N = no: theory/simulation only, review, or not about such crystals (2D materials, nanoparticles, glasses, fibers, silicon/SiN,
    polymers, liquids, metasurfaces, atoms, astrophysics...)
Also list the crystal names the abstract mentions (as written). Answer with ONE JSON object:
{"results": [{"id": "...", "label": "D|M|U|N", "crystals": "KTP; LiNbO3"}, ...]} with one entry per paper, same ids."""
LOCK = threading.Lock()
SYNC = threading.Lock()   # one save at a time (git_sync may be called while LOCK is held)


def log(*a): print(f"[{(time.time() - T0) / 60:6.1f} min]", *a, flush=True)


def git_sync(data, msg):
    with SYNC: _git_sync(data, msg)


def _git_sync(data, msg):
    """Save DATA to the data branch. With DATA_GIT + VAULT_KEY (the workflow), DATA is plain files outside git and only an
    encrypted copy (harvest/vault.py) is committed in DATA_GIT/vault. Retries with rebase. Messages carry counts only."""
    repo = Path(os.environ.get("DATA_GIT") or data)
    if os.environ.get("DATA_GIT"):
        key = os.environ.get("VAULT_KEY")
        if not key: log("WARNING: VAULT_KEY missing; nothing saved"); return
        vault.pack(data, repo / "vault", key)
    if subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"], capture_output=True).returncode: return
    br = os.environ.get("DATA_BRANCH", "main")
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    g("add", "-A", ".")
    if g("diff", "--cached", "--quiet").returncode == 0: return
    g("commit", "-q", "-m", msg)
    for k in range(6):
        if g("push", "-q", "origin", f"HEAD:{br}").returncode == 0: return
        g("pull", "-q", "--rebase", "origin", br); time.sleep(5 * (k + 1))
    log("WARNING: push failed; progress stays in this runner only")


def read_jsonl(p):
    p = Path(p)
    if not p.exists(): return []
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as fh: return [json.loads(l) for l in fh if l.strip()]


def append_jsonl(p, rows):
    with LOCK, open(p, "a", encoding="utf-8") as fh:
        for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- search
def stage_search(data, budget_s):
    st = data / "state"; st.mkdir(parents=True, exist_ok=True)
    pj = st / "papers.jsonl.gz"
    if pj.exists() and not (st / "search_work").exists(): log("search: done before"); return True
    work = st / "search_work"; work.mkdir(exist_ok=True)
    if pj.exists() and not (work / "papers.jsonl").exists():
        (work / "papers.jsonl").write_bytes(gzip.decompress(pj.read_bytes()))
    # arXiv API and OpenAlex side by side (different hosts), each in its own folder; merged afterwards
    oa = work / "openalex"; oa.mkdir(exist_ok=True)
    log("search: arXiv API + OpenAlex in parallel")
    out = subprocess.DEVNULL if os.environ.get("QUIET_SEARCH") else None
    procs = [subprocess.Popen([sys.executable, str(ROOT / "harvest" / script), str(ROOT / "crystals.json"), str(d)], stdout=out)
             for script, d in (("search_arxiv.py", work), ("search_openalex.py", oa))]
    stopped = False
    while any(pr.poll() is None for pr in procs):   # stop in time so the run can save and hand over to the next one
        if time.time() - T0 > budget_s:
            for pr in procs:
                if pr.poll() is None: pr.terminate()
            for pr in procs:
                try: pr.wait(60)
                except subprocess.TimeoutExpired: pr.kill(); pr.wait()
            stopped = True; break
        time.sleep(5)
    merged = {r["id"]: r for r in read_jsonl(work / "papers.jsonl")}
    for r in read_jsonl(oa / "papers.jsonl"):
        m = merged.get(r["id"])
        if not m: merged[r["id"]] = r; continue
        m["crystals"] = m.get("crystals", []) + [c for c in r.get("crystals", []) if c not in m.get("crystals", [])]
        m["via"] = sorted(set(m.get("via", []) + r.get("via", [])))
    rows = list(merged.values())
    with gzip.open(pj, "wt", encoding="utf-8") as fh:
        for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    keys = list(json.load(open(ROOT / "crystals.json")))
    got = {r["key"] for r in read_jsonl(work / "search_log.jsonl")} | {r["key"] for r in read_jsonl(oa / "openalex_log.jsonl")}
    missing = [k for k in keys if k not in got] + [f"{k}|{t}" for k in keys for t in ("material", "device") if f"{k}|{t}" not in got]
    passes = int((work / "passes.txt").read_text()) + 1 if (work / "passes.txt").exists() else 1
    if stopped:   # out of time: keep what was found; the next run continues the unfinished queries (not counted as a pass)
        log(f"search: time is up, {len(rows)} candidates so far, {len(missing)} queries left; next run continues")
        git_sync(data, f"harvest: search (partial), {len(rows)} candidates"); return False
    if missing and passes < 3:   # failed queries are retried by the next run
        (work / "passes.txt").write_text(str(passes))
        log(f"search: {len(rows)} candidates so far, {len(missing)} queries failed (pass {passes}); retry next run")
        git_sync(data, f"harvest: search pass {passes}, {len(rows)} candidates"); return False
    import shutil; shutil.rmtree(work)
    log(f"search: {len(rows)} candidate papers ({len(missing)} queries failed 3 times)"); git_sync(data, f"harvest: search, {len(rows)} candidates")
    return True


# ---------------------------------------------------------------- screen
def stage_screen(data, client, model, effort, budget_s, batch=20, only=None, name="screen"):
    meta = [p for p in read_jsonl(data / "state" / "papers.jsonl.gz") if only is None or p["id"] in only]
    sf = data / "state" / f"{name}.jsonl"; mf = data / "state" / f"{name}_miss.jsonl"
    miss = {}
    for r in read_jsonl(mf): miss[r["id"]] = miss.get(r["id"], 0) + 1
    done = {r["id"] for r in read_jsonl(sf)} | {i for i, n in miss.items() if n >= 3}
    todo = [p for p in meta if p["id"] not in done and (p.get("abstract") or p.get("title"))]
    log(f"{name}: {len(done)} done, {len(todo)} to do")
    batches = [todo[i:i + batch] for i in range(0, len(todo), batch)]
    n = [0]

    def one(b):
        if time.time() - T0 > budget_s: return 0
        items = "\n\n".join(f"id: {p['id']}\ntitle: {p.get('title','')}\nabstract: {(p.get('abstract') or '')[:2500]}" for p in b)
        ids = {p["id"] for p in b}
        try:
            txt, fin = client.chat(model, [{"role": "system", "content": SCREEN_PROMPT}, {"role": "user", "content": items}], max_tokens=16000, effort=effort)
        except (subq.KeysExhausted, subq.Deadline): raise
        except Exception:
            append_jsonl(mf, [{"id": i} for i in ids]); raise
        res = (subq.parse_json(txt) or {}).get("results") or []
        if not isinstance(res, list): res = []
        out = [{"id": str(r.get("id", "")).strip(), "label": str(r.get("label", "")).strip()[:1].upper(), "crystals": str(r.get("crystals", ""))[:300]}
               for r in res if isinstance(r, dict) and str(r.get("id", "")).strip() in ids]
        append_jsonl(sf, out)
        append_jsonl(mf, [{"id": i} for i in ids - {r["id"] for r in out}])
        if len(out) < len(ids): log(f"screen: batch answered {len(out)}/{len(ids)} (finish={fin}, {len(txt)} chars)")
        with LOCK:
            n[0] += 1
            if n[0] % 100 == 0: log(f"screen: {n[0]}/{len(batches)} batches"); git_sync(data, "harvest: screen progress")
        return len(out)
    with cf.ThreadPoolExecutor(max(1, 9 * len(client.live()))) as ex:
        futs = [ex.submit(one, b) for b in batches]
        for fu in cf.as_completed(futs):
            try: fu.result()
            except subq.KeysExhausted: raise
            except subq.Deadline: pass
            except Exception as e: log("screen batch error:", type(e).__name__)
    rows = read_jsonl(sf)
    lab = {}
    for r in rows: lab[r["label"]] = lab.get(r["label"], 0) + 1
    log(f"{name}: labels {lab}"); git_sync(data, f"harvest: {name} {len(rows)} papers")
    miss = {}
    for r in read_jsonl(mf): miss[r["id"]] = miss.get(r["id"], 0) + 1
    done = {r["id"] for r in rows} | {i for i, n in miss.items() if n >= 3}
    return all(p["id"] in done for p in meta if p.get("abstract") or p.get("title"))


def rescreen_sample(data, n):
    """A fixed random sample of the papers the first screen called N, screened again (second opinion, higher effort).
    Papers it calls D/M/U join the extraction queue; the share of them estimates what the first screen missed."""
    import random
    neg = sorted(r["id"] for r in read_jsonl(data / "state" / "screen.jsonl") if r["label"] == "N")
    random.Random(42).shuffle(neg)
    return set(neg if n <= 0 else neg[:n])


def rescreen_report(data, sample):
    rows = [r for r in read_jsonl(data / "state" / "rescreen.jsonl") if r["id"] in sample]
    lab = {}
    for r in rows: lab[r["label"]] = lab.get(r["label"], 0) + 1
    pos = sum(v for k, v in lab.items() if k in "DMU")
    log(f"rescreen: {len(rows)}/{len(sample)} answered, labels {lab}, now positive {pos} ({100 * pos / max(1, len(rows)):.1f}%)")


# ---------------------------------------------------------------- queue
def build_queue(data, repo_lab_ids):
    C = json.load(open(ROOT / "crystals.json"))
    alias = sorted({a for c in C.values() for a in c["aliases"] if len(a) >= 3} | {k for k in C if len(k) >= 3}, key=len, reverse=True)
    EXTRA = ["PPKTP", "PPLN", "PPSLT", "BIBO", "LiInS2", "TFLN", "thin-film lithium niobate", "lithium niobate", "KTP", "BBO", "LBO", "ZGP", "OP-GaAs", "OP-GaP"]
    RX = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(a) for a in alias + EXTRA) + r")(?![a-z0-9])", re.I)
    AMBIG = {"CDA", "CSP", "CBO", "CTA", "LCB", "YAB", "GMO", "ABF", "HGS", "RTA", "KDA", "SLT", "ADP", "RDP", "LGT", "BGO", "KABO", "CMTC", "LUAB", "NLBO", "CBBF", "RBBF", "BEO"}
    meta = {p["id"]: p for p in read_jsonl(data / "state" / "papers.jsonl.gz")}
    scr = {r["id"]: r for r in read_jsonl(data / "state" / "screen.jsonl") if r["label"] in ("D", "M", "U")}
    for r in read_jsonl(data / "state" / "rescreen.jsonl"):
        if r["label"] in ("D", "M", "U") and r["id"] not in scr: scr[r["id"]] = r
    done = done_ids(data) | repo_lab_ids

    def site(i):
        m = meta.get(i, {})
        hits = {h.upper() for h in RX.findall(scr[i].get("crystals", "") + " " + m.get("title", "") + " " + (m.get("abstract") or ""))} - AMBIG
        if not hits: return True   # no listed crystal in title/abstract: the full text often names it (OpenAlex found most of these by full text)
        return True   # semiconductor-only papers are included too (they were left out until 2026-12-15)
    ids = [i for i in scr if i not in done and site(i)]
    ids.sort(key=lambda i: ({"D": 0, "M": 1, "U": 2}[scr[i]["label"]], -(meta.get(i, {}).get("year") or 0)))
    return ids


def done_ids(data):
    s = set()
    p = data / "prior" / "done_ids.txt"
    if p.exists(): s |= {l.strip() for l in p.read_text().splitlines() if l.strip()}
    tries = {}
    for r in read_jsonl(data / "state" / "done.jsonl"):
        if r.get("status") in ("ok", "no_text"): s.add(r["id"])
        else: tries[r["id"]] = tries.get(r["id"], 0) + 1
    return s | {i for i, n in tries.items() if n >= 2}   # a paper that failed twice is not retried again


# ---------------------------------------------------------------- extract
PUA = re.compile(r"[-�]")


def garbled_table_pages(pages, cap=2):
    out = []
    for n, t in enumerate(pages, 1):
        if not re.search(r"\b(TABLE|Table)\s+[IVX\d]+", t): continue
        lines = [l for l in t.splitlines() if l.strip()]
        short = sum(1 for l in lines if len(l.strip()) <= 3) / max(1, len(lines))
        if len(PUA.findall(t)) > 5 or short > 0.35: out.append(n)
        if len(out) >= cap: break
    return out


def build_message(paper, meta, vision):
    pages, tex = paper["pages"], paper["tex"]
    lines = [f"# arXiv:{paper['id']}  {meta.get('title','')} ({meta.get('year','')})  crystals: {', '.join(meta.get('crystals', []))}", "", "## Sentences with numbers"]
    for n, t in enumerate(pages, 1):
        last = False
        if n > 2 and re.search(r"^\s*(References|REFERENCES|Bibliography)\s*$", t, re.M):
            t = re.split(r"^\s*(?:References|REFERENCES|Bibliography)\s*$", t, maxsplit=1, flags=re.M)[0]; last = True
        for s in P_sentences(t):
            if re.search(r"\d", s) and INTEREST.search(s) and len(s) < 700: lines.append(f"[p{n}] {s}")
        if last: break
    for tb in paper["tables"]:
        lines.append(f"[TEX Table {tb['n']}] caption: {re.sub(r'\s+', ' ', tb['caption'])[:500]}")
        lines.append(re.sub(r"[ \t]+", " ", tb["body"])[:6000])
    if tex:
        lines += ["", "## Full LaTeX source", P.clean_tex(tex)[:300000]]
    else:
        lines += ["", "## Full PDF text"] + [f"=== PAGE {n} ===\n{t}" for n, t in enumerate(pages, 1)]
    text = "\n".join(lines)[:420000]
    imgs = []
    if vision and not tex and paper.get("pdf"):
        imgs = P.page_images(paper["pdf"], garbled_table_pages(pages))
    if not imgs: return text, []
    parts = [{"type": "text", "text": text + f"\n\n(Attached: images of PDF page(s) {', '.join(str(n) for n, _ in imgs)} whose table text is garbled.)"}]
    parts += [{"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(b).decode()}} for _, b in imgs]
    return parts, [n for n, _ in imgs]


INTEREST = re.compile(r"(\d[\d.,]*\s*(?:µm|μm|um\b|nm\b|°\s?C|◦\s?C|oC\b|K\b|mm\b|cm\b|mrad|deg|°|pm/V|pm V|W/\(?m\s?K|W\s?m|J/cm|GW/cm|MW/cm|cm/GW|cm2/W|cm\^?2/W|m2/W|"
                      r"%/W|%W|% W|%\s?/\s?\(?W|mW\b|W\b|µW|μW|kW|µJ|μJ|mJ|nJ|pairs|counts|Hz|fs\b|ps\b|ns\b|GHz|THz|cm-1|cm−1|cm\^-1|ppm|10-6|10−6|×10|x10|%))|"
                      r"poling period|grating period|phase[- ]match|FWHM|bandwidth|acceptance|threshold|efficienc|Sellmeier|refractive ind|thermo-?optic|dn/dT|"
                      r"conductivity|expansion|damage|absorption|nonlinear coeff|d_?\{?eff|d_?\{?3|walk-?off|purity|brightness", re.I)


def P_sentences(t):
    t = re.sub(r"-\n(?=[a-z])", "", t); t = re.sub(r"\s+", " ", t)
    return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-Z(])", t) if s.strip()]


def extract_one(aid, paper, meta, client, model, effort, vision):
    if not paper["pages"] and not paper["tex"]:
        return {"id": aid, "status": "no_text"}, [], [], []
    content, img_pages = build_message(paper, meta.get(aid, {}), vision)
    txt, finish = client.chat(model, [{"role": "system", "content": EXTRACT_PROMPT}, {"role": "user", "content": content}], max_tokens=32000, effort=effort)
    d = subq.parse_json(txt)
    if not isinstance(d, dict):
        return {"id": aid, "status": "bad_json", "finish": finish}, [], [], []
    idx = V.paper_index(paper); kept = {"lab": [], "material": []}; rej = []
    for kind in ("lab", "material"):
        for r in d.get(kind) or []:
            if not isinstance(r, dict): continue
            r = {k: ("" if v is None else str(v)) for k, v in r.items()}
            r["arxiv_id"] = aid
            if r.get("source") == "image" and str(r.get("page", "")).strip() not in {str(n) for n in img_pages}: r["source"] = "text"
            why = V.check_row(r, idx, kind)
            if why: rej.append({"kind": kind, "reason": why, **r})
            else: kept[kind].append(r)
    st = {"id": aid, "status": "ok", "lab": len(kept["lab"]), "material": len(kept["material"]), "rejected": len(rej),
          "tex": bool(paper["tex"]), "pdf": paper["src_from"], "images": len(img_pages)}
    return st, kept["lab"], kept["material"], rej


def write_csv(p, rows, fields):
    new = not p.exists()
    with LOCK, open(p, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fields, extrasaction="ignore")
        if new: w.writeheader()
        w.writerows(rows)


LABF = V.LABF + ["qualifier", "page_checked"]
MATF = V.MATF + ["qualifier", "page_checked"]
REJF = ["kind", "reason", "arxiv_id", "page", "location", "crystal", "quantity", "property", "value", "unit", "quote"] + \
       [k for k in dict.fromkeys(V.LABF + V.MATF) if k not in ("arxiv_id", "page", "location", "crystal", "quantity", "property", "value", "unit", "quote")]
# rejections the newer checks can rescue (number formats, markup in the quote, wavelengths as text); the other reasons are real
RESCUE = re.compile(r"^(pump_um|signal_um|idler_um) not a number|^value not in quote|^quote not found|^value not a number")


def recheck_queue(data):
    """Papers with rescuable rejected rows, each extracted once more with the newer checks."""
    seen = {r["id"] for r in read_jsonl(data / "state" / "recheck.jsonl")}
    ids = []
    for f in sorted((data / "results").glob("rejected-*.csv")):
        for r in csv.DictReader(open(f, newline="", encoding="utf-8")):
            if RESCUE.search(r.get("reason", "")) and r["arxiv_id"] not in seen and r["arxiv_id"] not in ids: ids.append(r["arxiv_id"])
    return ids


def stage_extract(data, out, ids, client, model, effort, budget_s, vision, flush_every=40):
    meta = {p["id"]: p for p in read_jsonl(data / "state" / "papers.jsonl.gz")}
    limiter = P.ArxivLimiter(3.1)
    (out / "results").mkdir(parents=True, exist_ok=True); (out / "state").mkdir(parents=True, exist_ok=True)
    tag = os.environ.get("GITHUB_RUN_ID", time.strftime("%Y%m%d%H%M%S"))
    counts = {"papers": 0, "lab": 0, "material": 0, "rejected": 0, "errors": 0}
    log(f"extract: {len(ids)} papers in queue")
    # Two pools side by side: FETCH downloads papers ahead (PDF from GCS in parallel, arXiv LaTeX through the one 3.1 s limiter,
    # pdftotext), ANALYZE keeps every SubQ slot busy with papers that are already downloaded.
    n_an = max(2, 9 * len(client.live())); n_fetch = 12; ahead = n_an + 24   # at most this many papers downloaded but not analyzed
    it = iter(ids); stop = threading.Event(); since = [0]

    def fail(aid, e): append_jsonl(out / "state" / "done.jsonl", [{"id": aid, "status": "error", "error": type(e).__name__}])

    def fetch(aid):
        try: return P.get_paper(aid, limiter)
        except Exception as e: fail(aid, e); raise

    def analyze(aid, paper):
        t0 = time.time()
        try: st, lab, mat, rej = extract_one(aid, paper, meta, client, model, effort, vision)
        except (subq.KeysExhausted, subq.Deadline): raise
        except Exception as e: fail(aid, e); raise
        write_csv(out / "results" / f"lab-{tag}.csv", lab, LABF)
        write_csv(out / "results" / f"material-{tag}.csv", mat, MATF)
        write_csv(out / "results" / f"rejected-{tag}.csv", rej, REJF)
        st["seconds"] = round(time.time() - t0)
        append_jsonl(out / "state" / "done.jsonl", [st])
        with LOCK:
            counts["papers"] += 1; counts["lab"] += len(lab); counts["material"] += len(mat); counts["rejected"] += len(rej)
            since[0] += 1; do_sync = since[0] >= flush_every
            if do_sync: since[0] = 0
        if do_sync:
            log(f"extract: {counts} cost~${subq.cost(client.usage)}, arXiv requests {limiter.calls}"); save_usage(out, client)
            git_sync(data, f"harvest: extract +{flush_every} papers")

    with cf.ThreadPoolExecutor(n_fetch) as fx, cf.ThreadPoolExecutor(n_an) as ax:
        fetching, analyzing = {}, set()
        while True:
            while len(fetching) + len(analyzing) < n_an + ahead and not stop.is_set():
                if time.time() - T0 > budget_s: stop.set(); break
                aid = next(it, None)
                if aid is None: stop.set(); break
                fetching[fx.submit(fetch, aid)] = aid
            if not fetching and not analyzing: break
            fin, _ = cf.wait(set(fetching) | analyzing, return_when=cf.FIRST_COMPLETED)
            for fu in fin:
                if fu in fetching:
                    aid = fetching.pop(fu)
                    try: paper = fu.result()
                    except Exception as e: counts["errors"] += 1; log("fetch error:", type(e).__name__); continue
                    if client.live() and not (stop.is_set() and time.time() - T0 > budget_s):
                        analyzing.add(ax.submit(analyze, aid, paper))
                    continue
                analyzing.discard(fu)
                try: fu.result()
                except subq.KeysExhausted:
                    stop.set(); log("extract: all SubQ keys are out of credit/quota; stopping")
                except subq.Deadline:
                    stop.set()
                except Exception as e:
                    counts["errors"] += 1; log("extract error:", type(e).__name__, str(e)[:80])
    save_usage(out, client)
    log(f"extract: run total {counts}, arXiv requests {limiter.calls}, cost~${subq.cost(client.usage)}")
    git_sync(data, f"harvest: extract {counts['papers']} papers")
    return counts


def save_usage(out, client):
    p = out / "state" / "usage.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    runs = old.get("runs", {}); runs[os.environ.get("GITHUB_RUN_ID", "local")] = {"usage": client.usage, "cost_usd": subq.cost(client.usage)}
    tot = {"runs": runs, "total_cost_usd": round(sum(r["cost_usd"] for r in runs.values()), 4)}
    p.write_text(json.dumps(tot, indent=1))


# ---------------------------------------------------------------- merge
def stage_merge(data, repo_rows):
    import collections, glob
    def rd(p): return list(csv.DictReader(open(p, newline="", encoding="utf-8"))) if Path(p).exists() else []
    meta = {p["id"]: p for p in read_jsonl(data / "state" / "papers.jsonl.gz")}
    WG = re.compile(r"waveguide|thin[- ]film|TFLN|LNOI|on[- ]insulator|microring|micro-?ring|microdisk|resonator|ridge|nanophotonic|photonic[- ]crystal|membrane|film", re.I)
    DER = re.compile(r"deriv|estimat|infer|fit|corrected|calculated from|assum|garbl|lower bound|upper bound|approx|image_table", re.I)
    (data / "final").mkdir(exist_ok=True); summary = {}
    for kind in ("lab", "material"):
        rows = rd(data / "prior" / f"verified_{kind}.csv")
        for f in sorted(glob.glob(str(data / "results" / f"{kind}-*.csv"))): rows += rd(f)
        twice = {r["id"] for r in read_jsonl(data / "state" / "recheck.jsonl")}
        seen, final, dup_repo = set(), [], 0
        for r in rows:
            q = r.get("quantity") or r.get("property")
            try: vkey = str(float(r["value"]))
            except (ValueError, KeyError): vkey = r.get("value", "")
            if kind == "lab" and (r["arxiv_id"], q, vkey) in repo_rows: dup_repo += 1; continue
            k = (r["arxiv_id"], (r.get("crystal") or "").lower(), q, r.get("component", ""), r.get("param", ""), vkey, r.get("pump_um", ""), r.get("wavelength_um", ""), r.get("temperature_c", ""), r.get("unit", ""))
            if r["arxiv_id"] in twice:   # read twice (recheck): the same number for the same quantity is one row
                # the two reads label the same number differently (crystal text, component, param, unit spelling such as %/W vs % W−1),
                # so a paper read twice keeps one row per quantity and value
                k = (r["arxiv_id"], q, vkey)
            if k in seen: continue
            seen.add(k)
            if r.get("quote") and r.get("page_checked") != "image": r["qualifier"] = V.qualifier(r["quote"])   # recomputed with the current rule
            flags = [x for x in (r.get("flags") or "").split(";") if x and x not in ("approx", "lower_bound", "upper_bound")]
            if WG.search(r.get("crystal") or "") and "integrated" not in flags: flags.append("integrated")
            if r.get("qualifier") and r["qualifier"] not in flags: flags.append(r["qualifier"])
            if DER.search((r.get("note") or "") + " " + (r.get("conditions") or "")) and "check_note" not in flags: flags.append("check_note")
            m = meta.get(r["arxiv_id"], {})
            r["year"] = r.get("year") or m.get("year", ""); r["doi"] = r.get("doi") or m.get("doi", ""); r["title"] = r.get("title") or m.get("title", "")
            r["flags"] = ";".join(flags); final.append(r)
        fields = (LABF if kind == "lab" else MATF) + ["year", "doi", "title", "flags"]
        final.sort(key=lambda r: ((r.get("crystal") or "").lower(), r.get("quantity") or r.get("property") or "", r["arxiv_id"]))
        with open(data / "final" / f"arxiv_{kind}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fields, extrasaction="ignore"); w.writeheader(); w.writerows(final)
        summary[kind] = {"rows": len(final), "papers": len({r["arxiv_id"] for r in final}), "dropped_already_in_repo": dup_repo,
                         "by_quantity": dict(collections.Counter(r.get("quantity") or r.get("property") for r in final).most_common())}
    (data / "final" / "summary.json").write_text(json.dumps(summary, indent=1))
    log(f"merge: lab {summary['lab']['rows']} rows, material {summary['material']['rows']} rows")
    git_sync(data, f"harvest: merge, lab {summary['lab']['rows']}, material {summary['material']['rows']}")


def repo_lab(rag_lab_dir):
    rows, ids = set(), set()
    for f in Path(rag_lab_dir).glob("*.csv") if rag_lab_dir and Path(rag_lab_dir).exists() else []:
        for r in csv.DictReader(open(f, newline="", encoding="utf-8")):
            ids.add(r["arxiv_id"])
            v = r.get("value", "")
            rows.add((r["arxiv_id"], r.get("quantity"), str(float(v)) if re.fullmatch(r"-?[\d.]+", v or "") else v))
    return ids, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="folder inside the data-branch checkout, e.g. datarepo/harvest")
    ap.add_argument("--rag-lab", default="", help="folder of earlier lab CSVs to dedupe against (optional)")
    ap.add_argument("--stage", default="all")
    ap.add_argument("--budget-min", type=float, default=320)
    ap.add_argument("--ids", default=""); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--test", default="")
    ap.add_argument("--screen-model", default=os.environ.get("SCREEN_MODEL", "subq-savant-1.4"))
    ap.add_argument("--screen-effort", default=os.environ.get("SCREEN_EFFORT", "low"))
    ap.add_argument("--extract-model", default=os.environ.get("EXTRACT_MODEL", "subq-savant-1.4"))
    ap.add_argument("--extract-effort", default=os.environ.get("EXTRACT_EFFORT", "medium"))
    ap.add_argument("--no-vision", action="store_true")
    ap.add_argument("--rescreen-n", type=int, default=int(os.environ.get("RESCREEN_N", "0")), help="N-labelled papers to screen again; 0 = all, -1 = none")
    ap.add_argument("--rescreen-effort", default=os.environ.get("RESCREEN_EFFORT", "medium"))
    a = ap.parse_args()
    data = Path(a.data); data.mkdir(parents=True, exist_ok=True); budget = a.budget_min * 60
    status = {"remaining": 0, "stage": a.stage, "keys_exhausted": False}
    lab_ids, lab_rows = repo_lab(a.rag_lab)
    deadline = T0 + budget + 15 * 60   # requests still running at the budget may finish within 15 min; then the run saves
    try:
        if a.test:
            out = data / "tests" / a.test
            ids = [x.strip() for x in a.ids.split(",") if x.strip()]
            if not ids:   # default test set: 20 papers whose rows the earlier harvest already verified (to measure recall)
                ids = [l.strip() for l in (ROOT / "harvest" / "sample20.txt").read_text().splitlines() if l.strip()]
            ids = ids[: a.limit or len(ids)]
            client = subq.Client(); client.deadline = deadline
            c = stage_extract(data, out, ids, client, a.extract_model, a.extract_effort, budget, not a.no_vision)
            (out / "state" / "test_summary.json").write_text(json.dumps({"papers": len(ids), **c, "cost_usd": subq.cost(client.usage), "usage": client.usage}, indent=1))
            git_sync(data, f"harvest: test {a.test}")
            print(json.dumps({"papers": len(ids), **c, "cost_usd": subq.cost(client.usage), "usage": client.usage}, indent=1))
        else:
            if a.stage in ("all", "search") and not stage_search(data, budget): status["remaining"] = 1
            client = None
            if a.stage in ("all", "screen") and not status["remaining"]:
                client = subq.Client(); client.deadline = deadline
                if not stage_screen(data, client, a.screen_model, a.screen_effort, budget): status["remaining"] = 1
            if a.stage in ("all", "screen") and not status["remaining"] and a.rescreen_n >= 0:
                if not client: client = subq.Client(); client.deadline = deadline
                sample = rescreen_sample(data, a.rescreen_n)
                if not stage_screen(data, client, a.screen_model, a.rescreen_effort, budget, only=sample, name="rescreen"): status["remaining"] = 1
                rescreen_report(data, sample)
            if a.stage in ("all", "extract") and not status["remaining"]:
                if not client: client = subq.Client(); client.deadline = deadline
                ids = build_queue(data, lab_ids)
                if a.limit: ids = ids[: a.limit]
                stage_extract(data, data, ids, client, a.extract_model, a.extract_effort, budget, not a.no_vision)
                status["remaining"] = len(build_queue(data, lab_ids)) if not a.limit else 0
                if not status["remaining"] and not a.limit:
                    rq = recheck_queue(data)
                    if rq:
                        log(f"recheck: {len(rq)} papers with rescuable rejected rows")
                        before = len(read_jsonl(data / "state" / "done.jsonl"))
                        stage_extract(data, data, rq, client, a.extract_model, a.extract_effort, budget, not a.no_vision)
                        got = {r["id"] for r in read_jsonl(data / "state" / "done.jsonl")[before:]}
                        append_jsonl(data / "state" / "recheck.jsonl", [{"id": i} for i in rq if i in got])
                        status["remaining"] = len(recheck_queue(data))
            if a.stage in ("all", "merge") and not status["remaining"]:
                stage_merge(data, lab_rows)
            # data verification (plan step 2): runs once DATA/verify/tier1.csv is in the data
            if a.stage == "all" and not status["remaining"] and (data / "verify" / "tier1.csv").exists():
                from . import verify_rows
                if not client: client = subq.Client(); client.deadline = deadline
                if not verify_rows.stage_verify(data, client, a.extract_model, os.environ.get("VERIFY_EFFORT", "high"), budget, T0, log, git_sync):
                    status["remaining"] = 1
                save_usage(data, client)
    except subq.KeysExhausted as e:
        log("STOP:", e); status["keys_exhausted"] = True
    (data / "status.json").write_text(json.dumps(status))
    git_sync(data, "harvest: status")
    log("status:", status)


if __name__ == "__main__":
    main()
