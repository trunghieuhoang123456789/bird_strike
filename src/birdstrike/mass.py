"""Step 3: attach the body mass of each bird species (EltonTraits 1.0) to the strike records."""
import numpy as np
import pandas as pd

from . import config


def load_elton(path=config.ELTON_CSV) -> pd.DataFrame:
    e = pd.read_csv(path)
    e["english_key"] = e.English.str.lower().str.strip()
    e["scientific"] = e.Genus + " " + e.Species
    e["mass_kg"] = e["BodyMass.Value"] / 1000           # EltonTraits gives grams
    return e[["english_key", "scientific", "English", "Family", "mass_kg"]]


def load_species_map(path=config.SPECIES_MAP) -> pd.DataFrame:
    return pd.read_csv(path)


def name_key(names: pd.Series) -> pd.Series:
    """Make FAA names look like EltonTraits names: lower case, 'gray' -> 'grey', 'golden-plover' -> 'golden plover'."""
    return (names.str.lower().str.strip()
            .str.replace("gray", "grey", regex=False)
            .str.replace("-plover", " plover", regex=False))


def attach_mass(s: pd.DataFrame, elton: pd.DataFrame, species_map: pd.DataFrame) -> pd.DataFrame:
    """Add mass_kg (species level only) and mass_source ('name', 'species_map' or missing)."""
    out = s.copy()
    by_name = elton.groupby("english_key").mass_kg.mean()      # a few English names appear twice: average
    by_sci = elton.groupby("scientific").mass_kg.mean()
    manual = species_map.set_index("faa_name").elton_scientific.map(by_sci)

    from_map = out.species.str.lower().map(manual)              # hand-checked names win
    from_name = name_key(out.species).map(by_name)
    out["mass_kg"] = from_map.fillna(from_name).where(out.bird)
    source = np.where(from_map.notna(), "species_map", np.where(from_name.notna(), "name", ""))
    out["mass_source"] = pd.Series(source, index=out.index).where(out.mass_kg.notna())
    return out


def unmatched(s: pd.DataFrame, k: int = 30) -> pd.DataFrame:
    """The most common bird names that did not get a mass: the to-do list for data/species_map.csv."""
    m = s[s.bird & s.mass_kg.isna()]
    return m.species.value_counts().head(k).rename_axis("species").reset_index(name="strikes")


def identification_level(s: pd.DataFrame) -> pd.Series:
    """species / group ('Gulls') / unknown size class / not a bird."""
    name = s.species.str.lower()
    return pd.Series(np.select(
        [~s.bird, name.str.startswith("unknown bird - "), name.str.startswith("unknown"), s.mass_kg.notna()],
        ["not a bird", "unknown bird, size given", "unknown bird", "species"], default="group of species"),
        index=s.index)


def group_masses(s: pd.DataFrame, patterns: dict = config.GROUP_PATTERNS) -> pd.Series:
    """Median mass of the identified strikes in each group, e.g. 'Gulls' -> median of herring, ring-billed... gulls.
    Weighted by how often each species is hit, so it reflects the birds aircraft actually meet."""
    known = s[s.mass_kg.notna()]
    out = {}
    for group, pattern in patterns.items():
        members = known[known.species.str.lower().str.contains(pattern, regex=True)]
        if len(members):
            out[group] = float(members.mass_kg.median())
    return pd.Series(out, name="group_mass_kg")


def with_group_mass(s: pd.DataFrame) -> pd.Series:
    """mass_kg, plus the group median for rows that only name a group (sensitivity analysis)."""
    return s.mass_kg.fillna(s.species.map(group_masses(s)))


def vietnam_birds(elton: pd.DataFrame, birds: dict = config.VIETNAM_BIRDS) -> pd.DataFrame:
    by_sci = elton.groupby("scientific").mass_kg.mean()
    return pd.DataFrame({"bird": list(birds), "scientific": list(birds.values()),
                         "mass_kg": [by_sci.get(v, np.nan) for v in birds.values()]})
