import numpy as np
import pandas as pd

from birdstrike import data


def _raw(**over):
    row = dict(incident_date="2018-12-31T00:00:00Z", state="FL", airport_id="KMIA", airport="MIAMI", operator="X",
               atype="B-737", type_eng="D", species_id="J2139", species=" Canada goose ", damage="N", num_engs=2.0,
               incident_month=12, incident_year=2018, time_of_day="Day", time=1200.0, height=0.0, speed=140.0,
               phase_of_flt="Approach", sky=None, precip=None, cost_repairs_infl_adj=np.nan)
    row.update(over)
    return pd.DataFrame([row])


def test_phase_names_are_merged():
    raw = pd.concat([_raw(phase_of_flt=p) for p in ["APPROACH", "Approach", "approach ", "Take-off run"]])
    s = data.clean(raw)
    assert set(s.phase) == {"Approach", "Take-Off Run"}


def test_damage_codes():
    raw = pd.concat([_raw(damage=d) for d in ["N", "M", "M?", "S", np.nan]])
    s = data.clean(raw)
    assert s.damaged.tolist()[:4] == [0, 1, 1, 1]
    assert s.substantial.tolist()[:4] == [0, 0, 0, 1]
    assert np.isnan(s.damaged.iloc[4]) and np.isnan(s.substantial.iloc[4])   # missing is NOT "no damage"


def test_zero_speed_is_unknown():
    assert np.isnan(data.clean(_raw(speed=0.0)).speed_kt.iloc[0])


def test_bats_and_mammals_are_not_birds():
    ids = pd.Series(["J2139", "1C2101", "1F11", "UNKBB", "UNKBM"])
    assert data.is_bird(ids).tolist() == [True, False, False, False, True]


def test_species_names_are_stripped():
    assert data.clean(_raw()).species.iloc[0] == "Canada goose"
