"""Steps 2, 5, 6 and 7: explore, compare with certification, fit the damage curve, check sensitivity.

Usage:  python scripts/analyze.py      (after scripts/build_dataset.py)
Writes results/*.csv, results/key_facts.json and paper/figures/*.png.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from birdstrike import certification as cert  # noqa: E402
from birdstrike import config, data, mass, model, physics  # noqa: E402

for d in [config.RESULTS_DIR, config.FIG_DIR]:
    d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "font.size": 10})
BLUE, ORANGE, GREY, RED, GREEN, PURPLE = "#2b6cb0", "#dd6b20", "#a0aec0", "#c53030", "#2f855a", "#6b46c1"
facts = {}


def save_fig(fig, name):
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / name, bbox_inches="tight")
    plt.close(fig)


def save_table(df, name):
    df.to_csv(config.RESULTS_DIR / name, index=False)
    return df


def r(x, k=4):
    return round(float(x), k)


s = pd.read_parquet(config.STRIKES_CLEAN)
u = data.usable(s)
E4, E8 = cert.cert_energy_kj(4), cert.cert_energy_kj(8)
print(f"{len(s):,} strikes, {len(u):,} usable; cert energy 4 lb = {E4:.1f} kJ, 8 lb = {E8:.1f} kJ")

# ================================================================ data coverage, selection and reporting bias
missing = data.missing_table(s)
save_table(missing.reset_index(names="column"), "missing.csv")
funnel = save_table(data.funnel(s), "funnel.csv")
save_table(mass.unmatched(s), "unmatched_species.csv")
by_level = save_table(s.dropna(subset=["damaged"]).groupby("id_level")
                      .agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"))
                      .reset_index().sort_values("damage_rate", ascending=False), "damage_by_identification.csv")
size_class = (s[s.species.str.startswith("Unknown bird - ")].dropna(subset=["damaged"])
              .groupby("species").damaged.mean())
yearly = (s.groupby("year").agg(strikes=("species", "size"), damage_rate=("damaged", "mean"),
                                speed_known=("speed_kt", lambda x: x.notna().mean()),
                                species_known=("mass_kg", lambda x: x.notna().mean())).reset_index())
save_table(yearly, "yearly.csv")
dk = s.dropna(subset=["damaged"])
decade = dk.groupby(pd.cut(dk.year, [1989, 1999, 2009, 2018], labels=["1990s", "2000s", "2010s"]),
                    observed=True).damaged.mean()
facts["data"] = {
    "strikes": len(s), "years": [int(s.year.min()), int(s.year.max())],
    "operators": sorted(s.operator.unique().tolist()),
    "missing": missing.share_missing.round(4).to_dict(),
    "not_a_bird": int((~s.bird).sum()),
    "species_level_mass_share": r(s.mass_kg.notna().mean()),
    "species_map_rows": int((s.mass_source == "species_map").sum()),
    "usable": len(u), "usable_share": r(len(u) / len(s)),
    "funnel": funnel.set_index("step").strikes.to_dict(),
    "damage_rate_by_identification": by_level.set_index("id_level").damage_rate.round(4).to_dict(),
    "damage_rate_unknown_size_class": size_class.round(4).to_dict(),
    "strikes_1990": int(yearly.set_index("year").strikes[1990]),
    "strikes_2000": int(yearly.set_index("year").strikes[2000]),
    "strikes_2018": int(yearly.set_index("year").strikes[2018]),
    "damage_rate_by_decade": decade.round(4).to_dict(),
    "damage_rate_speed_known": r(dk[dk.speed_kt.notna()].damaged.mean()),
    "damage_rate_speed_missing": r(dk[dk.speed_kt.isna()].damaged.mean()),
    "damage_rate_usable": r(u.damaged.mean()),
    "damage_rate_all_known": r(dk.damaged.mean()),
    "cost_known_share": r(s.cost_repairs_infl_adj.notna().mean()),
}

# Figure 1: reports go up while the damage rate goes down (reporting drift)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
ax[0].bar(yearly.year, yearly.strikes, color=BLUE)
ax[0].set(title="Strikes reported per year", xlabel="Year", ylabel="Strikes")
ax[1].plot(yearly.year, yearly.damage_rate * 100, marker="o", ms=3, color=RED)
ax[1].set(title="Share of strikes that caused damage", xlabel="Year", ylabel="% with damage", ylim=(0, None))
save_fig(fig, "01_strikes_and_damage_by_year.png")

# Figure 2: phase of flight (after fixing upper/lower case)
ph = s.phase.value_counts().head(8)
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.barh(ph.index[::-1], ph.values[::-1], color=BLUE)
ax.set(title="Strikes by phase of flight", xlabel="Strikes")
save_fig(fig, "02_strikes_by_phase.png")

# Figure 3: height above ground
fig, ax = plt.subplots(figsize=(7, 3.2))
hb = s.height_band.value_counts().reindex(config.HEIGHT_LABELS)
ax.bar(hb.index, hb.values, color=BLUE)
ax.set(title="Strikes by height above ground (ft)", ylabel="Strikes")
ax.tick_params(axis="x", rotation=20)
save_fig(fig, "03_strikes_by_height.png")

# Figure 4: species most often hit
top = s[s.bird].species.value_counts().head(15)
fig, ax = plt.subplots(figsize=(7, 4.2))
colors = [GREY if n.lower().startswith("unknown") else BLUE for n in top.index[::-1]]
ax.barh(top.index[::-1], top.values[::-1], color=colors)
ax.set(title="15 most common names in the species column", xlabel="Strikes")
save_fig(fig, "04_top_species.png")

# Figure 5: the sample-selection funnel
fig, ax = plt.subplots(figsize=(8, 3))
ax.barh(funnel.step[::-1], funnel.strikes[::-1], color=[GREEN] + [GREY] * (len(funnel) - 1))
for i, (n, sh) in enumerate(zip(funnel.strikes[::-1], funnel.share_of_all[::-1])):
    ax.text(n, i, f"  {n:,} ({sh:.0%})", va="center", fontsize=9)
ax.set(title="Only about 1 strike in 10 can be used to compute energy", xlabel="Strikes", xlim=(0, len(s) * 1.25))
save_fig(fig, "05_usable_rows.png")

# ================================================================ impact energy (and IAS vs TAS)
pct = u.E_kJ.quantile([.5, .9, .99, .999])
heights = np.array([0, 500, 1000, 3000, 5000, 10000])
tas_ratio = physics.ias_to_tas(250, heights) / 250
facts["energy"] = {
    "median_kJ": r(pct[.5], 3), "p90_kJ": r(pct[.9], 3), "p99_kJ": r(pct[.99], 3), "p999_kJ": r(pct[.999], 3),
    "max_kJ": r(u.E_kJ.max(), 2), "max_species": u.loc[u.E_kJ.idxmax(), "species"],
    "median_mass_kg": r(u.mass_kg.median(), 3), "median_speed_kt": r(u.speed_kt.median(), 1),
    "tas_over_ias_at_heights_ft": dict(zip(map(int, heights), np.round(tas_ratio, 3).tolist())),
    "energy_gain_tas_vs_ias_10000ft": r(tas_ratio[-1] ** 2 - 1, 3),
    "sigma_3000m": r(physics.density_ratio(3000), 3),
    "share_energy_raised_over_10pct_by_tas": r((u.E_kJ / u.E_ias_kJ > 1.10).mean()),
}

fig, ax = plt.subplots(figsize=(8, 3.6))
bins = np.logspace(-3, 2, 60)
ax.hist(u.E_kJ.clip(lower=1e-3), bins=bins, color=BLUE, alpha=.85)
ax.set_xscale("log")
for e, lab, c, side in [(E4, "4-lb bird at VC", ORANGE, "right"), (E8, "8-lb bird at VC", RED, "left")]:
    ax.axvline(e, color=c, lw=2, ls="--")
    ax.text(e * (0.9 if side == "right" else 1.1), ax.get_ylim()[1] * .85, f"{lab}\n{e:.1f} kJ",
            color=c, fontsize=8, ha=side)
ax.set(title=f"Energy of {len(u):,} real bird strikes vs the certification birds",
       xlabel="Impact energy per bird (kJ, log scale)", ylabel="Strikes")
save_fig(fig, "06_energy_distribution.png")

fig, ax = plt.subplots(figsize=(6.5, 3.2))
hh = np.linspace(0, 12000, 100)
ax.plot(hh, (physics.ias_to_tas(250, hh) / 250) ** 2, color=BLUE)
ax.set(title="Energy underestimated if IAS is used instead of TAS", xlabel="Height (ft)",
       ylabel="Energy(TAS) / Energy(IAS)")
save_fig(fig, "07_tas_vs_ias.png")

# ================================================================ comparison with certification (core result)
bands = save_table(cert.damage_by_band(u), "damage_by_energy_band.csv")
ex = cert.exceedance(u)
by_vc = save_table(pd.DataFrame([cert.exceedance(u, vc) for vc in config.VC_GRID]), "exceedance_by_vc.csv")
facts["certification"] = {**{k: (r(v) if isinstance(v, float) else v) for k, v in ex.items()},
                          "E_085VC_8000ft_kJ": r(physics.kinetic_energy_kj(4 * config.LB_TO_KG,
                                                 physics.ias_to_tas(0.85 * config.VC_KT, 8000)), 2),
                          "by_vc": by_vc.set_index("vc_kt")[["E4_kJ", "damaging_above_4lb"]].round(4)
                          .to_dict(orient="index")}

fig, ax = plt.subplots(figsize=(8.5, 3.6))
x = np.arange(len(bands))
ax.bar(x - .2, bands.damage_rate * 100, .4, label="any damage", color=BLUE)
ax.bar(x + .2, bands.substantial_rate * 100, .4, label="substantial damage", color=RED)
ax.set_xticks(x, [f"{b}\n{n:,} strikes" for b, n in zip(bands.energy_kJ, bands.strikes)], fontsize=8)
ax.set(title="The more energy, the more often the aircraft is damaged", xlabel="Impact energy (kJ)",
       ylabel="% of strikes")
ax.legend(frameon=False)
save_fig(fig, "08_damage_by_energy_band.png")

# ================================================================ damage probability model
A = model.EnergyCurve("damaged").fit(u)
S = model.EnergyCurve("substantial").fit(u)
edges, labels = cert.energy_bands()
calib = save_table(model.calibration(u, A, edges, labels), "calibration.csv")
lr_b, odds_b, v_b, X_b = model.fit_b(u)
save_table(odds_b, "model_b_odds.csv")
save_table(pd.DataFrame([
    {"model": "A: damage ~ log10(E)", "outcome": "damaged", "a": A.a, "b": A.b, "E10_kJ": A.energy_at(.1),
     "E50_kJ": A.energy_at(.5), "E90_kJ": A.energy_at(.9), "P_at_4lb": A.prob([E4])[0], "P_at_8lb": A.prob([E8])[0]},
    {"model": "A: substantial ~ log10(E)", "outcome": "substantial", "a": S.a, "b": S.b, "E10_kJ": S.energy_at(.1),
     "E50_kJ": S.energy_at(.5), "E90_kJ": S.energy_at(.9), "P_at_4lb": S.prob([E4])[0], "P_at_8lb": S.prob([E8])[0]},
]), "model_a.csv")
facts["model"] = {
    "A_damage": {"a": r(A.a), "b": r(A.b), "E10_kJ": r(A.energy_at(.1), 2), "E50_kJ": r(A.energy_at(.5), 2),
                 "P_at_4lb": r(A.prob([E4])[0], 3), "P_at_8lb": r(A.prob([E8])[0], 3),
                 "odds_per_tenfold_energy": r(A.odds_per_tenfold(), 2),
                 "cv_auc": r(model.cv_auc(u, A._x(u.E_kJ)), 3)},
    "A_substantial": {"a": r(S.a), "b": r(S.b), "E50_kJ": r(S.energy_at(.5), 2),
                      "P_at_4lb": r(S.prob([E4])[0], 3), "P_at_8lb": r(S.prob([E8])[0], 3)},
    "B": {"n": len(v_b), "cv_auc": r(model.cv_auc(v_b, X_b.values), 3),
          "odds": odds_b.set_index("input").odds_multiplier.round(3).to_dict()},
    "calibration_max_gap": r((calib.predicted - calib.actual).abs()[calib.strikes >= 50].max(), 3),
}

fig, ax = plt.subplots(figsize=(8, 4))
ee = np.logspace(-2, 2, 200)
ax.plot(ee, A.prob(ee) * 100, color=BLUE, lw=2, label="model: any damage")
ax.plot(ee, S.prob(ee) * 100, color=RED, lw=2, label="model: substantial damage")
mid = [np.sqrt(max(lo, 0.01) * hi) if np.isfinite(hi) else lo * 1.5 for lo, hi in zip(edges[:-1], edges[1:])]
ok = bands.strikes >= 15
ax.scatter(np.array(mid)[ok], bands.damage_rate[ok] * 100, color=BLUE, zorder=3, label="actual share (energy band)")
ax.scatter(np.array(mid)[ok], bands.substantial_rate[ok] * 100, color=RED, marker="s", zorder=3)
for e, c in [(E4, ORANGE), (E8, RED)]:
    ax.axvline(e, color=c, ls="--", lw=1.5)
ax.text(E4 * 0.55, 3, "4-lb\nstandard", color=ORANGE, fontsize=8, ha="right")
ax.text(E8 * 1.1, 3, "8-lb\nstandard", color=RED, fontsize=8)
ax.set_xscale("log")
ax.set(title="Chance that a strike damages the aircraft", xlabel="Impact energy (kJ, log scale)",
       ylabel="% of strikes", ylim=(0, 100))
ax.legend(frameon=False, loc="upper left")
save_fig(fig, "09_damage_curve.png")

# ================================================================ sensitivity analysis
def scenario(name, frame, energy_col="E_kJ", vc=config.VC_KT):
    g = frame.dropna(subset=[energy_col, "damaged"]).assign(E_kJ=lambda d: d[energy_col])
    ex_ = cert.exceedance(g, vc)
    cv = model.EnergyCurve().fit(g)
    return {"scenario": name, "usable": len(g), "E4_kJ": ex_["E4_kJ"],
            "damaging_above_4lb": ex_["damaging_above_4lb"], "damaging_above_8lb": ex_["damaging_above_8lb"],
            "E50_kJ": cv.energy_at(.5), "P_damage_at_4lb": cv.prob([ex_["E4_kJ"]])[0]}


strict = s.assign(damaged=s.damage.map(config.DAMAGE_ANY_STRICT))
grp = s.assign(mass_kg=mass.with_group_mass(s))
grp["E_kJ"] = physics.strike_energy_kj(grp.mass_kg, grp.speed_kt, grp.height_ft)
heavy = s.assign(E_kJ=s.E_kJ * 1.3)
sens = save_table(pd.DataFrame([
    scenario(f"Main (VC = {config.VC_KT} kt, TAS, M? = damaged)", s),
    *[scenario(f"VC = {vc} kt", s, vc=vc) for vc in config.VC_GRID if vc != config.VC_KT],
    scenario("Energy from IAS instead of TAS", s, energy_col="E_ias_kJ"),
    scenario("M? counted as no damage", strict),
    scenario("Group names ('Gulls') get the group's median mass", grp),
    scenario("Every bird 30% heavier than its species average", heavy),
]), "sensitivity.csv")
facts["sensitivity"] = sens.round(4).to_dict(orient="records")

fig, ax = plt.subplots(figsize=(6.5, 3.2))
ax.bar([f"{v} kt\n({e:.0f} kJ)" for v, e in zip(by_vc.vc_kt, by_vc.E4_kJ)], by_vc.damaging_above_4lb * 100,
       color=[ORANGE if v == config.VC_KT else GREY for v in by_vc.vc_kt])
ax.set(title="Damaging strikes above the 4-lb standard, by assumed VC", ylabel="% of damaging strikes")
save_fig(fig, "10_vc_sensitivity.png")

# ================================================================ where is the risk? phase, height, species
risk_phase = save_table(u.groupby("phase").agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"),
                                               substantial_rate=("substantial", "mean"), median_E_kJ=("E_kJ", "median"))
                        .query("strikes >= 100").sort_values("damage_rate", ascending=False).reset_index(),
                        "risk_by_phase.csv")
risk_height = save_table(u.groupby("height_band", observed=True)
                         .agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"),
                              median_E_kJ=("E_kJ", "median")).reset_index(), "risk_by_height.csv")
top_damaging = save_table(u[u.damaged == 1].groupby("species")
                          .agg(damaging_strikes=("damaged", "size"), mass_kg=("mass_kg", "first"),
                               median_E_kJ=("E_kJ", "median"), substantial=("substantial", "sum"))
                          .sort_values("damaging_strikes", ascending=False).head(15).reset_index(),
                          "top_damaging_species.csv")
above = u[u.E_kJ > E4]
facts["risk"] = {
    "by_phase": risk_phase.set_index("phase")[["strikes", "damage_rate", "median_E_kJ"]].round(4).to_dict(orient="index"),
    "by_height": risk_height.set_index("height_band")[["strikes", "damage_rate", "median_E_kJ"]]
    .round(4).to_dict(orient="index"),
    "top_damaging_species": top_damaging.head(8).set_index("species")[["damaging_strikes", "mass_kg", "median_E_kJ"]]
    .round(3).to_dict(orient="index"),
    "above_4lb_species": above.species.value_counts().to_dict(),
    "above_4lb_phase": above.phase.value_counts().to_dict(),
    "above_4lb_median_height_ft": float(above.height_ft.median()),
}

fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
ax[0].barh(risk_phase.phase[::-1], risk_phase.damage_rate[::-1] * 100, color=BLUE)
ax[0].set(title="Damage rate by phase of flight", xlabel="% of strikes with damage")
ax[1].bar(risk_height.height_band.astype(str), risk_height.damage_rate * 100, color=BLUE)
ax[1].set(title="Damage rate by height above ground", xlabel="Height (ft)", ylabel="% with damage")
ax[1].tick_params(axis="x", rotation=25)
save_fig(fig, "11_risk_by_phase_height.png")

fig, ax = plt.subplots(figsize=(7.5, 4))
t = top_damaging.head(12)[::-1]
ax.barh(t.species, t.damaging_strikes, color=BLUE)
for i, (n, m, e) in enumerate(zip(t.damaging_strikes, t.mass_kg, t.median_E_kJ)):
    ax.text(n, i, f"  {m:.2f} kg, median {e:.1f} kJ", va="center", fontsize=8)
ax.set(title="Species behind the most damaging strikes", xlabel="Strikes with damage", xlim=(0, t.damaging_strikes.max() * 1.6))
save_fig(fig, "12_top_damaging_species.png")

# ================================================================ Vietnam: large birds near airports
vn = mass.vietnam_birds(mass.load_elton())
for lab, kt in config.VIETNAM_SPEEDS_KT.items():
    vn[f"E_kJ at {lab}"] = physics.kinetic_energy_kj(vn.mass_kg, kt)
    vn[f"P(damage) at {lab}"] = A.prob(vn[f"E_kJ at {lab}"])
save_table(vn.round(3), "vietnam_birds.csv")
facts["vietnam_birds"] = vn.set_index("bird").drop(columns="scientific").round(3).to_dict(orient="index")

fig, ax = plt.subplots(figsize=(8, 3.6))
yy = np.arange(len(vn))
cols = [c for c in vn.columns if c.startswith("E_kJ")]
ax.barh(yy + .2, vn[cols[0]], .4, color=BLUE, label=cols[0].replace("E_kJ at ", ""))
ax.barh(yy - .2, vn[cols[1]], .4, color=ORANGE, label=cols[1].replace("E_kJ at ", ""))
ax.axvline(E4, color=RED, ls="--")
ax.text(E4 * .99, 2.5, "4-lb standard\nat VC ", color=RED, fontsize=8, ha="right", va="center")
ax.set_yticks(yy, [b.split(" (")[0] for b in vn.bird])
ax.invert_yaxis()
ax.set(title="Large birds of Vietnam: impact energy at sea level", xlabel="kJ")
ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(0.92, 0.0))
save_fig(fig, "13_vietnam_birds.png")

(config.RESULTS_DIR / "key_facts.json").write_text(json.dumps(facts, indent=2, default=str))
print(json.dumps({k: facts[k] for k in ["certification", "model"]}, indent=1, default=str))
print("tables ->", config.RESULTS_DIR, "| figures ->", config.FIG_DIR)
