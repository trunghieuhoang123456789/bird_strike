# How Well Does the 4-lb Bird Certification Standard Cover Real Bird Strikes? An Energy-Based Analysis of 57,000 US Airline Strike Records

**Hoàng Hiếu Trung** · Independent research · December 2026

---

## Abstract

Transport-category aeroplanes certified under US regulations must remain capable of safe flight and landing after striking a 4-lb (1.81 kg) bird at the design cruising speed V<sub>C</sub> (14 CFR 25.571(e)), and the empennage after striking an 8-lb (3.63 kg) bird (14 CFR 25.631). This study asks how much of the observed bird-strike hazard falls within these design cases. We combine 56,978 strike records reported by the four largest US airlines between 1990 and 2018 (FAA National Wildlife Strike Database) with species-average body masses from EltonTraits 1.0, convert indicated airspeed to true airspeed with the International Standard Atmosphere, and compute the kinetic energy of each impact. For the 5,505 strikes with known species, speed and damage outcome, the median impact energy is 0.26 kJ and 99% of impacts are below 20.1 kJ, against a certification energy of 27.8 kJ for the 4-lb bird at an assumed V<sub>C</sub> of 340 kt. Only 2.1% of damaging strikes (15 of 711) exceeded this energy; the share remains below 6% for any V<sub>C</sub> between 300 and 360 kt. A one-variable logistic model of damage on log₁₀ energy is well calibrated (maximum band error 1.7 percentage points; cross-validated AUC 0.86) and places the 50% damage threshold at 6.3 kJ. At the certification energy the model predicts some damage in 80% of strikes, which is consistent with a standard that requires continued safe flight rather than the absence of damage. All 18 strikes above the 4-lb energy involved large birds (pelicans, swans, geese, eagles, cranes), and 11 occurred during climb; at equal energy, strikes above 500 ft carried about twice the odds of damage. We conclude that the single-bird airframe standard envelops nearly all recorded strikes, and that residual risk is concentrated in large, flocking species along departure paths, which is primarily a wildlife-management rather than a structural-design problem. We quantify two biases that affect any analysis of these data: selective species identification of damaging strikes, and a seven-fold rise in reporting of minor strikes over the study period.

**Keywords:** bird strike, airworthiness certification, 14 CFR Part 25, kinetic energy, true airspeed, logistic regression, aviation safety

---

## 1. Introduction

Collisions between aircraft and birds are among the most frequent safety occurrences in commercial aviation. Most are harmless, but a small number cause substantial structural or engine damage, and a few, such as US Airways Flight 1549 in 2009, lead to accidents. Airframe certification addresses the hazard through deterministic design cases: a bird of specified mass striking the aeroplane at a specified speed. The adequacy of these design cases has been debated for decades, including within the FAA's Aviation Rulemaking Advisory Committee, because both bird populations and aircraft operations have changed since the requirements were written.

Existing public analyses of the FAA strike database are mostly descriptive: which species are struck most often, in which months, at which airports. They rarely translate a strike record into the physical quantity that the certification standard is expressed in. This study does so. Its contributions are:

1. an impact-energy estimate for each strike, combining species body mass with true airspeed derived from indicated airspeed and height;
2. a direct comparison of the observed energy distribution with the 4-lb and 8-lb certification energies, with sensitivity to the assumed V<sub>C</sub>;
3. a simple, interpretable dose–response model relating impact energy to the probability of damage;
4. an explicit quantification of the sample-selection and reporting biases that limit what the data can show.

The research questions are:

* **RQ1.** What is the distribution of impact energy in recorded strikes?
* **RQ2.** At what energies does damage, and substantial damage, become likely?
* **RQ3.** What share of damaging strikes exceed the 4-lb and 8-lb certification energies?
* **RQ4.** In which phases of flight, at which heights and with which species is the residual risk concentrated?

## 2. Regulatory background

| Requirement | Structure | Bird mass | Impact speed | Criterion |
| --- | --- | --- | --- | --- |
| 14 CFR 25.571(e)(1) | Airframe (fuselage, wing, windshield frame) | 4 lb (1.81 kg) | V<sub>C</sub> at sea level, or 0.85 V<sub>C</sub> at 8,000 ft | Successful completion of the flight |
| 14 CFR 25.631 | Empennage | 8 lb (3.63 kg) | V<sub>C</sub> at sea level | Continued safe flight and landing |
| 14 CFR 33.76 | Engines | Small, medium, large birds and flocks | Take-off and climb conditions | Separate engine ingestion tests |

The airframe criterion is a damage-tolerance criterion: the structure may be damaged, provided the aeroplane can complete the flight. This distinction is central to the interpretation in Section 6.2. Engine requirements are separate and are not assessed here.

## 3. Data

### 3.1 Sources

* **FAA National Wildlife Strike Database**, TidyTuesday extract of 23 July 2019: 56,978 strikes reported by American, Delta, Southwest and United Airlines, 1990–2018. All aircraft are jet transports certified under Part 25. Fields used: species name and code, damage category, indicated airspeed, height above ground level, phase of flight, date.
* **EltonTraits 1.0** (Wilman et al., 2014): species-average body mass for 10,009 bird species.

### 3.2 Data quality

| Field | Missing |
| --- | --- |
| Species (recorded as "Unknown bird …") | 61.8% |
| Indicated airspeed | 52.7% |
| Height above ground | 31.7% |
| Phase of flight | 20.1% |
| Damage category | 7.6% |
| Repair cost | 98.9% |

Phase of flight is recorded in 24 spellings for 12 phases; these were normalised. Damage is coded N (none), M (minor), M? (damaged, severity unknown) and S (substantial). In the main analysis M, M? and S count as *damaged*, S as *substantially damaged*, and a missing code remains missing. A recorded speed of 0 kt was treated as missing. Records of mammals and bats (1,102; FAA species codes beginning with a digit, plus "Unknown bird or bat") were excluded.

### 3.3 Linking species to body mass

FAA common names were matched to EltonTraits English names after case normalisation and harmonisation of spelling (gray → grey, *golden-plover* → *golden plover*). Twenty-eight species whose names differ between the two taxonomies (e.g. *European starling* = *Common Starling*, *Sturnus vulgaris*; *Bank swallow* = *Sand Martin*) were matched by scientific name through a documented lookup table (`data/species_map.csv`). Group-level names ("Gulls", "Hawks") and unidentified birds receive no mass in the main analysis.

### 3.4 Analysable sample

| Filter | Strikes | Share |
| --- | --- | --- |
| All records | 56,978 | 100% |
| Birds | 55,876 | 98.1% |
| … identified to species | 15,905 | 27.9% |
| … with known speed | 5,684 | 10.0% |
| … with known damage category | **5,505** | **9.7%** |

![Sample-selection funnel](figures/05_usable_rows.png)

## 4. Methods

### 4.1 True airspeed

The recorded speed is indicated airspeed (IAS), which reflects dynamic pressure ½ρv². True airspeed (TAS) follows from the density ratio σ of the International Standard Atmosphere (troposphere):

> σ(h) = (1 − 2.25577 × 10⁻⁵ h)<sup>4.2559</sup>, h in metres  
> TAS = IAS / √σ

Missing height was set to 0 ft; most such records are on or near the runway. At 10,000 ft TAS exceeds IAS by 16% and kinetic energy by 35% (Figure 7). Height is above ground level, which underestimates density altitude at elevated airports (Section 7).

### 4.2 Impact energy

> E = ½ m v<sub>TAS</sub>²

with m the species-average mass (kg) and v in m/s (1 kt = 0.514444 m/s), reported in kJ. The aircraft speed is used as the impact speed; bird velocity is neglected.

### 4.3 Certification energies

With an assumed V<sub>C</sub> = 340 kt, close to the maximum operating speed of B737 and A320 family aircraft:

> E<sub>4 lb</sub> = ½ × 1.814 × (340 × 0.514444)² = 27.8 kJ  
> E<sub>8 lb</sub> = 55.5 kJ

The alternative 25.571(e) case (0.85 V<sub>C</sub> at 8,000 ft) gives 25.5 kJ, so the sea-level case is the more demanding and is used throughout. V<sub>C</sub> varies by type and is varied from 300 to 360 kt in Section 5.6.

### 4.4 Damage model

The probability of damage is modelled with a logistic regression on a single covariate:

> P(damage | E) = 1 / (1 + exp[−(a + b · log₁₀ E)])

The logarithm reflects the five orders of magnitude spanned by impact energy. The model has two parameters; the energy at which damage probability equals p is E<sub>p</sub> = 10<sup>(logit p − a)/b</sup>, and exp(b) is the multiplicative change in the odds of damage for a ten-fold increase in energy. The model is fitted without regularisation by maximum likelihood. It is evaluated by calibration (mean predicted vs observed damage rate in each energy band) and by five-fold cross-validated AUC. The same model is fitted for substantial damage.

An extended model (Model B) adds indicators for phase of flight (climb, landing roll, take-off run; approach as reference) and for height above 500 ft, fitted to the 5,383 analysable strikes in these four phases with known height. Its purpose is to test whether phase and height carry risk beyond their effect on energy.

### 4.5 Sensitivity analysis

The headline results were recomputed under: V<sub>C</sub> of 300, 320 and 360 kt; energy from IAS instead of TAS; M? coded as undamaged; group-level names assigned the strike-weighted median mass of identified members of the group; and all masses increased by 30% to represent above-average individuals.

### 4.6 Reproducibility

All results are generated by `scripts/run_all.sh` from the public source files. Physics functions are covered by unit tests against hand-computed values (e.g. E<sub>4 lb</sub> at 340 kt = 27.8 kJ; TAS = IAS at sea level).

## 5. Results

### 5.1 Energy distribution (RQ1)

The median impact energy is **0.26 kJ** (median mass 0.115 kg, median IAS 138 kt). The 90th, 99th and 99.9th percentiles are 4.0, 20.1 and 35.7 kJ. Eighteen strikes (0.33%) exceeded the 4-lb certification energy and one (a tundra swan, 59.0 kJ, climb, 2018) exceeded the 8-lb energy.

![Energy distribution with certification energies](figures/06_energy_distribution.png)

### 5.2 Damage as a function of energy (RQ2)

| Energy band (kJ) | Strikes | Damaged | Substantially damaged |
| --- | --- | --- | --- |
| < 0.1 | 1,441 | 1.1% | 0.1% |
| 0.1–1 | 2,612 | 5.7% | 2.1% |
| 1–5 | 998 | 28.1% | 9.1% |
| 5–15 | 357 | 54.3% | 17.1% |
| 15–27.8 | 79 | 73.4% | 34.2% |
| 27.8–55.5 | 17 | 82.4% | 41.2% |
| > 55.5 | 1 | 100% | 0% |

| Model | a | b | odds × per 10× E | E<sub>10%</sub> | E<sub>50%</sub> | P at E<sub>4 lb</sub> | P at E<sub>8 lb</sub> |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Any damage | −1.745 | 2.191 | 8.9 | 0.62 kJ | **6.26 kJ** | **0.80** | 0.89 |
| Substantial damage | −3.062 | 1.829 | 6.2 | 2.97 kJ | 47.2 kJ | 0.40 | 0.53 |

The fitted curve agrees with the observed band rates to within 1.7 percentage points in all bands with at least 50 strikes, and the cross-validated AUC is 0.86.

![Damage probability vs impact energy](figures/09_damage_curve.png)

### 5.3 Exceedance of the certification energy (RQ3)

| Population | Above 4-lb energy | Above 8-lb energy |
| --- | --- | --- |
| All analysable strikes (n = 5,505) | 0.33% | 0.02% |
| Damaging strikes (n = 711) | **2.1%** | 0.1% |
| Substantially damaging strikes (n = 243) | 2.9% | 0% |

### 5.4 Phase of flight and height (RQ4)

| Phase | Strikes | Damaged | Substantial | Median E |
| --- | --- | --- | --- | --- |
| Climb | 887 | 21.3% | 9.9% | 0.40 kJ |
| Approach | 2,351 | 13.7% | 2.8% | 0.27 kJ |
| Take-off run | 1,056 | 13.0% | 7.7% | 0.23 kJ |
| Landing roll | 1,139 | 4.1% | 0.5% | 0.17 kJ |

| Height AGL | Strikes | Damaged |
| --- | --- | --- |
| 0 ft | 2,207 | 8.4% |
| 1–100 ft | 1,466 | 7.2% |
| 101–500 ft | 660 | 14.5% |
| 501–1,000 ft | 306 | 22.5% |
| 1,001–3,000 ft | 506 | 30.0% |
| > 3,000 ft | 308 | 32.1% |

![Damage rate by phase and height](figures/11_risk_by_phase_height.png)

**Model B** (odds multipliers at equal energy; n = 5,383; cross-validated AUC 0.87):

| Term | Odds multiplier |
| --- | --- |
| log₁₀ E (per ten-fold) | 8.1 |
| Climb (vs approach) | 1.4 |
| Landing roll | 0.75 |
| Take-off run | 2.2 |
| Above 500 ft | 2.1 |

### 5.5 Species

All 18 strikes above the 4-lb energy involved American white pelican (5), tundra swan (4), Canada goose (3), snow goose (2), bald eagle (2), brown pelican (1) and sandhill crane (1); 11 occurred in climb, with a median height of 3,150 ft. Across all damaging strikes the most frequent species were Canada goose (75; 2.81 kg; median 8.9 kJ), red-tailed hawk (66), turkey vulture (49) and rock pigeon (48).

![Species behind damaging strikes](figures/12_top_damaging_species.png)

### 5.6 Sensitivity

| Scenario | n | Damaging > 4-lb | E<sub>50%</sub> | P(damage) at E<sub>4 lb</sub> |
| --- | --- | --- | --- | --- |
| **Main** (V<sub>C</sub> 340 kt, TAS, M? damaged) | 5,505 | **2.1%** | 6.3 kJ | 0.80 |
| V<sub>C</sub> = 300 kt (E<sub>4 lb</sub> 21.6 kJ) | 5,505 | 5.8% | 6.3 kJ | 0.76 |
| V<sub>C</sub> = 320 kt (24.6 kJ) | 5,505 | 4.4% | 6.3 kJ | 0.79 |
| V<sub>C</sub> = 360 kt (31.1 kJ) | 5,505 | 1.4% | 6.3 kJ | 0.82 |
| Energy from IAS | 5,505 | 1.4% | 6.1 kJ | 0.81 |
| M? coded as undamaged | 5,505 | 2.4% | 13.8 kJ | 0.64 |
| Group names assigned group mass | 8,569 | 1.6% | 7.6 kJ | 0.76 |
| All masses +30% | 5,505 | 5.8% | 8.1 kJ | 0.76 |

The share of damaging strikes within the 4-lb envelope remains above 94% in every scenario. The damage threshold is most sensitive to the treatment of the M? category, which doubles E<sub>50%</sub> when coded as undamaged.

![Sensitivity to the assumed design cruising speed](figures/10_vc_sensitivity.png)

### 5.7 Large birds of Vietnam

To illustrate transferability, the same calculation was applied to large species common around airports in Vietnam (sea level, no IAS correction):

| Species | Mass | E at 140 kt (approach) | E at 250 kt (climb < 10,000 ft) |
| --- | --- | --- | --- |
| Painted stork (*Mycteria leucocephala*) | 3.18 kg | 8.2 kJ | 26.3 kJ |
| Grey heron (*Ardea cinerea*) | 1.44 kg | 3.7 kJ | 11.9 kJ |
| Asian openbill (*Anastomus oscitans*) | 1.12 kg | 2.9 kJ | 9.3 kJ |
| Black-crowned night-heron (*Nycticorax nycticorax*) | 0.81 kg | 2.1 kJ | 6.7 kJ |
| Black kite (*Milvus migrans*) | 0.73 kg | 1.9 kJ | 6.1 kJ |
| Cattle egret (*Bubulcus ibis*) | 0.37 kg | 0.9 kJ | 3.0 kJ |

A painted stork struck at 250 kt carries 95% of the 4-lb certification energy.

![Impact energy of large Vietnamese species](figures/13_vietnam_birds.png)

## 6. Discussion

### 6.1 Coverage of the standard

In energy terms, the 4-lb airframe design case envelops about 98% of the damaging single-bird strikes recorded by four major US carriers over 29 years, and more than 94% under any plausible V<sub>C</sub>. The 8-lb empennage case envelops all but one. Raising the airframe requirement would therefore address a small tail of events involving very large birds, at a weight penalty borne on every flight.

### 6.2 Damage is not loss of safety

The model predicts damage in 80% of strikes at the certification energy, and substantial damage in 40%. Read naively, this suggests an inadequate standard. It does not: 25.571(e) is a damage-tolerance requirement, and the certification test is passed by a structure that is dented, punctured or cracked but still able to complete the flight. The FAA damage code, in contrast, records any damage, including minor radome dents and engine ingestion. The relevant question for the standard is therefore not how often strikes cause damage at the design energy, but how often the design energy is exceeded, which is the subject of Section 5.3.

### 6.3 Where residual risk lies

Damage rates are highest in climb and above 500 ft. Model B shows that these effects persist at equal energy, which suggests a change in the struck population (larger, flocking species away from the airfield) and in impact location rather than speed alone. The take-off-run coefficient (×2.2 at equal energy) is consistent with engine ingestion at take-off thrust, where blade speed rather than aircraft speed governs the impact. Every strike above the certification energy involved a bird heavier than about 2.5 kg. These findings point to wildlife management along departure corridors, often beyond the airport perimeter, as the more effective mitigation.

### 6.4 Biases in the strike record

Two biases deserve attention in any use of these data.

*Selective identification.* Strikes with an identified species were damaging in 9.9% of cases, compared with 6.5% for strikes recorded as "Unknown bird" (with a strong size gradient: 35% for "Unknown bird – large", 1.4% for "small"). The analysable sample has a damage rate of 12.9%, against 7.6% across all records. Remains from damaging strikes are more often recovered and identified. The bias inflates damage rates but, because it over-represents damaging strikes, it makes the coverage estimate in Section 5.3 conservative.

*Reporting drift.* Annual reports rose from 651 (1990) to 2,303 (2000) and 4,452 (2018), while the damage rate fell from 12.4% (1990s) to 8.5% (2000s) and 5.3% (2010s). This pattern indicates increasing reporting of minor strikes; report counts should not be interpreted as a trend in hazard.

![Reports and damage rate by year](figures/01_strikes_and_damage_by_year.png)

## 7. Limitations

* **Energy as a proxy.** Certification also depends on impact location, structural geometry, material and bird density; an energy comparison is a first-order screen.
* **Assumed V<sub>C</sub>.** Type-specific values were not used; the 300–360 kt range is examined.
* **Selection.** 9.7% of records are analysable and over-represent damaging strikes.
* **Engine damage.** The damage field combines airframe and engine damage; the extract lacks the part-struck fields of the full database.
* **Single bird.** Flock strikes are not represented; the extract lacks the number of birds struck.
* **Mass.** Species averages are used; individuals may be 30–40% heavier.
* **Height.** Height above ground level is used in place of pressure altitude.
* **Scope.** Four US carriers, 1990–2018; species, airports and reporting practice elsewhere differ.

## 8. Conclusion

Translating strike records into impact energy shows that the 4-lb single-bird airframe standard encompasses about 98% of damaging strikes on US airliners, a result robust to the assumed design speed, the airspeed correction and the treatment of unidentified birds. A two-parameter logistic model describes the energy–damage relationship well and places the 50% damage threshold near 6 kJ, a quarter of the certification energy; frequent damage at the design energy is consistent with a damage-tolerance requirement. The remaining exposure is concentrated in heavy, flocking birds struck during climb above 500 ft, suggesting that habitat and flock management along departure paths offers greater safety benefit than a heavier design bird.

**Future work.** (i) Use the full FAA database (≈170,000 records) to separate airframe from engine strikes and to model flock strikes; (ii) incorporate airport elevation and type-specific V<sub>C</sub>; (iii) apply the framework to strike data from Southeast Asian airports, where large waterbirds such as storks and herons are common.

## Data and code availability

Code, processed result tables and figures: this repository. Raw data are downloaded by `scripts/download_data.py` from the public sources listed below. The interactive application (`app/`) reproduces the main analyses.

## References

1. Federal Aviation Administration. *National Wildlife Strike Database*. Extract via TidyTuesday, 23 July 2019. https://github.com/rfordatascience/tidytuesday/tree/master/data/2019/2019-07-23
2. Wilman, H., Belmaker, J., Simpson, J., de la Rosa, C., Rivadeneira, M. M., & Jetz, W. (2014). EltonTraits 1.0: Species-level foraging attributes of the world's birds and mammals. *Ecology*, 95(7), 2027. https://doi.org/10.6084/m9.figshare.c.3306933
3. Code of Federal Regulations, Title 14, §25.571 (Damage-tolerance and fatigue evaluation of structure) and §25.631 (Bird strike damage). https://www.ecfr.gov
4. Code of Federal Regulations, Title 14, §33.76 (Bird ingestion). https://www.ecfr.gov
5. Masterson, S. (2016). *Bird Strike Requirements for Transport Category Airplanes*. Federal Aviation Administration. https://faa.niar.wichita.edu/Portals/0/FAA%20Bird%20strike%20-%20Cert%20by%20Analysis%20-%20Suzanne%20Masterson.pdf
6. SKYbrary. *Aircraft Certification for Bird Strike Risk*. https://skybrary.aero/articles/aircraft-certification-bird-strike-risk
7. International Organization for Standardization (1975). *ISO 2533: Standard Atmosphere*.
8. National Transportation Safety Board (2010). *Loss of Thrust in Both Engines After Encountering a Flock of Birds and Subsequent Ditching on the Hudson River, US Airways Flight 1549* (NTSB/AAR-10/03).
