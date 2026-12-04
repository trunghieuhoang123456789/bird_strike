"""Physics checks against hand-computed values."""
import numpy as np
import pytest

from birdstrike import config, physics
from birdstrike.certification import cert_energy_kj


def test_density_is_one_at_sea_level():
    assert physics.density_ratio(0) == pytest.approx(1.0)


def test_density_at_3000_m_is_about_074():
    assert physics.density_ratio(3000) == pytest.approx(0.742, abs=0.002)


def test_tas_equals_ias_at_sea_level():
    assert physics.ias_to_tas(250, 0) == pytest.approx(250)


def test_tas_is_higher_than_ias_up_high():
    # 250 kt IAS at 3,000 m is about 290 kt TAS
    assert physics.ias_to_tas(250, 3000 / config.FT_TO_M) == pytest.approx(290, abs=2)


def test_missing_height_counts_as_ground():
    assert physics.ias_to_tas(150, np.nan) == pytest.approx(150)


def test_energy_of_one_kg_at_100_ms():
    # 1/2 * 1 kg * (100 m/s)^2 = 5,000 J = 5 kJ
    assert physics.kinetic_energy_kj(1.0, 100 / config.KT_TO_MS) == pytest.approx(5.0)


def test_energy_grows_with_square_of_speed():
    assert physics.kinetic_energy_kj(1, 200) == pytest.approx(4 * physics.kinetic_energy_kj(1, 100))


def test_four_lb_bird_at_340_kt_is_27_8_kj():
    assert cert_energy_kj(4, 340) == pytest.approx(27.8, abs=0.05)
    assert cert_energy_kj(8, 340) == pytest.approx(55.5, abs=0.05)


def test_sea_level_is_the_harder_certification_case():
    # 0.85 VC at 8,000 ft (25.571(e) alternative) gives less energy than VC at sea level
    alt = physics.kinetic_energy_kj(4 * config.LB_TO_KG, physics.ias_to_tas(0.85 * 340, 8000))
    assert alt == pytest.approx(25.5, abs=0.2)
    assert alt < cert_energy_kj(4, 340)


def test_ias_energy_is_never_higher_than_tas_energy():
    h = np.array([0, 1000, 5000, 10000])
    assert np.all(physics.strike_energy_kj(1, 200, h, use_tas=False) <= physics.strike_energy_kj(1, 200, h))
