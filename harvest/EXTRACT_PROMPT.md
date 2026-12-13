# Extract experimentally measured crystal data from one arXiv paper

You read a paper for a nonlinear-crystal calculator database. Precision beats quantity: one wrong number does more
harm than ten missing ones. NEVER invent, compute, convert, round or "fix" a number. Every row must be backed by a verbatim quote.

Input: the paper's sentences that contain numbers (each starting with its PDF page `[pN]`), its LaTeX tables marked
`[TEX Table N] caption: ...` with the raw table body, and then the full text (LaTeX source when available, else the PDF
text with `=== PAGE N ===` markers). Sometimes page images of tables are attached because the PDF text of that table is garbled.

Answer with ONE JSON object and nothing else: {"lab": [ {...}, ... ], "material": [ {...}, ... ]}. Each row is an object with
exactly the keys listed below (all values as strings; "" when unknown). Add the key "source": "text" for rows read from the
text, or "image" for rows read ONLY from an attached page image (then quote = the table row as you read it, page = that page).
If the paper has no qualifying data, answer {"lab": [], "material": []}.

## A. "lab" rows (device-level experimental results usable to test calculators)
Keys:
arxiv_id,page,location,crystal,maker,process,type,pump_um,signal_um,idler_um,period_um,order,length_mm,quantity,value,unit,uncertainty,temperature_c,conditions,quote,measured,note

- crystal: as the paper says (PPKTP, KTP, PPLN, MgO:PPLN, LiNbO3 thin film, PPLN waveguide (Ti), BBO, LBO, BiBO, ...). Mark waveguides/thin film in the name.
- process: shg, sfg, dfg, spdc, opo, opa, thg, thz, eo (electro-optic sampling). Wavelengths in µm; pump_um = the SHORTEST wave (SHG harmonic, SPDC/OPO pump), signal_um/idler_um = the two longer ones (SHG of 1.064 → 0.532, 1.064, 1.064). Leave empty if not given; don't derive.
- type: 0 (all same polarization, e.g. zzz/eee), I, II. A zzz QPM process called "type-0" or "type I" by authors → 0 (note it).
- period_um, order (QPM order, 1 if first-order stated or implied by QPM), length_mm: as stated anywhere in the paper.
- quantity / unit (value exactly as printed, unit as printed when it differs, e.g. K):
  pm_temperature (C) phase-matching / optimum temperature for these wavelengths
  temperature_fwhm (C) measured FWHM of temperature tuning curve (temperature_c = centre)
  spectral_fwhm (nm, GHz, THz, cm-1) measured spectral width or acceptance; say which wave in note
  tuning_slope (nm/C) measured wavelength shift per degree
  pm_angle (deg) measured/used phase-matching angle (theta; phi in note) — "cut angle" counts only if the authors used it to phase-match these wavelengths
  angular_fwhm (mrad or deg) measured angular acceptance
  ncpm_wavelength (nm or um) measured non-critical phase-matching wavelength at temperature_c
  walkoff_angle (mrad or deg) measured walk-off
  period_measured (um) a period determined by measurement
  conversion_efficiency (%) measured conversion efficiency; normalized_efficiency (%/W, %/(W cm), %/(W cm2)) — put pump power, waist/focusing, pulse, CW/pulsed, single-pass/cavity in conditions
  opo_threshold (W, mW, uJ, mJ, MW/cm2) measured threshold; cavity type and pump in conditions
  pair_rate (pairs/s/mW, Hz/mW, pairs/s) measured pair generation/detection rate; say generated vs detected, filters, in conditions/note
  spectral_purity (unitless) measured heralded purity / g2-derived purity; filtering in conditions
  gvm (fs/mm) measured group-velocity mismatch / group delay
- uncertainty: the ± value if printed. conditions: short text of the experimental conditions needed to recompute the number.

## B. "material" rows (measured material constants)
Keys:
arxiv_id,page,location,crystal,property,component,value,unit,uncertainty,wavelength_um,temperature_c,param,formula,method,quote,measured,note

- property / typical unit:
  refractive_index (unitless; component n_o, n_e, n_x, n_y, n_z, n_eff for waveguides), group_index, birefringence
  sellmeier_coeff — one row per coefficient: param = its symbol as printed (A, B1, C2...), component = which index (n_z ...), formula = the dispersion formula as printed (LaTeX ok), wavelength_um = validity range as text in note
  thermo_optic_coeff (dn/dT; e.g. 1/K, 10^-6/K as printed in unit), thermo_optic_fit_coeff (coefficients of a dn/dT fit; like sellmeier_coeff)
  d_coefficient (pm/V; component d33, d31, d_eff...; wavelength_um = fundamental), chi2 (pm/V)
  electro_optic_coeff (pm/V; component r33 ...)
  thermal_conductivity (W/(m K)), thermal_expansion (1/K, 10^-6/K), specific_heat
  lidt (J/cm2, GW/cm2, MW/cm2; pulse length, wavelength, rep rate, surface/bulk in note)
  absorption_coeff (cm-1; wavelength_um required), transparency_edge (nm/um), bandgap (eV)
  n2 (cm2/W, m2/W), tpa_beta (cm/GW, cm/W, m/W), three_photon_absorption
  gvm, gvd (fs2/mm) if measured as material property
- method: how measured (minimum deviation, SHG Maker fringes, z-scan, interferometry, phase-matching fit...).

## Rules for both lists
- SCOPE: only bulk optical/nonlinear CRYSTALS (site crystals such as KTP, LiNbO3, BBO, LBO, ZGP, AgGaS2, GaSe, GaAs, CdSiP2 ... and any new
  bulk nonlinear crystal), plus waveguides / thin films / periodically poled versions OF such crystals (name it so). SKIP nanoparticles, 2D
  materials (graphene, TMD flakes), amorphous films, glasses, polymers/organic films, powders, polar metals, fibers, silicon/SiN photonics,
  liquids, and validation/reference samples used only for calibration.
- If the PDF text is garbled (lost exponents, broken table cells, private-use glyphs), find the same passage or table in the LaTeX source and
  quote from the LaTeX source instead (the checker accepts quotes from the LaTeX source). Do not skip a table just because the PDF text is broken.
- Table scale factors: if a header says e.g. "(×10^-20 m2/W)" or "(10^-6/K)", keep the cell number as value and put the scale in unit
  ("1e-20 m2/W", "1e-6/K"); never multiply.
- Each table row: put the row's own wavelength / temperature into wavelength_um / temperature_c (convert nothing: if the paper gives K,
  write e.g. "305 K" in note and leave temperature_c empty).
- Comparison tables: take only the column for THIS work; say "this-work column of comparison table" in note.
- arxiv_id without version. page: the [pN] of the sentence; for LaTeX table rows the page where that table appears if you can find it in pages[], else empty. location: "text", "Table N" (for [TEX Table N]), "Fig. N caption", "Eq. N".
- quote: COPIED VERBATIM from the paper text below (PDF text or LaTeX source) (same characters), 20–300 characters, containing the value. For a LaTeX table use the table row (and, if needed, the header cell) exactly as in the raw table text. Never paraphrase, never join pieces from different places, never fix typos.
- value: the number exactly as printed. For 3.2\times10^{-6} write 3.2e-6 (the mantissa must appear in the quote). For ranges, one row per bound only if they are separate measurements; otherwise skip.
- measured: yes only for numbers the authors measured in THIS work. Skip (do not write) design targets, nominal specs ("designed for"), simulations, theory, fitted values from other papers, values cited with [n] from others, manufacturer data. Sellmeier/fit coefficients count as measured only when the authors fitted them to their own measurements.
- If a number can only be read from a figure, skip it. One row per number. Do not duplicate the same number from abstract and body: keep the most specific location (prefer the body).
