import numpy as np
import pandas as pd
import pytest

from birdstrike import model


def _toy(n=4000, a=-1.7, b=2.2, seed=0):
    rng = np.random.default_rng(seed)
    E = 10 ** rng.uniform(-2, 2, n)
    p = 1 / (1 + np.exp(-(a + b * np.log10(E))))
    return pd.DataFrame({"E_kJ": E, "damaged": (rng.random(n) < p).astype(int),
                         "phase": rng.choice(model.PHASES_B, n), "height_ft": rng.choice([0, 1000], n)})


def test_curve_recovers_known_numbers():
    c = model.EnergyCurve().fit(_toy())
    assert c.b == pytest.approx(2.2, abs=0.25)
    assert c.energy_at(0.5) == pytest.approx(10 ** (1.7 / 2.2), rel=0.25)


def test_curve_rises_with_energy_and_inverts():
    c = model.EnergyCurve().fit(_toy())
    p = c.prob([0.1, 1, 10])
    assert p[0] < p[1] < p[2]
    assert c.prob([c.energy_at(0.3)])[0] == pytest.approx(0.3, abs=1e-6)


def test_zero_energy_does_not_crash():
    c = model.EnergyCurve().fit(_toy())
    assert np.isfinite(c.prob([0.0])).all()


def test_model_b_has_named_inputs():
    _, table, v, X = model.fit_b(_toy())
    assert table.input.tolist()[0] == "log10_E" and "above_500ft" in table.input.tolist()
    assert "phase_Approach" not in X.columns           # Approach is the baseline
    assert len(v) == len(X)


def test_calibration_on_true_curve_is_close():
    u = _toy(n=20000)
    c = model.EnergyCurve().fit(u)
    cal = model.calibration(u, c, [0, 0.1, 1, 10, np.inf], ["a", "b", "c", "d"])
    assert (cal.predicted - cal.actual).abs().max() < 0.03
