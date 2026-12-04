# Analysis notes and decision log

Decisions that affect the results, why they were made, and how much they matter.
Numbers refer to the main specification unless stated (`results/sensitivity.csv` has the alternatives).

## 1. What counts as damage
* **Decision:** `damaged` = M, M? or S. Missing damage codes are excluded, never treated as "no damage".
* **Why:** M? records state that damage occurred with unknown severity.
* **Impact:** coding M? as undamaged moves the 50% damage energy from 6.3 to 13.8 kJ, the largest effect of any choice. The coverage result (damaging strikes above the 4-lb energy) moves only from 2.1% to 2.4%.

## 2. Indicated vs true airspeed
* **Decision:** convert IAS to TAS with the ISA density ratio at the recorded height.
* **Why:** kinetic energy depends on true speed; IAS understates it by 16% at 10,000 ft (35% in energy).
* **Impact:** 5.5% of analysable strikes gain more than 10% energy; damaging strikes above the 4-lb energy rise from 1.4% (IAS) to 2.1% (TAS).
* **Caveat:** height is above ground, not above sea level; density altitude is understated at high-elevation airports.

## 3. Design cruising speed V<sub>C</sub>
* **Decision:** 340 kt main case, close to V<sub>MO</sub> for B737/A320-family aircraft; 300–360 kt tested.
* **Impact:** damaging strikes above the 4-lb energy range from 1.4% (360 kt) to 5.8% (300 kt).
* The 0.85 V<sub>C</sub> at 8,000 ft alternative in 25.571(e) gives 25.5 kJ < 27.8 kJ, so sea level is used.

## 4. Species matching
* Direct match on lower-case English name after gray → grey and *-plover* → *plover*.
* 28 additional names matched by scientific name (`data/species_map.csv`). Wilson's snipe maps to *Gallinago gallinago* because EltonTraits lumps *G. delicata* with it.
* Group names and unidentified birds have no mass in the main analysis. Assigning group medians adds 3,064 strikes and lowers the exceedance share to 1.6%.

## 5. Sample selection
* 5,505 of 56,978 records (9.7%) have species mass, speed and damage.
* Identified strikes are more often damaging (9.9% vs 6.5% for "Unknown bird"); the analysable sample's damage rate is 12.9% vs 7.6% overall.
* Direction of bias: damage rates are overstated; coverage of the standard is, if anything, understated.

## 6. Reporting drift
* Reports: 651 (1990), 2,303 (2000), 4,452 (2018). Damage rate by decade: 12.4%, 8.5%, 5.3%.
* Interpretation: growth in reporting of minor strikes. Counts are not used as a hazard trend; the energy analysis pools all years.

## 7. Model choice
* A one-covariate logistic regression on log₁₀ E was preferred over more flexible classifiers: it is directly interpretable (two parameters, closed-form threshold energies), is well calibrated (max band error 1.7 pp) and discriminates well (cross-validated AUC 0.86).
* Unregularised fit (`C = 1e6` in scikit-learn) so that coefficients are the maximum-likelihood estimates.
* Model B adds phase and a 500 ft indicator to separate exposure (energy) from context; AUC rises only to 0.87, so energy carries most of the signal.

## 8. Known omissions
* Engine vs airframe damage cannot be separated in this extract.
* Flock strikes cannot be identified in this extract.
* Bird velocity and impact angle are ignored.
* Species-average mass; +30% mass raises exceedance to 5.8%.
