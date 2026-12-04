"""Builds the three walk-through notebooks in notebooks/.

Run after scripts/build_dataset.py, then execute them:
    python scripts/make_notebooks.py
    python -m nbconvert --to notebook --execute --inplace notebooks/*.ipynb
"""
from pathlib import Path

import nbformat as nbf

OUT = Path(__file__).resolve().parents[1] / "notebooks"
SETUP = """import sys
sys.path.insert(0, "../src")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from birdstrike import config, data, mass, physics, certification as cert, model
pd.options.display.float_format = "{:,.3f}".format
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
s = pd.read_parquet(config.STRIKES_CLEAN)      # built by scripts/build_dataset.py
u = data.usable(s)                              # strikes with mass + speed + damage known"""


def md(text):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text):
    return nbf.v4.new_code_cell(text.strip())


def save(name, cells):
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    OUT.mkdir(exist_ok=True)
    nbf.write(nb, OUT / name)


# ----------------------------------------------------------------------------------------------
save("01_explore.ipynb", [
    md("""# 1. Exploratory analysis of the FAA strike records
**Aim:** describe the structure of the strike records, their coverage and the quality issues that shape the later analysis."""),
    code(SETUP),
    md("## The table\nOne row per strike. Which columns describe the **aircraft**, which the **bird**, which the **outcome**?"),
    code("print(s.shape)\ns.head(3).T"),
    md("## What is missing?\n`species` counts as missing when it says 'Unknown bird...'."),
    code("data.missing_table(s).style.format('{:.1%}')"),
    md("""Speed is missing in about half of the rows and the species in about 6 rows out of 10. The repair cost is
missing in 99%: we cannot answer "how much money do bird strikes cost" with this column."""),
    md("## Inconsistent coding of the phase of flight"),
    code("s_raw = data.load_raw()\ns_raw.phase_of_flt.value_counts().head(20)"),
    code("s.phase.value_counts()   # after .str.strip().str.title()"),
    md("## Damage codes\nN = none, M = minor, M? = damaged but the level is unknown, S = substantial. A missing value is **not** 'no damage'."),
    code("s.damage.value_counts(dropna=False)"),
    md("## Reporting drift over time"),
    code("""yearly = s.groupby('year').agg(strikes=('species', 'size'), damage_rate=('damaged', 'mean'))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.2))
yearly.strikes.plot.bar(ax=ax[0], color='#2b6cb0', title='Strikes reported per year', xlabel='')
ax[0].set_xticks(range(0, len(yearly), 4), yearly.index[::4])
(yearly.damage_rate * 100).plot(ax=ax[1], marker='o', color='#c53030', title='% of strikes with damage')
ax[1].set_ylim(0, None)
plt.show()
yearly.loc[[1990, 2000, 2018]]"""),
    md("""Reports rose about seven-fold while the share with damage fell by more than half. A genuine seven-fold increase in
bird activity would raise damaging strikes as well; the pattern is more consistent with a growing propensity to report
minor, non-damaging strikes. Report counts are therefore not used as a measure of hazard.

## Where and when"""),
    code("""fig, ax = plt.subplots(1, 2, figsize=(10, 3.2))
s.phase.value_counts().head(7).plot.barh(ax=ax[0], color='#2b6cb0', title='Strikes by phase of flight')
ax[0].invert_yaxis()
s.height_band.value_counts().reindex(config.HEIGHT_LABELS).plot.bar(ax=ax[1], color='#2b6cb0', title='Height above ground (ft)')
plt.show()"""),
    code("s[s.bird].species.value_counts().head(15)"),
    md("""### Open questions
1. Strikes peak in late summer and autumn. How much of this is fledgling and migration activity rather than traffic volume?
2. Does the damage rate differ between day and night once the 28% of rows without `time_of_day` are accounted for?
3. `height` is measured above ground level. For high-elevation airports (e.g. Denver, `KDEN`), how large is the error in air density?"""),
])

# ----------------------------------------------------------------------------------------------
save("02_energy.ipynb", [
    md("""# 2. From a species name to an impact energy
Three steps: (1) attach species body mass, (2) convert indicated to **true** airspeed, (3) compute E = ½ m v²."""),
    code(SETUP),
    md("## Body mass\nEltonTraits 1.0 gives a species-average body mass (grams) for 10,009 bird species. Records are matched on the English name."),
    code("e = mass.load_elton()\ne[e.english_key.isin(['canada goose', 'rock pigeon', 'grey heron', 'painted stork'])]"),
    code("print(f\"rows with a species-level mass: {s.mass_kg.notna().mean():.1%}\")\nmass.unmatched(s, 15)"),
    md("""The names that do not match are mostly **groups** ('Gulls', 'Sparrows') or **unknown** birds. A few are real
species with a different name in EltonTraits; those are fixed by hand in `data/species_map.csv`:"""),
    code("pd.read_csv(config.SPECIES_MAP).head(10)"),
    md("## Sample selection"),
    code("data.funnel(s).style.format({'share_of_all': '{:.1%}'})"),
    code("s.dropna(subset=['damaged']).groupby('id_level').damaged.agg(['size', 'mean'])"),
    md("""Strikes with an identified species were damaging **more often** than strikes recorded as 'Unknown bird'. Remains from
damaging strikes are more likely to be collected and sent for identification, so the analysable sample over-represents
damaging strikes. Damage rates estimated on this sample are therefore biased upwards."""),
    md("""## Indicated vs true airspeed
The cockpit airspeed indicator measures the push of the air on a probe, ½ ρ v². Higher up the air is thinner (ρ is
smaller), so the same reading means a **faster** true speed:

$$\\sigma = (1 - 2.25577\\times10^{-5}\\,h)^{4.2559}, \\qquad v_{TAS} = \\frac{v_{IAS}}{\\sqrt{\\sigma}}$$"""),
    code("""for h_ft in [0, 1000, 5000, 10000]:
    print(f"{h_ft:>6} ft: sigma = {physics.density_ratio(h_ft * config.FT_TO_M):.3f}, "
          f"250 kt IAS = {physics.ias_to_tas(250, h_ft):.0f} kt TAS")"""),
    md("## Energy\n$$E = \\tfrac12 m v_{TAS}^2$$ with m in kg and v in m/s (1 knot = 0.5144 m/s), divided by 1,000 for kJ."),
    code("""cols = ['species', 'mass_kg', 'speed_kt', 'height_ft', 'tas_kt', 'E_kJ']
check = u.sample(3, random_state=1)[cols]
check"""),
    md("Hand check of one row (a gram/kilogram error would appear as a factor of 1,000)."),
    code("""row = check.iloc[0]
v = row.tas_kt * config.KT_TO_MS
print(f"1/2 x {row.mass_kg:.3f} kg x ({v:.1f} m/s)^2 / 1000 = {0.5 * row.mass_kg * v**2 / 1000:.3f} kJ")"""),
    code("""bins = np.logspace(-3, 2, 60)
ax = u.E_kJ.clip(lower=1e-3).plot.hist(bins=bins, logx=True, figsize=(8, 3.2), color='#2b6cb0',
                                     title='Impact energy of the usable strikes')
ax.set_xlabel('kJ (log scale)')
plt.show()
u.E_kJ.quantile([.5, .9, .99, .999])"""),
    md("""### Open questions
1. How sensitive is the upper tail of the distribution to the species-average mass assumption?
2. For strikes above 5,000 ft, how much energy does the IAS approximation omit?
3. Group-level names ('Gulls') could be assigned a strike-weighted group mass (`mass.group_masses`). How does that change coverage and conclusions? (See the sensitivity table in notebook 3.)"""),
])

# ----------------------------------------------------------------------------------------------
save("03_certification.ipynb", [
    md("""# 3. Comparison with the certification standard and the damage model
14 CFR 25.571(e): the airframe must survive a **4-lb bird** at **VC** at sea level and still finish the flight safely.
14 CFR 25.631: the tail must survive an **8-lb bird**. VC is different for every aircraft; we **assume** 340 kt."""),
    code(SETUP),
    code("""E4, E8 = cert.cert_energy_kj(4), cert.cert_energy_kj(8)
print(f"4-lb bird at 340 kt: {E4:.1f} kJ   8-lb bird: {E8:.1f} kJ")"""),
    md("## Exceedance of the certification energy"),
    code("cert.damage_by_band(u)"),
    code("""ex = cert.exceedance(u)
print(f"damaging strikes above the 4-lb energy: {ex['damaging_above_4lb']:.1%} of {ex['n_damaging']}")
print(f"damaging strikes above the 8-lb energy: {ex['damaging_above_8lb']:.1%}")
print(f"all strikes above the 4-lb energy:      {ex['all_above_4lb']:.2%}")"""),
    md("""## Damage probability as a function of energy (logistic regression)
The damage rate climbs with energy in an S-shape. A logistic regression draws that S with only **two numbers**:

$$P(\\text{damage}) = \\frac{1}{1 + e^{-(a + b\\,\\log_{10} E)}}$$

log₁₀ E is used because the energies span five orders of magnitude (0.001 to 60 kJ): going from 0.1 to 1 kJ matters
about as much as going from 1 to 10 kJ."""),
    code("""curve = model.EnergyCurve('damaged').fit(u)
heavy = model.EnergyCurve('substantial').fit(u)
print(f"a = {curve.a:.2f}, b = {curve.b:.2f}")
print(f"energy where P(damage) = 10%: {curve.energy_at(.1):.1f} kJ; = 50%: {curve.energy_at(.5):.1f} kJ")
print(f"10x more energy multiplies the odds of damage by {curve.odds_per_tenfold():.1f}")
print(f"P(damage) at the 4-lb energy: {curve.prob([E4])[0]:.0%}; P(substantial): {heavy.prob([E4])[0]:.0%}")"""),
    md("**Calibration.** Predicted versus observed damage rate in each energy band."),
    code("""edges, labels = cert.energy_bands()
model.calibration(u, curve, edges, labels)"""),
    code("""ee = np.logspace(-2, 2, 200)
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(ee, curve.prob(ee) * 100, label='any damage')
ax.plot(ee, heavy.prob(ee) * 100, label='substantial damage')
ax.axvline(E4, ls='--', color='orange'); ax.axvline(E8, ls='--', color='red')
ax.set(xscale='log', xlabel='kJ', ylabel='%', title='Chance of damage vs impact energy'); ax.legend()
plt.show()"""),
    md("""### Interpreting the 80% figure
At the certification energy the curve predicts damage in about **80%** of strikes. This does not imply the standard
is inadequate: 25.571(e) requires that the aeroplane can **complete the flight safely**, not that it remains undamaged."""),
    md("## Is climb riskier only because the energy is higher?\nModel B adds the phase of flight and 'above 500 ft'. Approach is the baseline. An odds multiplier of 2 means twice the odds of damage **at the same energy**."),
    code("_, odds, v, X = model.fit_b(u)\nodds"),
    md("## Where is the risk?"),
    code("u.groupby('phase').agg(n=('damaged', 'size'), damage_rate=('damaged', 'mean'), median_E=('E_kJ', 'median')).query('n >= 100').sort_values('damage_rate', ascending=False)"),
    code("u[u.E_kJ > E4][['year', 'species', 'mass_kg', 'phase', 'height_ft', 'speed_kt', 'E_kJ', 'damage']].sort_values('E_kJ', ascending=False)"),
    md("## Sensitivity analysis"),
    code("pd.read_csv(config.RESULTS_DIR / 'sensitivity.csv')"),
    md("""### Open questions
1. The damage label is the most influential choice: coding 'M?' as undamaged doubles E50. Can the uncertain category be resolved with the full FAA database?
2. `damage` includes engine damage, which is certified separately (14 CFR Part 33). How do the results change when restricted to airframe impacts (windshield, nose, wing, tail)?
3. The standard concerns a **single** bird. How should multi-bird (flock) strikes, such as US Airways 1549 (2009), be represented in an energy framework?"""),
])
print("notebooks ->", OUT)
