"""Row checks reused from the earlier harvest (verify.py): the quote must be in the paper (PDF page text, +-1 page, or the
LaTeX source), the value must be a number in the quote (or its mantissa with the exponent), the row must be marked measured,
the quantity must be known and the number physical. New: a row read from a page IMAGE (garbled table, no LaTeX) is kept only
when its value is also a number in that page's PDF text; it gets page_checked=image and the flag image_table.
"""
import re, unicodedata
LABQ = {"pm_temperature", "temperature_fwhm", "spectral_fwhm", "tuning_slope", "pm_angle", "angular_fwhm", "ncpm_wavelength", "walkoff_angle",
        "period_measured", "conversion_efficiency", "normalized_efficiency", "opo_threshold", "pair_rate", "spectral_purity", "gvm"}
MATP = {"refractive_index", "group_index", "birefringence", "sellmeier_coeff", "thermo_optic_coeff", "thermo_optic_fit_coeff", "d_coefficient", "chi2",
        "electro_optic_coeff", "thermal_conductivity", "thermal_expansion", "specific_heat", "lidt", "absorption_coeff", "transparency_edge", "bandgap",
        "n2", "tpa_beta", "three_photon_absorption", "gvm", "gvd"}
LABF = "arxiv_id,page,location,crystal,maker,process,type,pump_um,signal_um,idler_um,period_um,order,length_mm,quantity,value,unit,uncertainty,temperature_c,conditions,quote,measured,note".split(",")
MATF = "arxiv_id,page,location,crystal,property,component,value,unit,uncertainty,wavelength_um,temperature_c,param,formula,method,quote,measured,note".split(",")
NUM = re.compile(r"(?<![\w.])-?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?(?!\d)")
def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    for a, b in (("μ", "µ"), ("◦", "°"), ("º", "°"), ("−", "-"), ("–", "-"), ("—", "-"), ("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("ﬁ", "fi"), ("ﬂ", "fl")):
        s = s.replace(a, b)
    s = re.sub(r"-\s*\n\s*(?=[a-z])", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()
def squash(s): return re.sub(r"\s+", "", norm(s))
def nums(t):
    out = []
    for m in re.findall(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])", norm(t)):
        out.append(float(m.replace(",", "")))
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    for m in NUM.findall(norm(t).replace("{", " ").replace("}", " ").replace("$", " ").replace("~", " ")):
        try: out.append(float(m.replace(",", ".")))
        except ValueError: pass
    return out
def has(ns, v, rel=1e-9):
    """v (sign included) is one of the numbers ns."""
    return any(abs(x - v) <= rel * max(1.0, abs(v)) + 1e-12 for x in ns)
# mantissa x 10^exp written out: "3.2 x 10^-6", "3.2×10−6", LaTeX "3.2\times10^{-6}" (after norm and brace removal)
SCI = re.compile(r"(?<![\w.])(-?\d+(?:[.,]\d+)?)\s*(?:×|x|\*|·)\s*10\s*\^?\s*([-+]?)\s*(\d{1,3})(?!\d)")
PM_SCI = re.compile(r"\(\s*(-?\d+(?:[.,]\d+)?)\s*(?:±|\+/-|\\pm|pm)\s*\d+(?:[.,]\d+)?\s*\)\s*(?:×|x|\*|·)\s*10\s*\^?")
def alnum(s):
    """Letters and digits only, LaTeX commands and markup dropped: matches a LaTeX-form quote against PDF text and back."""
    s = re.sub(r"\\[a-zA-Z]+", " ", unicodedata.normalize("NFKC", s or ""))
    return re.sub(r"[^0-9a-z]", "", s.lower())
def num_field(x):
    """A wavelength/number field as printed ('1560 nm', '~1.55', '0.39 (CW)') -> float in µm-or-as-is, or None if not readable."""
    t = norm(x)
    m = re.search(r"-?\d+(?:\.\d+)?", t)
    if not m: return None
    v = float(m.group())
    if "nm" in t or v > 100 and "µm" not in t and "um" not in t: v = v / 1000   # printed in nm
    return v
def value_in_quote(v, q):
    if has(nums(q), v): return True
    if v == 0: return False
    t = re.sub(r"\\(?:times|cdot)", "×", re.sub(r"\\[,;:! ]", " ", q))
    t = norm(t).replace("{", " ").replace("}", " ").replace("$", " ").replace("~", " ")
    t = PM_SCI.sub(r"\1 × 10^", t)   # "(5.53 ± 0.46) × 10^-4" -> "5.53 × 10^-4"
    for m in SCI.finditer(t):
        man, sg, e = float(m.group(1).replace(",", ".")), m.group(2), int(m.group(3))
        exps = [-e] if sg == "-" else [e] if sg == "+" else [e, -e]   # a lost superscript minus leaves no sign
        if any(abs(man * 10 ** x - v) <= 1e-6 * abs(v) for x in exps): return True
    return False
def f(x):
    x = (x or "").strip()
    return float(x) if x else None
RANGES = {"pm_temperature": (-200, 400), "temperature_fwhm": (0, 300), "pm_angle": (0, 360), "spectral_purity": (0, 100.0001)}
def check(r, papers, kind):
    aid = re.sub(r"v\d+$", "", (r.get("arxiv_id") or "").strip().removeprefix("arXiv:"))
    p = papers.get(aid)
    if not p: return "paper text missing"
    if (r.get("measured") or "").strip().lower() not in ("yes", "y", "true", "1"): return "not marked measured"
    q = (r.get("quantity") if kind == "lab" else r.get("property") or "").strip()
    if q not in (LABQ if kind == "lab" else MATP): return f"unknown quantity {q!r}"
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", (r.get("value") or "").strip()): r["value"] = r["value"].replace(",", "")
    r["value"] = norm(r.get("value") or "").replace(" ", "")
    try: v = f(r.get("value"))
    except ValueError: return "value not a number"
    if v is None: return "no value"
    quote = r.get("quote") or ""
    if len(squash(quote)) < 12: return "quote too short"
    sq = squash(quote); pages = p["sq_pages"]
    try: page = int(float(r.get("page") or 0))
    except ValueError: page = 0
    order = ([page - 1, page - 2, page] if page else []) + list(range(len(pages)))
    found = next((i for i in order if 0 <= i < len(pages) and sq in pages[i]), None)
    if found is None:
        if sq in p["sq_tex"]: r["page_checked"] = "tex"
        else:   # same words and digits, only the markup differs (LaTeX quote vs PDF text, or the reverse)
            aq = alnum(quote)
            hit = None
            if len(aq) >= 20:
                hit = next((i for i in order if 0 <= i < len(pages) and aq in p["an_pages"][i]), None)
                if hit is None and aq in p["an_tex"]: hit = "tex"
            if hit is None: return "quote not found in paper"
            if hit == "tex": r["page_checked"] = "tex"
            else: r["page"] = str(hit + 1); r["page_checked"] = "pdf"
            r["note"] = ((r.get("note") or "") + " [quote matched without markup]").strip()
    else:
        if page and abs(found + 1 - page) > 1: r["note"] = (r.get("note") or "") + f" [page corrected {page}->{found+1}]"
        r["page"] = str(found + 1); r["page_checked"] = "pdf"
    if not value_in_quote(v, quote): return "value not in quote"
    if q in RANGES and not (RANGES[q][0] <= v <= RANGES[q][1]): return "out of physical range"
    if kind == "lab":
        for k in ("pump_um", "signal_um", "idler_um"):
            try: w = f(r.get(k))
            except ValueError:
                w = num_field(r.get(k))
                r["note"] = ((r.get("note") or "") + f" [{k} as printed: {r.get(k)}]").strip()
                r[k] = "" if w is None else f"{w:g}"
            if w is not None and not (0.15 <= w <= 3000): return f"{k} out of range"
        try:
            per = f(r.get("period_um"))
            if per is not None and not (0.2 <= per <= 1000): return "period out of range"
        except ValueError:
            r["note"] = (r.get("note") or "") + f" [period as printed: {r.get('period_um')}]"; r["period_um"] = ""
    r["qualifier"] = qualifier(quote)
    if q == "spectral_purity" and "%" in (r.get("unit") or "") and not (0 <= v <= 100.0001): return "out of physical range"
    r["arxiv_id"] = aid
    return None


def qualifier(quote):
    """approx / lower_bound / upper_bound / "" from the wording of the quote. A LaTeX tie (9.6~nm, Fig.~3) is a space, not "about"."""
    ql = norm(quote)
    ql = re.sub(r"(?<=[\d}$])\s*~\s*(?=[A-Za-z\\$%°(])", " ", ql)
    ql = re.sub(r"(?<=[A-Za-z.])~(?=[\dA-Z\\])", " ", ql)
    if re.search(r"(above|over|more than|exceed\w*|at least|>|≥|in excess of|up to|as high as)\s*\$?\s*[\d~]", ql) or re.search(r"(greater|higher) than", ql): return "lower_bound"
    if re.search(r"(below|less than|at most|<|≤|as low as)\s*\$?\s*\d", ql): return "upper_bound"
    if re.search(r"~|≈|∼|\\sim|\\approx|approx|about|around|roughly|nearly|of the order|estimated", ql): return "approx"
    return ""


def paper_index(paper):
    return {"sq_pages": [squash(x) for x in paper["pages"]], "sq_tex": squash(paper.get("tex", "")),
            "an_pages": [alnum(x) for x in paper["pages"]], "an_tex": alnum(paper.get("tex", "")),
            "page_nums": [nums(x) for x in paper["pages"]]}


def check_row(r, index, kind):
    """None when kept (r is updated in place), else the reason it was rejected."""
    if (r.get("source") or "") == "image":
        aid = re.sub(r"v\d+$", "", (r.get("arxiv_id") or "").strip().removeprefix("arXiv:"))
        try: page = int(float(r.get("page") or 0))
        except ValueError: page = 0
        if not (1 <= page <= len(index["page_nums"])): return "image row without valid page"
        if (r.get("measured") or "").strip().lower() not in ("yes", "y", "true", "1"): return "not marked measured"
        q = (r.get("quantity") if kind == "lab" else r.get("property") or "").strip()
        if q not in (LABQ if kind == "lab" else MATP): return f"unknown quantity {q!r}"
        try: v = f(r.get("value"))
        except ValueError: return "value not a number"
        if v is None: return "no value"
        if not has(index["page_nums"][page - 1], v): return "image value not on page text"
        if q in RANGES and not (RANGES[q][0] <= v <= RANGES[q][1]): return "out of physical range"
        r["arxiv_id"] = aid; r["page_checked"] = "image"; r["qualifier"] = ""; r["note"] = ((r.get("note") or "") + " [image_table]").strip()
        return None
    return check(r, {re.sub(r"v\d+$", "", (r.get("arxiv_id") or "").strip().removeprefix("arXiv:")): index}, kind)
