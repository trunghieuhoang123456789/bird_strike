"""Page 3: phase of flight, height and species."""
import plotly.express as px
import streamlit as st

from common import BLUE, load_strikes

st.set_page_config(page_title="Where is the risk?", page_icon="🛫", layout="wide")
st.title("3. Where is the risk?")
st.markdown("Filter the strikes and see which phases of flight, heights and birds cause the most damage.")

u = load_strikes()
PHASES = ["Take-Off Run", "Climb", "En Route", "Descent", "Approach", "Landing Roll"]
HEIGHTS = ["0 (ground)", "1-100", "101-500", "501-1,000", "1,001-3,000", "above 3,000", "unknown"]

c1, c2, c3 = st.columns(3)
phases = c1.multiselect("Phase of flight", PHASES, default=PHASES)
heights = c2.multiselect("Height above ground (ft)", HEIGHTS, default=HEIGHTS)
months = c3.slider("Months", 1, 12, (1, 12))
f = u[u.phase.isin(phases) & u.height_band.isin(heights) & u.month.between(*months)]

if f.empty:
    st.warning("No strikes match these filters.")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Strikes", f"{len(f):,}")
b.metric("With damage", f"{f.damaged.mean() * 100:.1f}%")
c.metric("With substantial damage", f"{f.substantial.mean() * 100:.1f}%")
d.metric("Median energy", f"{f.E_kJ.median():.2f} kJ")

left, right = st.columns(2)
ph = (f.groupby("phase").agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"))
       .query("strikes >= 30").reset_index().sort_values("damage_rate"))
left.plotly_chart(px.bar(ph, x="damage_rate", y="phase", orientation="h", text_auto=".0%", hover_data=["strikes"],
                         color_discrete_sequence=[BLUE], title="Damage rate by phase (30+ strikes)")
                  .update_layout(xaxis_tickformat=".0%", height=330, margin=dict(l=10, r=10, t=40, b=10)),
                  width="stretch")
hb = (f.groupby("height_band").agg(strikes=("damaged", "size"), damage_rate=("damaged", "mean"))
       .reindex(HEIGHTS).dropna().reset_index())
right.plotly_chart(px.bar(hb, x="height_band", y="damage_rate", text_auto=".0%", hover_data=["strikes"],
                          color_discrete_sequence=[BLUE], title="Damage rate by height above ground")
                   .update_layout(yaxis_tickformat=".0%", height=330, margin=dict(l=10, r=10, t=40, b=10),
                                  xaxis_title="ft"), width="stretch")

st.subheader("Birds behind the damaging strikes")
sp = (f[f.damaged == 1].groupby("species")
      .agg(damaging_strikes=("damaged", "size"), mass_kg=("mass_kg", "first"), median_energy_kJ=("E_kJ", "median"),
           substantial=("substantial", "sum"))
      .sort_values("damaging_strikes", ascending=False).head(15).reset_index())
st.dataframe(sp.round(2), hide_index=True, width="stretch")
st.markdown(
    "**What to notice.** Climb has the highest damage rate, and strikes above 500 ft cause damage two to three "
    "times as often as strikes near the ground: the aircraft is faster and the birds up there tend to be large, "
    "flocking species (geese, vultures, hawks). Airports manage birds on and near the airfield, but the "
    "most damaging strikes happen a few kilometres away, during climb."
)
