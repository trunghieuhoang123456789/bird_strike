"""Page 4: reporting over time and missing data."""
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from common import BLUE, GREEN, GREY, RED, load_meta, load_yearly

st.set_page_config(page_title="Can the data fool us?", page_icon="🛫", layout="wide")
st.title("4. Can the data fool us?")
yearly, funnel, by_level = load_yearly()
meta = load_meta()

st.subheader("More strikes, or more reports?")
years = st.slider("Years", int(yearly.year.min()), int(yearly.year.max()), (1990, 2018))
y = yearly[yearly.year.between(*years)]
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_bar(x=y.year, y=y.strikes, name="strikes reported", marker_color=BLUE, opacity=.7)
fig.add_scatter(x=y.year, y=y.damage_rate, name="share with damage", line=dict(color=RED, width=3), secondary_y=True)
fig.update_yaxes(title_text="Strikes reported", secondary_y=False)
fig.update_yaxes(title_text="Share with damage", tickformat=".0%", secondary_y=True, rangemode="tozero")
fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig, width="stretch")
first, last = y.iloc[0], y.iloc[-1]
st.markdown(
    f"Reports rose from **{first.strikes:,.0f}** ({first.year:.0f}) to **{last.strikes:,.0f}** ({last.year:.0f}), "
    f"while the share with damage fell from **{first.damage_rate:.1%}** to **{last.damage_rate:.1%}**. If birds "
    "had really become several times more common, damaging strikes would rise too. More likely, airlines started "
    "reporting the small, harmless strikes they used to skip. So the number of reports cannot tell us whether "
    "birds are becoming more dangerous."
)

st.subheader("Nine rows in ten could not be used")
fig = go.Figure(go.Bar(x=funnel.strikes, y=funnel.step, orientation="h",
                       marker_color=[GREEN] + [GREY] * (len(funnel) - 1),
                       text=[f"{n:,} ({s:.0%})" for n, s in zip(funnel.strikes, funnel.share_of_all)],
                       textposition="outside"))
fig.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10), yaxis_autorange="reversed",
                  xaxis_range=[0, funnel.strikes.max() * 1.25])
st.plotly_chart(fig, width="stretch")

f = meta["facts"]["data"]
lvl = by_level.set_index("id_level").damage_rate
size = f["damage_rate_unknown_size_class"]
st.markdown(
    f"**Is the usable sample fair?** Strikes where the species is known caused damage **{lvl['species']:.1%}** of the "
    f"time; strikes recorded as 'Unknown bird' only **{lvl['unknown bird, size given']:.1%}**. In the 5,505 usable "
    f"rows the damage rate is **{f['damage_rate_usable']:.1%}**, against **{f['damage_rate_all_known']:.1%}** for "
    "all strikes. When an aircraft is damaged, someone collects the remains and a lab identifies the bird; when "
    "nothing happens, nobody looks. So the usable sample over-represents damaging strikes.\n\n"
    f"Among unknown birds, the reporter's size guess matters: large **{size['Unknown bird - large']:.0%}** damaged, "
    f"medium **{size['Unknown bird - medium']:.0%}**, small **{size['Unknown bird - small']:.1%}**."
)
st.dataframe(by_level.rename(columns={"id_level": "how the bird was recorded"}).round(3), hide_index=True)
