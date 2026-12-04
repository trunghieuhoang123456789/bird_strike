"""Step 1: load and clean the FAA strike records."""
import numpy as np
import pandas as pd

from . import config


def load_raw(path=config.STRIKES_RAW) -> pd.DataFrame:
    return pd.read_csv(path)


def is_bird(species_id: pd.Series) -> pd.Series:
    """FAA species codes that start with a digit are mammals and reptiles (bats, coyotes, deer, turtles).
    'UNKBB' is 'Unknown bird or bat'. Everything else is a bird."""
    sid = species_id.astype(str).str.strip()
    return ~sid.str[0].str.isdigit() & (sid != "UNKBB")


def clean(raw: pd.DataFrame, damage_map: dict = config.DAMAGE_ANY) -> pd.DataFrame:
    """Return one tidy row per strike. Nothing is dropped here: later steps choose which rows they can use."""
    s = raw.copy()
    s["date"] = pd.to_datetime(s.incident_date.str[:10])
    s["year"] = s.incident_year
    s["month"] = s.incident_month
    # 'APPROACH', 'Approach' and 'approach' are the same phase
    s["phase"] = s.phase_of_flt.str.strip().str.title()
    s["species"] = s.species.str.strip()
    s["bird"] = is_bird(s.species_id)
    # Damage: N none, M minor, M? damaged but level unknown, S substantial. Missing stays missing (NOT "no damage").
    s["damaged"] = s.damage.map(damage_map)
    s["substantial"] = (s.damage == "S").astype(float).where(s.damage.notna())
    # A speed of 0 knots cannot be a strike in flight or on the runway roll: treat as unknown.
    s["speed_kt"] = s.speed.where(s.speed > 0)
    s["height_ft"] = s.height
    s["height_band"] = pd.cut(s.height_ft, config.HEIGHT_BANDS_FT, labels=config.HEIGHT_LABELS)
    keep = ["date", "year", "month", "operator", "atype", "num_engs", "airport_id", "airport", "state",
            "species_id", "species", "bird", "damage", "damaged", "substantial", "speed_kt", "height_ft",
            "height_band", "phase", "time_of_day", "sky", "precip", "cost_repairs_infl_adj"]
    return s[keep]


def missing_table(s: pd.DataFrame) -> pd.DataFrame:
    """Share of rows with a missing value, for the columns the project uses."""
    cols = ["species", "damage", "speed_kt", "height_ft", "phase", "time_of_day", "cost_repairs_infl_adj"]
    unknown_species = s.species.str.lower().str.startswith("unknown")
    out = pd.Series({c: s[c].isna().mean() for c in cols})
    out["species"] = unknown_species.mean()        # 'Unknown bird ...' is missing information too
    return out.rename("share_missing").to_frame()


def usable(s: pd.DataFrame) -> pd.DataFrame:
    """Strikes where we know the bird's mass, the speed and the damage: the sample for steps 4-6."""
    return s.dropna(subset=["E_kJ", "damaged"]).copy()


def funnel(s: pd.DataFrame) -> pd.DataFrame:
    """How many rows survive each filter: the sample-selection funnel."""
    steps = [
        ("All strike records", np.ones(len(s), bool)),
        ("... that hit a bird (not a bat or mammal)", s.bird.values),
        ("... with the bird named to species level", (s.bird & s.mass_kg.notna()).values),
        ("... and a known speed", (s.bird & s.mass_kg.notna() & s.speed_kt.notna()).values),
        ("... and a known damage level (usable)", (s.mass_kg.notna() & s.speed_kt.notna() & s.damaged.notna()).values),
    ]
    out = pd.DataFrame([(name, int(mask.sum())) for name, mask in steps], columns=["step", "strikes"])
    out["share_of_all"] = out.strikes / len(s)
    return out
