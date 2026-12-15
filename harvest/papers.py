"""Get one paper's text: PDF from the free public Google Cloud bucket gs://arxiv-dataset (anonymous HTTPS, no billing
project, no requester-pays), LaTeX source from arXiv itself through ONE process-wide limiter (one request per 3.1 s;
never spread over several runners: the workflow allows only one extract job at a time).
"""
import gzip, io, json, re, subprocess, tarfile, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

UA = {"User-Agent": "crystal-data-harvest/2.0 (research; polite client; github.com/aminsadidi/arxiv-harvest)"}
GCS = "https://storage.googleapis.com"


class ArxivLimiter:
    """Serializes every request to arxiv.org: at most one per `gap` seconds."""
    def __init__(self, gap=3.1):
        self.gap = gap; self.lock = threading.Lock(); self.next = 0.0; self.calls = 0

    def get(self, url, tries=4):
        for k in range(tries):
            with self.lock:
                wait = self.next - time.time()
                if wait > 0: time.sleep(wait)
                self.next = time.time() + self.gap; self.calls += 1
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                        return r.read()
                except urllib.error.HTTPError as e:
                    if e.code in (403, 404, 410): return None
                    if e.code in (429, 503): self.next = time.time() + 30 * (k + 1)
                except Exception:
                    self.next = time.time() + 10 * (k + 1)
        return None


def _get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
            time.sleep(3 * (k + 1))
        except Exception:
            time.sleep(3 * (k + 1))
    return None


def gcs_pdf(aid):
    """Latest version of the PDF from gs://arxiv-dataset, or None."""
    return gcs_pdf_named(aid)[0]


def gcs_pdf_named(aid):
    """(pdf bytes or None, version such as "v3" or "")."""
    if "/" in aid:   # old style: quant-ph/0001001 -> arxiv/quant-ph/pdf/0001/0001001vN.pdf
        arch, num = aid.split("/", 1); prefix = f"arxiv/{arch}/pdf/{num[:4]}/{num}v"
    else:
        prefix = f"arxiv/arxiv/pdf/{aid.split('.')[0]}/{aid}v"
    lst = _get(f"{GCS}/storage/v1/b/arxiv-dataset/o?" + urllib.parse.urlencode({"prefix": prefix, "fields": "items(name)"}))
    if not lst: return None, ""
    names = [i["name"] for i in json.loads(lst).get("items", []) if i["name"].endswith(".pdf")]
    if not names: return None, ""
    name = max(names, key=lambda n: int(re.search(r"v(\d+)\.pdf$", n).group(1)))
    b = _get(f"{GCS}/arxiv-dataset/{urllib.parse.quote(name)}")
    return (b, re.search(r"(v\d+)\.pdf$", name).group(1)) if b and b[:4] == b"%PDF" else (None, "")


def pdf_pages(b):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(b); f.flush()
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", f.name, "-"], capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
    return out.split("\f")[:-1] if "\f" in out else [out]


def page_images(b, pages, dpi=110):
    """PNG bytes of the given 1-based pages."""
    out = []
    with tempfile.TemporaryDirectory() as d:
        p = f"{d}/a.pdf"; open(p, "wb").write(b)
        for n in pages:
            subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-f", str(n), "-l", str(n), "-singlefile", p, f"{d}/p{n}"], capture_output=True, timeout=120)
            try: out.append((n, open(f"{d}/p{n}.png", "rb").read()))
            except OSError: pass
    return out


def tex_from_source(b):
    try: raw = gzip.decompress(b)
    except Exception: raw = b
    texts = []
    try:
        with tarfile.open(fileobj=io.BytesIO(raw)) as t:
            for m in t.getmembers():
                if m.isfile() and m.name.lower().endswith((".tex", ".ltx")) and m.size < 5_000_000:
                    texts.append((m.name, t.extractfile(m).read().decode("utf-8", "replace")))
    except tarfile.TarError:
        s = raw.decode("utf-8", "replace")
        if "\\begin{document}" in s or "\\documentclass" in s: texts.append(("main.tex", s))
    texts.sort(key=lambda x: (0 if "\\begin{document}" in x[1] else 1, x[0]))
    return "\n".join(f"%%%% FILE {n}\n{s}" for n, s in texts)


def strip_comments(s): return re.sub(r"(?<!\\)%.*", "", s)


def tables(tex):
    tex = strip_comments(tex); out = []; n = 0
    for m in re.finditer(r"\\begin\{(table\*?|sidewaystable\*?|longtable)\}(.*?)\\end\{\1\}", tex, re.S):
        n += 1; body = m.group(2)
        cap = re.search(r"\\caption\s*(?:\[[^\]]*\])?\s*\{(.*)", body, re.S)
        out.append({"n": n, "caption": (cap.group(1)[:600] if cap else ""), "body": body[:12000]})
    return out


def clean_tex(tex):
    """LaTeX without comments, preamble and bibliography (what the model reads)."""
    t = strip_comments(tex)
    t = re.sub(r"%%%% FILE [^\n]*\n", "\n", t)
    if "\\begin{document}" in t: t = t.split("\\begin{document}", 1)[1]
    t = re.split(r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography", t)[0]
    return re.sub(r"\n\s*\n+", "\n\n", t)


def get_paper(aid, limiter, want_tex=True):
    """-> {id, pages, tex, tables, pdf(bytes or None), src_from}"""
    pdf, version = gcs_pdf_named(aid); src_from = "gcs" if pdf else ""
    tex = ""
    if want_tex:
        src = limiter.get(f"https://arxiv.org/e-print/{aid}")
        if src and src[:4] == b"%PDF":
            pdf = pdf or src; src_from = src_from or "arxiv"
        elif src:
            try: tex = tex_from_source(src)
            except Exception: tex = ""
    if not pdf:
        b = limiter.get(f"https://arxiv.org/pdf/{aid}")
        if b and b[:4] == b"%PDF": pdf, src_from = b, "arxiv"
    pages = []
    if pdf:
        try: pages = pdf_pages(pdf)
        except Exception: pages = []
    return {"id": aid, "pages": pages, "tex": tex, "tables": tables(tex) if tex else [], "pdf": pdf, "src_from": src_from,
            "version": version or "latest"}   # arXiv serves the latest version; GCS names it
