"""Page 2: how many real strikes carry more energy than the certification bird?"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from common import BLUE, ORANGE, RED, cert_energy, load_meta, load_strikes, prob

st.set_page_config(page_title="Is the standard enough?", page_icon="🛫", layout="wide")
st.title("2. Is the certification standard enough?")
st.markdown("VC, the design cruising speed, is different for every aircraft type. Move it and see how the "
            "standard energy, and the share of real strikes above it, change.")

meta, u = load_meta(), load_strikes()
vc = st.select_slider("Design cruising speed VC (knots)", options=list(range(300, 361, 10)), value=meta["vc_kt"])
E4, E8 = cert_energy(4, vc), cert_energy(8, vc)
dmg, sub = u[u.damaged == 1], u[u.substantial == 1]

a, b, c, d = st.columns(4)
a.metric("4-lb standard energy", f"{E4:.1f} kJ", f"8-lb: {E8:.1f} kJ", delta_color="off")
b.metric("All strikes above 4-lb", f"{(u.E_kJ > E4).mean() * 100:.2f}%", f"{(u.E_kJ > E4).sum()} of {len(u):,}",
         delta_color="off")
c.metric("Damaging strikes above 4-lb", f"{(dmg.E_kJ > E4).mean() * 100:.1f}%",
         f"{(dmg.E_kJ > E4).sum()} of {len(dmg):,}", delta_color="off")
d.metric("Substantial damage above 4-lb", f"{(sub.E_kJ > E4).mean() * 100:.1f}%",
         f"{(sub.E_kJ > E4).sum()} of {len(sub):,}", delta_color="off")

bins = np.linspace(-3, 2, 61)
fig = go.Figure()
for label, frame, color in [("no damage", u[u.damaged == 0], "#a0aec0"), ("damage", dmg, BLUE)]:
    fig.add_histogram(x=np.log10(frame.E_kJ.clip(lower=1e-3)), xbins=dict(start=-3, end=2, size=bins[1] - bins[0]),
                      name=label, marker_color=color)
for e, name, color in [(E4, "4-lb standard", ORANGE), (E8, "8-lb standard", RED)]:
    fig.add_vline(x=np.log10(e), line_dash="dash", line_color=color, annotation_text=f"{name}: {e:.0f} kJ")
ticks = [-3, -2, -1, 0, 1, 2]
fig.update_layout(barmode="stack", height=380, margin=dict(l=10, r=10, t=30, b=10), yaxis_title="Strikes",
                  xaxis=dict(title="Impact energy per bird (kJ, log scale)", tickvals=ticks,
                             ticktext=[f"{10 ** t:g}" for t in ticks]), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig, width="stretch")

st.markdown(
    f"**How to read it.** Almost every strike, including almost every damaging strike, sits to the left of the "
    f"orange line. Even at VC = 300 kt (a low, cautious value) more than 94% of damaging strikes stay below the "
    f"4-lb energy.\n\n"
    f"**Careful with the next number.** At the 4-lb energy the damage curve gives a **{prob(E4)[0] * 100:.0f}%** "
    f"chance of some damage and **{prob(E4, 'substantial')[0] * 100:.0f}%** of substantial damage. The rule does not "
    "ask for *no damage*: it asks the aircraft to keep flying and land safely. A dented nose or a cracked "
    "windshield layer can be a 'damaging strike' and still a safe landing."
)

st.subheader("The strikes above the 4-lb standard")
top = u[u.E_kJ > E4].sort_values("E_kJ", ascending=False)
st.dataframe(top[["year", "species", "mass_kg", "phase", "height_ft", "speed_kt", "tas_kt", "E_kJ", "damaged",
                  "substantial"]].round(2), hide_index=True, width="stretch")
st.caption("VC = 340 kt is close to the maximum operating speed of narrow-body jets such as the B737 and A320. "
           "The real VC of each type is in its certification documents.")
