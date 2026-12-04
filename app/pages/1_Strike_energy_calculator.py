"""Page 1: how much energy does one strike carry?"""
import plotly.graph_objects as go
import streamlit as st

from common import (
    BLUE,
    ORANGE,
    RED,
    cert_energy,
    ias_to_tas,
    kinetic_energy_kj,
    load_birds,
    load_meta,
    load_strikes,
    prob,
)

st.set_page_config(page_title="Strike energy calculator", page_icon="🛫", layout="wide")
st.title("1. How much energy does a bird strike carry?")
st.markdown("Pick a bird, the speed on the cockpit airspeed indicator and the height. The page converts the "
            "indicated airspeed (IAS) to the true airspeed (TAS), then computes **E = ½ m v²**.")

meta, birds, u = load_meta(), load_birds(), load_strikes()
vc = meta["vc_kt"]

left, right = st.columns([1, 1.3])
with left:
    group = st.radio("Bird list", ["Large birds of Vietnam", "Often hit in the US", "Standard"], horizontal=True)
    options = birds[birds.group == group]
    species = st.selectbox("Bird", options.species)
    m = float(options.set_index("species").mass_kg[species])
    ias = st.slider("Indicated airspeed (knots)", 50, 350, 140, 5,
                    help="Typical: 130-150 kt on approach, 150-170 kt at lift-off, 250 kt in climb below 10,000 ft")
    h = st.slider("Height above ground (ft)", 0, 12000, 0, 100)

tas = float(ias_to_tas(ias, h))
E = float(kinetic_energy_kj(m, tas))
E4, E8 = cert_energy(4, vc), cert_energy(8, vc)

with right:
    a, b, c = st.columns(3)
    a.metric("Bird mass", f"{m:.2f} kg")
    b.metric("True airspeed", f"{tas:.0f} kt", f"+{tas - ias:.0f} kt vs IAS" if tas - ias >= 1 else "same as IAS",
             delta_color="off")
    c.metric("Impact energy", f"{E:.1f} kJ")
    a, b, c = st.columns(3)
    a.metric("Share of the 4-lb standard", f"{E / E4 * 100:.0f}%")
    b.metric("Chance of any damage", f"{prob(E)[0] * 100:.0f}%")
    c.metric("Chance of substantial damage", f"{prob(E, 'substantial')[0] * 100:.0f}%")
    fig = go.Figure(go.Bar(x=[E, E4, E8], y=["This strike", "4-lb bird at VC", "8-lb bird at VC"], orientation="h",
                           marker_color=[BLUE, ORANGE, RED], text=[f"{v:.1f} kJ" for v in (E, E4, E8)],
                           textposition="outside"))
    fig.update_layout(height=220, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="kJ",
                      xaxis_range=[0, max(E, E8) * 1.2])
    st.plotly_chart(fig, width="stretch")

share_below = (u.E_kJ < E).mean()
st.markdown(f"This strike carries more energy than **{share_below * 100:.1f}%** of the {len(u):,} real strikes in the data.")

with st.expander("How is this computed?"):
    st.markdown(
        "1. **Air density.** In the International Standard Atmosphere the density ratio is "
        "σ = (1 − 2.25577×10⁻⁵ h)^4.2559, with h in metres.\n"
        "2. **True airspeed.** The airspeed indicator measures the push of the air, ½ ρ v². Higher up the air is "
        "thinner, so the same reading means a faster true speed: **TAS = IAS / √σ**.\n"
        "3. **Energy.** E = ½ m v², with m in kg and v in m/s (1 knot = 0.5144 m/s), divided by 1,000 for kJ.\n"
        f"4. **Standard.** A 4-lb (1.814 kg) bird at VC = {vc} kt at sea level gives {E4:.1f} kJ.\n"
        "5. **Chance of damage.** A logistic curve fitted on real strikes: P = 1 / (1 + e^−(a + b·log₁₀E)).\n\n"
        f"Here: σ = {(ias / tas) ** 2:.3f}, TAS = {ias} / √{(ias / tas) ** 2:.3f} = {tas:.0f} kt = "
        f"{tas * meta['kt_to_ms']:.1f} m/s, E = ½ × {m:.3f} × {tas * meta['kt_to_ms']:.1f}² / 1000 = {E:.2f} kJ."
    )
st.caption("Bird mass is the species average from EltonTraits 1.0; a real bird can be 30-40% heavier. "
           "The damage chances come from US airliners 1990-2018 and include engine damage.")
