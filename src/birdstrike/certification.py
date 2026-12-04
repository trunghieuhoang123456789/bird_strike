"""Step 5: compare real strikes with the certification energy (14 CFR 25.571(e) and 25.631)."""
import numpy as np
import pandas as pd

from . import config
from .physics import kinetic_energy_kj


def cert_energy_kj(bird_lb: float, vc_kt: float = config.VC_KT) -> float:
    """Energy of a `bird_lb`-pound bird hit at VC at sea level (where TAS = IAS)."""
    return float(kinetic_energy_kj(bird_lb * config.LB_TO_KG, vc_kt))


def energy_bands(vc_kt: float = config.VC_KT):
    """Band edges and labels: fixed bands, then 'up to the 4-lb energy', '4-lb to 8-lb', 'above 8-lb'."""
    e4, e8 = cert_energy_kj(4, vc_kt), cert_energy_kj(8, vc_kt)
    edges = [*config.ENERGY_BANDS_KJ, e4, e8, np.inf]
    labels = ["<0.1", "0.1-1", "1-5", "5-15", f"15-{e4:.0f}",
              f"{e4:.0f}-{e8:.0f} (above 4-lb)", f">{e8:.0f} (above 8-lb)"]
    return edges, labels


def damage_by_band(u: pd.DataFrame, vc_kt: float = config.VC_KT) -> pd.DataFrame:
    """Share of strikes with any damage / substantial damage in each energy band."""
    edges, labels = energy_bands(vc_kt)
    band = pd.cut(u.E_kJ, edges, labels=labels, right=False)
    return (u.groupby(band, observed=False)
             .agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"),
                  substantial_rate=("substantial", "mean"))
             .rename_axis("energy_kJ").reset_index())


def exceedance(u: pd.DataFrame, vc_kt: float = config.VC_KT, energy_col: str = "E_kJ") -> dict:
    """What share of strikes carry more energy than the certification birds?"""
    e4, e8 = cert_energy_kj(4, vc_kt), cert_energy_kj(8, vc_kt)
    dmg, sub = u[u.damaged == 1], u[u.substantial == 1]
    return {
        "vc_kt": vc_kt, "E4_kJ": round(e4, 2), "E8_kJ": round(e8, 2),
        "all_above_4lb": float((u[energy_col] > e4).mean()),
        "damaging_above_4lb": float((dmg[energy_col] > e4).mean()),
        "damaging_above_8lb": float((dmg[energy_col] > e8).mean()),
        "substantial_above_4lb": float((sub[energy_col] > e4).mean()),
        "n_all": len(u), "n_damaging": len(dmg), "n_substantial": len(sub),
    }
