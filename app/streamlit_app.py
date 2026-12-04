"""Home page. Run with:  streamlit run app/streamlit_app.py"""
import streamlit as st

from common import load_meta

st.set_page_config(page_title="Bird Strike Energy", page_icon="🛫", layout="wide")
meta = load_meta()
f = meta["facts"]
c, m = f["certification"], f["model"]["A_damage"]

st.title("🛫 Are aircraft built strong enough for bird strikes?")
st.markdown(
    "US rules say an airliner must keep flying and land safely after hitting a **4-lb (1.8 kg) bird** at its "
    "design cruising speed **VC** (14 CFR 25.571(e)); the tail must survive an **8-lb (3.6 kg) bird** (25.631). "
    "Is that enough for the birds aircraft actually hit?"
)
st.markdown(
    f"This project uses **{meta['strikes']:,} real bird strikes** on the four largest US airlines "
    f"({meta['years'][0]}–{meta['years'][1]}). It adds the body mass of each bird species, converts the "
    "cockpit airspeed to true airspeed, and computes the energy of each impact: **E = ½ m v²**."
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("4-lb bird at VC = 340 kt", f"{c['E4_kJ']:.1f} kJ", "the energy the airframe must survive", delta_color="off")
k2.metric("Typical (median) strike", f"{f['energy']['median_kJ']:.2f} kJ",
          f"99% of strikes below {f['energy']['p99_kJ']:.0f} kJ", delta_color="off")
k3.metric("Damaging strikes above the 4-lb energy", f"{c['damaging_above_4lb']*100:.1f}%",
          f"of {c['n_damaging']:,} strikes that caused damage", delta_color="off")
k4.metric("Energy where half of strikes cause damage", f"{m['E50_kJ']:.1f} kJ",
          "from the logistic damage curve", delta_color="off")
st.caption(f"Based on the {meta['usable']:,} strikes ({f['data']['usable_share']*100:.1f}% of all) where the bird's "
           "species, the speed and the damage are all known. VC = 340 kt is an assumption (see page 2).")

st.info(
    "**Main finding.** About 98% of the strikes that damaged an aircraft carried *less* energy than the 4-lb "
    "certification bird. The standard covers almost every single-bird strike. The remaining risk comes from "
    "heavy birds (geese, pelicans, swans, vultures) hit during climb above 500 ft, which is where airport "
    "wildlife management should focus.\n\n"
    f"**But:** at the certification energy the model gives an {m['P_at_4lb']*100:.0f}% chance of *some* damage. "
    "That does not mean the rule fails: it asks the aircraft to **land safely**, not to come out without a scratch."
)

st.subheader("Pages")
st.markdown(
    "1. **Strike energy calculator** – pick a bird, a speed and a height; compare with the standard.\n"
    "2. **Is the standard enough?** – move VC and see how many real strikes exceed the standard.\n"
    "3. **Where is the risk?** – damage by phase of flight, height and species.\n"
    "4. **Can the data fool us?** – reporting over time, and the 90% of rows we could not use."
)
st.caption("Data: FAA National Wildlife Strike Database (TidyTuesday 2019-07-23 copy); bird mass from "
           "EltonTraits 1.0 (Wilman et al. 2014). Comparing energies is a first-order simplification "
           "of real certification, which also considers where the bird hits and how the structure is built.")
