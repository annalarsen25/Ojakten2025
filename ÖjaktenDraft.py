import streamlit as st
import pandas as pd

st.set_page_config(page_title="Öjakten 2025", layout="centered")
st.title("Öjakten 2025!")
st.sidebar.success("Navigera i menyn")

st.markdown("""
Mata in ditt namn och tider (i format **mm:ss**) för öarna.  
""")

# Öar och distanser
oar = ["Skeppsholmen", "Långholmen", "Reimersholme"]
oar_dist = {"Skeppsholmen": 1.7, "Långholmen": 3.3, "Reimersholme": 1.4}

# Initiera session_state
if "deltagare" not in st.session_state:
    st.session_state["deltagare"] = []

# --- Lägg till deltagare ---
st.subheader("➕ Lägg till deltagare")

with st.form("add_runner", clear_on_submit=True):
    namn = st.text_input("Namn")
    vald_oe = st.selectbox("Välj ö", oar)
    lopptid = st.text_input("Tid (mm:ss)")
    submitted = st.form_submit_button("Lägg till")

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
            "Total": (
                format_seconds(sum(t for t in d["lopptider"].values() if t is not None))
                if any(d["lopptider"].values()) else "-"
            )
        }
        for d in st.session_state["deltagare"]
    ])
    st.subheader("📋 Deltagartider")
    st.dataframe(df, hide_index=True)
else:
    st.info("Inga deltagare är inlagda ännu.")
