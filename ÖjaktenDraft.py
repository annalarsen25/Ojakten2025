import streamlit as st
import pandas as pd

st.set_page_config(page_title="Öjakten 2025", layout="centered")

st.title("Öjakten 2025!")

st.sidebar.success("Menu")

st.markdown("""
Mata in ditt namn och tider (i format minuter:sekunder) för de tre första öarna. Först ut i jaktstarten är den som har tagit det lugnast runt öarna, och den som hetsat får starta sist.🦥  
""")

# --- Inputdel ---
st.subheader("Lägg till deltagare")

if "deltagare" not in st.session_state:
    st.session_state["deltagare"] = []

with st.form("add_runner", clear_on_submit=True):
    namn = st.text_input("Namn")
    lopptid1 = st.text_input("Skeppsholmen (mm:ss)")
    lopptid2 = st.text_input("Långholmen (mm:ss)")
    lopptid3 = st.text_input("Reimersholme(mm:ss)")
    submitted = st.form_submit_button("➕ Lägg till")
    if submitted and namn and lopptid1 and lopptid2 and lopptid3:
        def to_seconds(tid):
            m, s = map(int, tid.split(":"))
            return m * 60 + s
        st.session_state["deltagare"].append({
            "namn": namn,
            "lopptider": [to_seconds(lopptid1), to_seconds(lopptid2), to_seconds(lopptid3)]
        })

# --- Visa nuvarande deltagare ---
from datetime import datetime, timedelta

def format_seconds(sec: int) -> str:
    """Konvertera sekunder till mm:ss-format"""
    m, s = divmod(int(sec), 60)
    return f"{m:02d}:{s:02d}"

if st.session_state["deltagare"]:
    st.subheader("Deltagare")
    df = pd.DataFrame([
        {
            "Namn": d["namn"],
            "Skeppsholmen": format_seconds(d["lopptider"][0]),
            "Långholmen": format_seconds(d["lopptider"][1]),
            "Reimersholme": format_seconds(d["lopptider"][2]),
            "Total": format_seconds(sum(d["lopptider"]))
        }
        for d in st.session_state["deltagare"]
    ])
    st.dataframe(df, hide_index=True)

if st.button("Gå till jaktstartslistan"):
    st.switch_page("pages/Jaktstart.py")


# --- Beräkna jaktstart ---
st.markdown("""
Välkomna till Djurgården lördagen den 15 november! Nedan följer startlistan. 
""")
if st.session_state["deltagare"]:
    st.subheader("Beräkna jaktstart")
    if st.button("Skapa startlista"):
        deltagare = st.session_state["deltagare"]

        for d in deltagare:
            d["total_tid"] = sum(d["lopptider"])

        max_tid = max(d["total_tid"] for d in deltagare)

        for d in deltagare:
            d["jaktstart_offset"] = max_tid - d["total_tid"]

        startlista = sorted(deltagare, key=lambda x: x["jaktstart_offset"])

        st.success("✅ Jaktstartlista skapad!")

        # Start baserad på klockslag 14:00
        base_start = datetime.strptime("14:00:00", "%H:%M:%S")

        df_start = pd.DataFrame([
            {
                "Namn": d["namn"],
                "Starttid": (base_start + timedelta(seconds=d["jaktstart_offset"])).strftime("%H:%M:%S")
            }
            for d in startlista
        ])
        st.dataframe(df_start, hide_index=True)

        st.markdown("""
        **Förklaring**: Långsammaste löparen startar kl 14:00, därefter startar den näst långsammaste osv.
        """)