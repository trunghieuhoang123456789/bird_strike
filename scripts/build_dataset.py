"""Steps 1, 3 and 4: clean the strikes, attach bird mass, compute true airspeed and energy.

Usage:  python scripts/build_dataset.py      (after scripts/download_data.py)
Writes data/processed/strikes.parquet (one row per strike, nothing dropped).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from birdstrike import config, data, mass, physics  # noqa: E402


def build():
    s = data.clean(data.load_raw())
    s = mass.attach_mass(s, mass.load_elton(), mass.load_species_map())
    s["id_level"] = mass.identification_level(s)
    s["tas_kt"] = physics.ias_to_tas(s.speed_kt, s.height_ft)
    s["E_kJ"] = physics.strike_energy_kj(s.mass_kg, s.speed_kt, s.height_ft)
    s["E_ias_kJ"] = physics.strike_energy_kj(s.mass_kg, s.speed_kt, s.height_ft, use_tas=False)
    return s


if __name__ == "__main__":
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    s = build()
    s.to_parquet(config.STRIKES_CLEAN)
    print(f"{len(s):,} strikes -> {config.STRIKES_CLEAN}")
    print(f"species-level mass for {s.mass_kg.notna().mean():.1%} of rows; usable rows: {len(data.usable(s)):,}")
