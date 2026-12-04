import numpy as np
import pandas as pd
import pytest

from birdstrike import certification as cert


def _u(energies, damaged, substantial=None):
    return pd.DataFrame({"E_kJ": energies, "damaged": damaged,
                         "substantial": substantial if substantial is not None else [0] * len(energies)})


def test_bands_end_at_cert_energies():
    edges, labels = cert.energy_bands(340)
    assert edges[-3] == pytest.approx(cert.cert_energy_kj(4, 340))
    assert edges[-2] == pytest.approx(cert.cert_energy_kj(8, 340))
    assert np.isinf(edges[-1]) and len(labels) == len(edges) - 1


def test_exceedance_counts():
    u = _u([1, 10, 30, 60], [0, 1, 1, 1], [0, 0, 1, 0])
    ex = cert.exceedance(u, 340)
    assert ex["all_above_4lb"] == pytest.approx(0.5)
    assert ex["damaging_above_4lb"] == pytest.approx(2 / 3)
    assert ex["damaging_above_8lb"] == pytest.approx(1 / 3)
    assert ex["substantial_above_4lb"] == pytest.approx(1.0)


def test_higher_vc_means_fewer_strikes_above():
    u = _u(np.linspace(0, 40, 200), [1] * 200)
    assert cert.exceedance(u, 360)["damaging_above_4lb"] < cert.exceedance(u, 300)["damaging_above_4lb"]


def test_damage_by_band_keeps_every_strike():
    u = _u([0.05, 0.5, 2, 8, 20, 30, 70], [0, 0, 1, 1, 1, 1, 1])
    b = cert.damage_by_band(u)
    assert b.strikes.sum() == 7 and (b.strikes == 1).all()
