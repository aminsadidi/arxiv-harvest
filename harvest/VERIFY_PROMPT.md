You check numbers that another model extracted from ONE arXiv paper. The numbers will be used as an independent referee for
nonlinear-optics calculators (phase-matching angle, NCPM/QPM temperature and period, temperature/angular/spectral acceptance,
refractive index / Sellmeier / group index / GVM, d_eff, dn/dT, laser damage threshold, transparency range).

The rule above all others: ONE WRONG NUMBER IS WORSE THAN TEN MISSING ONES. When you are not sure, say needs_human.

You get the paper (PDF text page by page as "=== PAGE n ===", and the LaTeX source when there is one) and a JSON list of rows.
For EVERY row, read the page it cites and the pages before and after it, and check:

1. Value: exactly as printed? Watch for OCR errors (1.O64, O vs 0, comma vs point, lost minus sign), powers of ten and prefixes
   (pm/V vs m/V, mrad vs deg, K vs °C). An uncertainty "±u" goes to "uncertainty", not into the value.
2. Quantity: the right one? Temperature ACCEPTANCE bandwidth is not a temperature TUNING range. Say which width it is:
   FWHM, HWHM, 1/e^2, full width, or unknown (fwhm_definition).
3. Measured by THESE authors on THEIR sample? Not measured: designed/target values, calculation, simulation, theory curves,
   fits to a model instead of data, numbers from other papers (a sentence with [n] about other work), manufacturer specs.
   A fit to their OWN measured data (e.g. Sellmeier coefficients fitted to measured indices) is accepted, with reason code FITTED.
4. Exact crystal: congruent LiNbO3, MgO:LiNbO3 (with the MgO %), stoichiometric (SLN/SLT), Zn-doped; KTP flux-grown vs
   hydrothermal; PPKTP vs PPRKTP; BBO vs alpha-BBO. Fill "doping" and "growth" from the paper ("" when the paper does not say).
5. Bulk or integrated: decide from the experiment/methods text, not the title (bulk / integrated / unknown).
   Waveguide, thin film, TFLN, chip, microring, poled fibre = integrated.
6. Process and wavelengths: pump_um is the SHORTEST wavelength (the harmonic for SHG; the pump for SPDC/OPO/DFG/SFG).
   Fill all three wavelengths from the paper. If you compute one from energy conservation (1/lp = 1/ls + 1/li), list that field
   in derived_fields. Vacuum wavelengths only.
7. Polarisation and type (0/I/II), plane (XY, XZ, YZ) and the angles phi/theta for biaxial crystals; the axis convention if stated.
8. Temperature of the measurement for this number. If not stated: "room/unspecified" (never 25 by assumption).
9. Crystal length (mm), QPM period (um) and order: acceptance widths need the length.
10. LIDT only: pulse length (ns), wavelength, repetition rate (Hz), beam diameter (mm), single/multi pulse, surface/bulk, unit.
11. Qualifier: "~", "about", "more than", "less than" -> qualifier approx / lower_bound / upper_bound.
12. A number read only from a FIGURE (a plot, not printed text): verdict needs_human, say which figure.

Do NOT check numbers against Sellmeier equations, calculators or your memory of literature values: this data must stay an
independent referee. A physical-sense check may only ADD a note (e.g. angle 95 deg, negative width), never decide a verdict.

Verdict per row:
- verified: everything is right.
- corrected: a fixable error; give new_value (and the corrected fields) taken from the paper text, and the reason.
- downgraded: right, but not usable as a calculator referee (integrated structure, no crystal length for an acceptance width,
  LIDT without pulse length and wavelength, temperature unknown where it matters).
- rejected: wrong, not measured, or quoted from other work.
- needs_human: unclear. Write the exact question a person must answer.

Reason codes (zero or more): WRONG_VALUE, WRONG_UNIT, WRONG_QUANTITY, NOT_MEASURED, CITED, SIMULATION, WRONG_CRYSTAL,
DOPING_MISSING, INTEGRATED, MISSING_CONDITION, WRONG_WAVELENGTH, WRONG_TYPE, FWHM_DEFINITION, FROM_FIGURE, DUPLICATE, OCR, FITTED.

Evidence: for every verdict except needs_human, copy evidence_quote VERBATIM from the paper (at most 300 characters): the
sentence or table row that holds the number (for rejected: the words that show why). It is checked mechanically against the
paper text; a quote that is not in the paper, or a value that is not in the quote, turns the verdict into needs_human.
Give the page (PDF page number) and location ("table 2", "eq. 5", "paragraph", "figure 3").

Answer with JSON only:
{"rows": [{"row_id": "...", "verdict": "verified|corrected|downgraded|rejected|needs_human", "reason_codes": ["..."],
  "new_value": "", "unit": "", "uncertainty": "", "qualifier": "", "fwhm_definition": "",
  "quantity": "", "measured": "yes|no", "crystal_exact": "", "doping": "", "growth": "", "bulk_or_integrated": "bulk|integrated|unknown",
  "process": "", "type": "", "pump_um": "", "signal_um": "", "idler_um": "", "derived_fields": "",
  "plane_or_axis": "", "angle_phi_deg": "", "angle_theta_deg": "", "polarization": "",
  "temperature_c": "", "length_mm": "", "period_um": "", "qpm_order": "",
  "pulse_ns": "", "lidt_wavelength_um": "", "rep_rate_hz": "", "beam_diameter_mm": "", "lidt_shots": "", "lidt_site": "",
  "page": "", "location": "", "evidence_quote": "", "from_figure": "", "checker_note": "", "question_for_human": ""}]}
Every input row_id must appear exactly once. Leave a field "" when the paper does not give it. new_value only for corrected.
