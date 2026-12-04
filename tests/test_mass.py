import numpy as np
import pandas as pd
import pytest

from birdstrike import config, mass

ELTON = pd.DataFrame({"english_key": ["canada goose", "grey heron", "common starling", "herring gull", "ring-billed gull"],
                      "scientific": ["Branta canadensis", "Ardea cinerea", "Sturnus vulgaris", "Larus argentatus",
                                     "Larus delawarensis"],
                      "English": ["Canada Goose", "Grey Heron", "Common Starling", "Herring Gull", "Ring-billed Gull"],
                      "Family": ["Anatidae", "Ardeidae", "Sturnidae", "Laridae", "Laridae"],
                      "mass_kg": [2.81, 1.44, 0.077, 1.09, 0.52]})
MAP = pd.DataFrame({"faa_name": ["european starling"], "elton_scientific": ["Sturnus vulgaris"], "reason": ["x"]})


def _strikes(names, bird=True):
    return pd.DataFrame({"species": names, "bird": bird})


def test_exact_name_case_and_gray_spelling():
    s = mass.attach_mass(_strikes(["Canada goose", "Gray heron"]), ELTON, MAP)
    assert s.mass_kg.tolist() == pytest.approx([2.81, 1.44])
    assert s.mass_source.tolist() == ["name", "name"]


def test_species_map_is_used():
    s = mass.attach_mass(_strikes(["European starling"]), ELTON, MAP)
    assert s.mass_kg.iloc[0] == pytest.approx(0.077)
    assert s.mass_source.iloc[0] == "species_map"


def test_group_and_unknown_names_get_no_mass():
    s = mass.attach_mass(_strikes(["Gulls", "Unknown bird - medium"]), ELTON, MAP)
    assert s.mass_kg.isna().all() and s.mass_source.isna().all()


def test_group_mass_is_median_of_members():
    s = mass.attach_mass(_strikes(["Herring gull", "Ring-billed gull", "Ring-billed gull", "Gulls"]), ELTON, MAP)
    filled = mass.with_group_mass(s)
    assert filled.iloc[3] == pytest.approx(0.52)


def test_species_map_file_is_valid():
    m = pd.read_csv(config.SPECIES_MAP)
    assert {"faa_name", "elton_scientific", "reason"} <= set(m.columns)
    assert m.faa_name.is_unique and (m.faa_name == m.faa_name.str.lower()).all()


@pytest.mark.skipif(not config.ELTON_CSV.exists(), reason="run scripts/download_data.py first")
def test_every_species_map_and_vietnam_name_exists_in_eltontraits():
    e = mass.load_elton()
    m = pd.read_csv(config.SPECIES_MAP)
    assert m.elton_scientific.isin(e.scientific).all(), m[~m.elton_scientific.isin(e.scientific)]
    vn = mass.vietnam_birds(e)
    assert vn.mass_kg.notna().all()
    assert vn.set_index("scientific").mass_kg["Mycteria leucocephala"] == pytest.approx(3.18)
    assert np.isfinite(vn.mass_kg).all()
