"""Search arXiv (official API, one request every 3 s) for papers on each crystal; write papers.jsonl with abstracts.
    python3 search.py crystals.json OUTDIR [--only KTiOPO4,LiNbO3]
"""
import json, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
UA = {"User-Agent": "crystal-data-harvest/2.0 (research; polite client; github.com/aminsadidi/arxiv-harvest)"}
A = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
OPT = ('(abs:nonlinear OR abs:"second harmonic" OR abs:"second-harmonic" OR abs:"phase matching" OR abs:"phase-matching" OR abs:"phase matched" '
       'OR abs:"refractive index" OR abs:"refractive indices" OR abs:Sellmeier OR abs:"thermo-optic" OR abs:parametric OR abs:"frequency conversion" '
       'OR abs:"frequency doubling" OR abs:"two-photon absorption" OR abs:"damage threshold" OR abs:"thermal conductivity" OR abs:"down-conversion" '
       'OR abs:"downconversion" OR abs:"sum-frequency" OR abs:"sum frequency" OR abs:"difference frequency" OR abs:"difference-frequency" '
       'OR abs:"photon pair" OR abs:"photon pairs" OR abs:"quasi-phase" OR abs:"periodically poled" OR abs:"nonlinear refractive" OR abs:"thermal expansion" '
       'OR abs:"optical absorption" OR abs:birefringence OR abs:dispersion)')
def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:
            print("retry", k, e, file=sys.stderr, flush=True); time.sleep(10 * (k + 1))
    raise RuntimeError(url)
def run(q, cap):
    out, start = [], 0
    while start < cap:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "start": start, "max_results": min(500, cap - start), "sortBy": "relevance"})
        root = ET.fromstring(get(url)); time.sleep(3.1)
        es = root.findall("a:entry", A)
        tot = int(root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text)
        for e in es:
            vid = e.find("a:id", A).text.rsplit("/abs/", 1)[-1]
            cats = [c.get("term") for c in e.findall("a:category", A)]
            jr = e.find("x:journal_ref", A); doi = e.find("x:doi", A)
            out.append({"id": re.sub(r"v\d+$", "", vid), "version_id": vid, "title": " ".join(e.find("a:title", A).text.split()),
                        "year": int(e.find("a:published", A).text[:4]), "cats": cats, "abstract": " ".join(e.find("a:summary", A).text.split()),
                        "journal_ref": jr.text if jr is not None else "", "doi": doi.text if doi is not None else ""})
        start += len(es)
        if not es or start >= tot: break
    return out, tot
def main():
    crystals = json.load(open(sys.argv[1])); outd = Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True)
    only = None
    if "--only" in sys.argv: only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    cap = int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 1500
    pf = outd / "papers.jsonl"; done = set()
    seen = {}
    if pf.exists():
        for l in pf.read_text().splitlines():
            p = json.loads(l); seen[p["id"]] = p
    log = outd / "search_log.jsonl"
    if log.exists(): done = {json.loads(l)["key"] for l in log.read_text().splitlines()}
    for key, c in crystals.items():
        if only and key not in only: continue
        if key in done: continue
        names = " OR ".join(f'abs:"{a}"' if " " in a or "-" in a else f"abs:{a}" for a in c["aliases"])
        q = f"({names})" + ("" if c.get("no_filter") else f" AND {OPT}")
        try:
            res, tot = run(q, cap)
        except Exception as e:
            print("FAILED", key, e, file=sys.stderr, flush=True); continue
        new = 0
        for p in res:
            if p["id"] in seen:
                if key not in seen[p["id"]]["crystals"]: seen[p["id"]]["crystals"].append(key)
                continue
            p["crystals"] = [key]; seen[p["id"]] = p; new += 1
        # rewrite with merged crystal lists after every crystal, so a stop at any moment loses nothing
        pf.write_text("".join(json.dumps(p) + "\n" for p in seen.values()))
        with log.open("a") as fh: fh.write(json.dumps({"key": key, "total": tot, "got": len(res), "new": new}) + "\n")
        print(key, tot, len(res), new, flush=True)
main()
