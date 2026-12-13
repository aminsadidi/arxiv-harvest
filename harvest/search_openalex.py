"""Find arXiv papers whose FULL TEXT matches crystal x topic terms (OpenAlex, arXiv source only); merge into papers.jsonl.
    python3 search_openalex.py crystals.json OUTDIR [--only K1,K2] [--cap 600]
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
ARXIV = "S4306400194"
UA = {"User-Agent": "crystal-data-harvest/1.0"}
TOPICS = {
 "material": '(Sellmeier OR "refractive index" OR "refractive indices" OR "thermo-optic" OR "thermal conductivity" OR "thermal expansion" OR "damage threshold" OR "two-photon absorption" OR "nonlinear coefficient" OR "nonlinear refractive index" OR "absorption coefficient" OR "nonlinear optical coefficient")',
 "device": '("phase-matching temperature" OR "phase matching temperature" OR "phase-matching angle" OR "phase matching angle" OR "poling period" OR "temperature bandwidth" OR "acceptance bandwidth" OR "temperature acceptance" OR "angular acceptance" OR "conversion efficiency" OR "oscillation threshold" OR "walk-off" OR "spectral bandwidth" OR "phase-matched")',
}
def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r: return json.load(r)
        except Exception as e:
            print("retry", k, e, flush=True); time.sleep(5 * (k + 1))
    raise RuntimeError(url)
def abstract(inv):
    if not inv: return ""
    pos = sorted((i, w) for w, ii in inv.items() for i in ii)
    return " ".join(w for _, w in pos)
def main():
    crystals = json.load(open(sys.argv[1])); outd = Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    cap = int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 600
    pf = outd / "papers.jsonl"; seen = {}
    if pf.exists():
        for l in pf.read_text().splitlines():
            p = json.loads(l); seen[p["id"]] = p
    log = outd / "openalex_log.jsonl"
    done = {json.loads(l)["key"] for l in log.read_text().splitlines()} if log.exists() else set()
    for key, c in crystals.items():
        if only and key not in only: continue
        names = " OR ".join(f'"{a}"' for a in c["aliases"])
        for topic, terms in TOPICS.items():
            lk = f"{key}|{topic}"
            if lk in done: continue
            q = f"({names}) AND {terms}"
            cursor, got, new, tot, failed = 1, 0, 0, None, False
            while cursor and got < cap:
                url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f"locations.source.id:{ARXIV},fulltext.search:{q.replace(',', ' ')}",
                       "per-page": 200, "page": cursor, "select": "title,publication_year,ids,doi,abstract_inverted_index"})
                try: d = get(url)
                except Exception as e: print("FAILED", lk, e, flush=True); failed = True; break
                tot = d["meta"]["count"]
                for w in d["results"]:
                    ax = (w.get("ids") or {}).get("arxiv")
                    if not ax: continue
                    aid = re.sub(r"v\d+$", "", ax.rsplit("/abs/", 1)[-1]); got += 1
                    if aid in seen:
                        p = seen[aid]
                        if key not in p["crystals"]: p["crystals"].append(key)
                        p.setdefault("via", []); p["via"] = sorted(set(p["via"] + [f"openalex:{topic}"]))
                        continue
                    seen[aid] = {"id": aid, "version_id": aid, "title": " ".join((w.get("title") or "").split()), "year": w.get("publication_year"),
                                 "cats": [], "abstract": abstract(w.get("abstract_inverted_index")), "journal_ref": "", "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                                 "crystals": [key], "via": [f"openalex:{topic}"]}; new += 1
                cursor = cursor + 1 if len(d["results"]) == 200 else None
                time.sleep(0.3)
            if not failed:   # a failed query is not logged, so the next pass retries it
                with log.open("a") as fh: fh.write(json.dumps({"key": lk, "total": tot, "got": got, "new": new}) + "\n")
            print(lk, tot, got, new, flush=True)
            pf.write_text("".join(json.dumps(p) + "\n" for p in seen.values()))
main()
