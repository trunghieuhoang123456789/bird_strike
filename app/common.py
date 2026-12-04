"""Shared loaders and helpers for the Streamlit app."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR.parent / "src"))
DATA = APP_DIR / "data"

from birdstrike.physics import ias_to_tas, kinetic_energy_kj  # noqa: E402,F401

BLUE, ORANGE, RED, GREY, GREEN = "#2b6cb0", "#dd6b20", "#c53030", "#a0aec0", "#2f855a"


@st.cache_data
def load_meta():
    return json.loads((DATA / "meta.json").read_text())


@st.cache_data
def load_strikes():
    return pd.read_parquet(DATA / "strikes_usable.parquet")


@st.cache_data
def load_birds():
    return pd.read_csv(DATA / "birds.csv")


@st.cache_data
def load_yearly():
    return pd.read_csv(DATA / "yearly.csv"), pd.read_csv(DATA / "funnel.csv"), \
        pd.read_csv(DATA / "damage_by_identification.csv")


def cert_energy(bird_lb, vc_kt):
    meta = load_meta()
    return float(kinetic_energy_kj(bird_lb * meta["lb_to_kg"], vc_kt))


def prob(energy_kj, outcome="damaged"):
    """The logistic damage curve: two numbers (a, b) fitted in scripts/analyze.py."""
    c = load_meta()["curve"][outcome]
    x = np.log10(np.clip(np.atleast_1d(np.asarray(energy_kj, dtype=float)), 1e-3, None))
    return 1 / (1 + np.exp(-(c["a"] + c["b"] * x)))
