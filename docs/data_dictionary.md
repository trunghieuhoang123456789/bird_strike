# Data dictionary

## Raw inputs (`data/raw/`, not committed; fetched by `scripts/download_data.py`)

| File | Source | Rows | Notes |
| --- | --- | --- | --- |
| `wildlife_impacts.csv` | FAA National Wildlife Strike Database, TidyTuesday extract 2019-07-23 | 56,978 | American, Delta, Southwest, United; 1990–2018 |
| `elton_birds.rda` → `elton_birds.csv` | EltonTraits 1.0 (Wilman et al., 2014), via the `traitdata` R package | 10,009 | converted once with `pyreadr` |

## FAA fields used

| Raw column | Clean column | Meaning | Treatment |
| --- | --- | --- | --- |
| `incident_date`, `incident_year`, `incident_month` | `date`, `year`, `month` | Date of strike | |
| `operator`, `atype`, `num_engs` | same | Airline, aircraft type, engines | descriptive only |
| `airport_id`, `airport`, `state` | same | Airport | descriptive only |
| `species_id` | `species_id`, `bird` | FAA species code | codes starting with a digit (mammals, reptiles) and `UNKBB` are not birds |
| `species` | `species` | Common name or group name | whitespace stripped |
| `damage` | `damage`, `damaged`, `substantial` | N none · M minor · M? damaged, severity unknown · S substantial | `damaged` = M, M?, S; `substantial` = S; missing stays missing |
| `speed` | `speed_kt` | Indicated airspeed (kt) | 0 kt treated as missing |
| `height` | `height_ft`, `height_band` | Height above ground level (ft) | bands: 0, 1–100, 101–500, 501–1,000, 1,001–3,000, >3,000 |
| `phase_of_flt` | `phase` | Phase of flight | `.strip().title()`: 24 spellings → 12 phases |
| `time_of_day`, `sky`, `precip` | same | Conditions | descriptive only |
| `cost_repairs_infl_adj` | same | Repair cost (inflation-adjusted) | 98.9% missing; not analysed |

## Derived fields (`data/processed/strikes.parquet`)

| Column | Definition |
| --- | --- |
| `mass_kg` | EltonTraits species-average body mass / 1000; species-level matches only |
| `mass_source` | `name` (direct English-name match) or `species_map` (hand-checked table) |
| `id_level` | `species`, `group of species`, `unknown bird, size given`, `unknown bird`, `not a bird` |
| `tas_kt` | IAS / √σ(h), ISA troposphere, missing height = 0 ft |
| `E_kJ` | ½ · `mass_kg` · (`tas_kt` × 0.514444)² / 1000 |
| `E_ias_kJ` | same with IAS (sensitivity only) |

## `data/species_map.csv`

Hand-checked mapping for 28 FAA names that differ from EltonTraits English names, matched by scientific name.
Columns: `faa_name` (lower case), `elton_scientific`, `reason`. A unit test verifies that every scientific name exists in EltonTraits.

## Result tables (`results/`)

| File | Content |
| --- | --- |
| `key_facts.json` | every number quoted in the paper and README |
| `missing.csv`, `funnel.csv`, `unmatched_species.csv` | coverage and sample selection |
| `damage_by_identification.csv`, `yearly.csv` | selection and reporting bias |
| `damage_by_energy_band.csv`, `exceedance_by_vc.csv` | comparison with certification energies |
| `model_a.csv`, `model_b_odds.csv`, `calibration.csv` | damage models |
| `risk_by_phase.csv`, `risk_by_height.csv`, `top_damaging_species.csv` | where risk is concentrated |
| `sensitivity.csv` | robustness checks |
| `vietnam_birds.csv` | energies for large Vietnamese species |
