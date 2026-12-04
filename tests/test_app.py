"""Every page must open without an error, and the main controls must move the answer the right way.
Needs the small files in app/data (committed; rebuilt by scripts/build_app_data.py)."""
import json
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app"
PAGES = [APP / "streamlit_app.py", *sorted((APP / "pages").glob("*.py"))]

pytestmark = pytest.mark.skipif(not (APP / "data" / "meta.json").exists(), reason="run scripts/build_app_data.py first")


def _run(path):
    return AppTest.from_file(str(path), default_timeout=60).run()


def _metric(at, label):
    return next(m.value for m in at.metric if m.label == label)


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_page_renders(page):
    at = _run(page)
    assert not at.exception, [e.value for e in at.exception]


def test_calculator_energy_rises_with_speed_and_height():
    at = _run(APP / "pages" / "1_Strike_energy_calculator.py")
    e0 = float(_metric(at, "Impact energy").split()[0])
    at.slider[0].set_value(250).run()
    e1 = float(_metric(at, "Impact energy").split()[0])
    at.slider[1].set_value(8000).run()
    e2 = float(_metric(at, "Impact energy").split()[0])
    assert e0 < e1 < e2


def test_standard_bird_gives_the_certification_energy():
    at = _run(APP / "pages" / "1_Strike_energy_calculator.py")
    at.radio[0].set_value("Standard").run()
    at.slider[0].set_value(340).run()
    assert _metric(at, "Impact energy") == "27.8 kJ"
    assert _metric(at, "Share of the 4-lb standard") == "100%"


def test_higher_vc_means_fewer_strikes_above_standard():
    at = _run(APP / "pages" / "2_Is_the_standard_enough.py")
    at.select_slider[0].set_value(300).run()
    low = float(_metric(at, "Damaging strikes above 4-lb").rstrip("%"))
    at.select_slider[0].set_value(360).run()
    high = float(_metric(at, "Damaging strikes above 4-lb").rstrip("%"))
    assert high < low


def test_app_data_is_consistent():
    meta = json.loads((APP / "data" / "meta.json").read_text())
    u = pd.read_parquet(APP / "data" / "strikes_usable.parquet")
    assert len(u) == meta["usable"] and u.E_kJ.notna().all() and u.damaged.isin([0, 1]).all()
    assert meta["curve"]["damaged"]["b"] > 0
