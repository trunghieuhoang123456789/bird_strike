"""Step 4: the physics. Standard atmosphere, indicated -> true airspeed, kinetic energy.

Every function works on a single number or on a whole pandas column.
"""
import numpy as np

from . import config


def density_ratio(height_m):
    """sigma = rho / rho_sea_level in the International Standard Atmosphere (valid below 11 km).

    sigma = (1 - 2.25577e-5 * h) ** 4.2559, with h in metres.
    At sea level sigma = 1; at 3,000 m sigma is about 0.74 (the air is 26% thinner).
    """
    h = np.asarray(height_m, dtype=float)
    return (1 - 2.25577e-5 * h) ** 4.2559


def ias_to_tas(ias_kt, height_ft):
    """True airspeed (knots) from indicated airspeed (knots) and height (feet).

    The cockpit airspeed indicator measures dynamic pressure 1/2 * rho * v^2.
    High up, the air is thinner, so the same reading means a faster true speed: TAS = IAS / sqrt(sigma).
    Missing height is treated as 0 ft (most of those strikes are on or near the runway).
    """
    h_ft = np.nan_to_num(np.asarray(height_ft, dtype=float), nan=0.0)
    return np.asarray(ias_kt, dtype=float) / np.sqrt(density_ratio(h_ft * config.FT_TO_M))


def kinetic_energy_kj(mass_kg, speed_kt):
    """E = 1/2 m v^2, returned in kilojoules. Mass in kg, speed in knots (converted to m/s here)."""
    v_ms = np.asarray(speed_kt, dtype=float) * config.KT_TO_MS
    return 0.5 * np.asarray(mass_kg, dtype=float) * v_ms ** 2 / 1000


def strike_energy_kj(mass_kg, ias_kt, height_ft, use_tas=True):
    """Energy of one bird hitting the aircraft. use_tas=False reproduces the common simplification (energy from indicated airspeed)."""
    speed = ias_to_tas(ias_kt, height_ft) if use_tas else np.asarray(ias_kt, dtype=float)
    return kinetic_energy_kj(mass_kg, speed)
