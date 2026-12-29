# Bird-Strike Energy vs Aircraft Certification

**How well does the 4-lb bird certification standard cover real bird strikes?**
An energy-based analysis of 56,978 strikes on US airliners, 1990–2018.

[![Paper](https://img.shields.io/badge/paper-PDF-b31b1b)](paper/paper.pdf)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![Tests](https://img.shields.io/badge/tests-39%20passing-2f855a)

US airworthiness rules require transport aeroplanes to complete a flight safely after striking a **4-lb (1.81 kg) bird**
at the design cruising speed V<sub>C</sub> (14 CFR 25.571(e)), and the empennage to withstand an **8-lb (3.63 kg)
bird** (14 CFR 25.631). This repository translates each record in the FAA National Wildlife Strike Database into an
impact energy, by linking species to body mass (EltonTraits 1.0) and converting indicated to true airspeed with the
International Standard Atmosphere, and compares the observed distribution with the certification energies.

* 📄 **Paper:** [`paper/paper.pdf`](paper/paper.pdf) · [Markdown version](paper/paper.md)
* 📒 **Notes:** [analysis decisions](docs/analysis_notes.md) · [data dictionary](docs/data_dictionary.md)
* 📊 **Notebooks:** [exploration](notebooks/01_explore.ipynb) · [impact energy](notebooks/02_energy.ipynb) · [certification and damage model](notebooks/03_certification.ipynb)
* 🖥️ **Interactive app:** `streamlit run app/streamlit_app.py`

## Key findings

Analysable sample: 5,505 strikes with species, speed and damage known. V<sub>C</sub> = 340 kt (varied 300–360 kt).

| | Result |
| --- | --- |
| Certification energy, 4-lb / 8-lb bird at V<sub>C</sub> | **27.8 kJ / 55.5 kJ** |
| Median impact energy | **0.26 kJ**; 99th percentile 20.1 kJ; maximum 59.0 kJ (tundra swan, climb) |
| Damaging strikes above the 4-lb energy | **2.1%** (15 of 711); 1.4–5.8% for V<sub>C</sub> = 360–300 kt |
| Damaging strikes above the 8-lb energy | 0.1% (1 of 711) |
| Energy at 50% probability of damage | **6.3 kJ** (logistic model, cross-validated AUC 0.86) |
| Predicted damage at the 4-lb energy | 80% any, 40% substantial — consistent with a damage-tolerance criterion |
| Highest-risk context | Climb (21% damaged) and > 500 ft (23–32%); at equal energy, > 500 ft doubles the odds |
| Strikes above the 4-lb energy | all large birds: pelicans, swans, geese, bald eagles, sandhill crane; 11 of 18 in climb |

<p align="center"><img src="paper/figures/09_damage_curve.png" width="680" alt="Probability of damage vs impact energy"></p>

**Conclusion.** The single-bird airframe standard envelops about 98% of damaging strikes, robustly across design-speed
assumptions. Residual risk is concentrated in heavy, flocking birds struck during climb above 500 ft — a target for
wildlife management along departure paths rather than for a heavier design bird.

**Data caveats quantified in the paper:** only 9.7% of records are analysable, and these over-represent damaging strikes
(12.9% vs 7.6% overall) because remains from damaging strikes are more often identified; strike reports rose seven-fold
(651 in 1990 → 4,452 in 2018) while the damage rate fell from 12.4% to 5.3%, indicating growth in reporting of minor strikes.

## Method

```
FAA strike records ──clean──► species ─► body mass (EltonTraits + 28 hand-checked names)
                                │
             IAS, height ──ISA──► TAS = IAS/√σ,  σ = (1 − 2.25577e-5·h)^4.2559
                                │
                                ▼
                     E = ½ m TAS²  ──►  compare with ½·(4 lb)·V_C²  and  ½·(8 lb)·V_C²
                                │
                                ▼
          P(damage) = 1 / (1 + exp[−(a + b·log₁₀E)])   (calibration, sensitivity)
```

The damage model is deliberately parsimonious: two parameters, closed-form threshold energies, and a calibration check
by energy band. An extended model adds phase of flight and height to separate exposure from context.

## Reproducing the results

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
bash scripts/run_all.sh                # download (9 MB, no account), build, analyse, notebooks, tests (~1 min)
python scripts/build_paper_pdf.py      # optional: paper/paper.md -> paper/paper.pdf (needs Chrome)
streamlit run app/streamlit_app.py
```

Result tables (`results/`), figures (`paper/figures/`) and the app's data (`app/data/`) are committed, so the app and
tests run without downloading the raw data.

## Repository structure

```
src/birdstrike/       config.py        all assumptions (V_C, unit conversions, bands)
                      data.py          cleaning, damage coding, sample funnel
                      mass.py          species → body mass, group masses
                      physics.py       ISA density, IAS → TAS, kinetic energy
                      certification.py certification energies, exceedance
                      model.py         logistic damage curve, calibration, extended model
scripts/              download_data · build_dataset · analyze · build_app_data · make_notebooks · build_paper_pdf · run_all.sh
data/species_map.csv  hand-checked FAA → EltonTraits name mapping (with reasons)
results/              tables and key_facts.json (every number in the paper)
paper/                paper.md, paper.pdf, figures/
docs/                 analysis_notes.md, data_dictionary.md
notebooks/            three executed analysis notebooks
app/                  Streamlit app (4 pages)
tests/                39 tests: physics, cleaning, name matching, certification maths, model, app
```

## Interactive app

1. **Strike energy calculator** — choose a species (including large Vietnamese waterbirds), speed and height; compare with the 4-lb and 8-lb energies.
2. **Is the standard enough?** — vary V<sub>C</sub> and see the share of real strikes above the standard.
3. **Where is the risk?** — damage rates by phase of flight, height, month and species.
4. **Can the data fool us?** — reporting drift and sample selection.

To deploy: push to GitHub, then create an app at [share.streamlit.io](https://share.streamlit.io) with main file `app/streamlit_app.py`.

## Limitations

Energy comparison is a first-order screen: certification also depends on impact location, structure and material.
V<sub>C</sub> is assumed, not type-specific. The damage field mixes airframe and engine damage (engines are certified
separately under 14 CFR 33.76). Each strike is treated as a single bird. Masses are species averages. Height is above
ground level. Results describe four US carriers, 1990–2018. This is independent research, not engineering or regulatory advice.

## Citation

```bibtex
@misc{hoang2026birdstrike,
  author = {Hoàng, Hiếu Trung},
  title  = {How Well Does the 4-lb Bird Certification Standard Cover Real Bird Strikes?
            An Energy-Based Analysis of 57,000 US Airline Strike Records},
  year   = {2026},
  url    = {https://github.com/trunghieuhoang123456789/bird_strike}
}
```

## Acknowledgements

This project was developed under the mentorship of **Ngô Minh Đức**, who provided the initial codebase and analysis.
The student's report, written independently by **Hoàng Hiếu Trung**, will be added to this repository.

## Data sources

* FAA National Wildlife Strike Database — [TidyTuesday extract, 2019-07-23](https://github.com/rfordatascience/tidytuesday/tree/master/data/2019/2019-07-23).
* Wilman, H. et al. (2014). EltonTraits 1.0. *Ecology* 95: 2027 — [figshare](https://doi.org/10.6084/m9.figshare.c.3306933), via [traitdata](https://github.com/RS-eco/traitdata).
* 14 CFR [25.631](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25/subpart-D/subject-group-ECFRff93ea3edba9270/section-25.631), 25.571(e), 33.76; [FAA (2016), Bird Strike Requirements for Transport Category Airplanes](https://faa.niar.wichita.edu/Portals/0/FAA%20Bird%20strike%20-%20Cert%20by%20Analysis%20-%20Suzanne%20Masterson.pdf).
