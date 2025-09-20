import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Öjakten 2025", layout="centered")
st.title("Öjakten 2025!")
st.sidebar.success("Menu")

st.markdown("""
Mata in ditt namn och tider (i format minuter:sekunder) för öarna.  
Först ut i jaktstarten är den som har tagit det lugnast runt öarna, och den som hetsat får starta sist. 🦥
""")

# --- Setup ---
oar = ["Skeppsholmen", "Långholmen", "Reimersholme"]
oar_dist = {"Skeppsholmen": 3.0, "Långholmen": 3.5, "Reimersholme": 2.8}

# Initiera session_state
if "deltagare" not in st.session_state:
    st.session_state["deltagare"] = []

# --- Lägg till deltagare ---
st.subheader("Lägg till deltagare")

with st.form("add_runner", clear_on_submit=True):
    namn = st.text_input("Namn")
    vald_oe = st.selectbox("Välj ö", oar)
    lopptid = st.text_input("Tid (mm:ss)")
    submitted = st.form_submit_button("➕ Lägg till")

    if submitted and namn and lopptid:
        def to_seconds(tid):
            m, s = map(int, tid.split(":"))
            return m * 60 + s

        # Hitta eller skapa deltagare
        existing = next((d for d in st.session_state["deltagare"] if d["namn"] == namn), None)
        if not existing:
            existing = {"namn": namn, "lopptider": {oe: None for oe in oar}}
            st.session_state["deltagare"].append(existing)

        existing["lopptider"][vald_oe] = to_seconds(lopptid)

# --- Visa nuvarande deltagare ---
def format_seconds(sec: int) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m:02d}:{s:02d}"

if st.session_state["deltagare"]:
    df = pd.DataFrame([
        {
            "Namn": d["namn"],
            **{oe: (format_seconds(d["lopptider"][oe]) if d["lopptider"][oe] is not None else "-") for oe in oar},
            "Total": (format_seconds(sum(t for t in d["lopptider"].values() if t))
                      if any(d["lopptider"].values()) else "-")
        }
        for d in st.session_state["deltagare"]
    ])
    st.dataframe(df, hide_index=True)

if st.button("Gå till jaktstartslistan"):
    st.switch_page("pages/Jaktstart.py")

# --- Beräkna jaktstart ---
st.markdown("### Jaktstart")
if st.session_state["deltagare"]:
    if st.button("Skapa startlista"):
        deltagare = st.session_state["deltagare"]

        # Beräkna snittfart (sek/km) för varje deltagare
        for d in deltagare:
            total_sec = sum(t for t in d["lopptider"].values() if t)
            total_dist = sum(oar_dist[oe] for oe, t in d["lopptider"].items() if t)
            d["avg_pace"] = total_sec / total_dist if total_dist > 0 else float("inf")

        # Långsammast (högst avg_pace) startar först
        slowest = max(d["avg_pace"] for d in deltagare if d["avg_pace"] < float("inf"))

        for d in deltagare:
            if d["avg_pace"] < float("inf"):  # Bara de som har minst en tid
                d["jaktstart_offset"] = int((slowest - d["avg_pace"]) * 100)  # skalfaktor
            else:
                d["jaktstart_offset"] = None

        startlista = [d for d in deltagare if d["jaktstart_offset"] is not None]
        startlista = sorted(startlista, key=lambda x: x["jaktstart_offset"])

        base_start = datetime.strptime("14:00:00", "%H:%M:%S")

        df_start = pd.DataFrame([
            {
                "Namn": d["namn"],
                "Starttid": (base_start + timedelta(seconds=d["jaktstart_offset"])).strftime("%H:%M:%S"),
                "Snittfart (min/km)": f"{int(d['avg_pace']//60)}:{int(d['avg_pace']%60):02d}"
            }
            for d in startlista
        ])
        st.dataframe(df_start, hide_index=True)
