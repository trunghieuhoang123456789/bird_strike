"""Write the small files the Streamlit app reads (app/data/). The app never touches the raw CSV.

Usage:  python scripts/build_app_data.py      (after scripts/build_dataset.py)
"""
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from birdstrike import config, data, mass, model  # noqa: E402

if __name__ == "__main__":
    out = config.APP_DATA_DIR
    out.mkdir(parents=True, exist_ok=True)
    s = pd.read_parquet(config.STRIKES_CLEAN)
    u = data.usable(s)

    cols = ["year", "month", "phase", "height_ft", "height_band", "species", "mass_kg", "speed_kt", "tas_kt",
            "E_kJ", "damaged", "substantial"]
    app = u[cols].copy()
    app["height_band"] = app.height_band.astype(str).replace("nan", "unknown")
    app.to_parquet(out / "strikes_usable.parquet", index=False)

    yearly = (s.groupby("year").agg(strikes=("species", "size"), damage_rate=("damaged", "mean"),
                                    species_known=("mass_kg", lambda x: x.notna().mean()),
                                    speed_known=("speed_kt", lambda x: x.notna().mean())).reset_index())
    yearly.to_csv(out / "yearly.csv", index=False)
    data.funnel(s).to_csv(out / "funnel.csv", index=False)
    shutil.copy(config.RESULTS_DIR / "damage_by_identification.csv", out / "damage_by_identification.csv")

    # Birds for the calculator: the 40 species hit most often + the certification birds + Vietnam's large birds
    common = (u.groupby("species").agg(strikes=("E_kJ", "size"), mass_kg=("mass_kg", "first"))
               .sort_values("strikes", ascending=False).head(40).reset_index())
    common["group"] = "Often hit in the US"
    vn = mass.vietnam_birds(mass.load_elton()).rename(columns={"bird": "species"})[["species", "mass_kg"]]
    vn["group"] = "Large birds of Vietnam"
    certbirds = pd.DataFrame({"species": ["Certification bird: 4 lb", "Certification bird: 8 lb"],
                              "mass_kg": [4 * config.LB_TO_KG, 8 * config.LB_TO_KG], "group": "Standard"})
    birds = pd.concat([certbirds, vn, common[["species", "mass_kg", "group"]]], ignore_index=True)
    birds.to_csv(out / "birds.csv", index=False)

    # The model is just two numbers per outcome: the app computes P = 1 / (1 + exp(-(a + b log10 E))) itself.
    A = model.EnergyCurve("damaged").fit(u)
    S = model.EnergyCurve("substantial").fit(u)
    facts = json.loads((config.RESULTS_DIR / "key_facts.json").read_text())
    meta = {
        "vc_kt": config.VC_KT, "vc_grid": config.VC_GRID,
        "curve": {"damaged": {"a": A.a, "b": A.b}, "substantial": {"a": S.a, "b": S.b}},
        "kt_to_ms": config.KT_TO_MS, "lb_to_kg": config.LB_TO_KG, "ft_to_m": config.FT_TO_M,
        "strikes": len(s), "usable": len(u), "years": [int(s.year.min()), int(s.year.max())],
        "facts": {k: facts[k] for k in ["data", "energy", "certification", "model"]},
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
    print("app data ->", out, sorted(p.name for p in out.iterdir()))
