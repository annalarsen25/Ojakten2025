import streamlit as st
import pandas as pd
from datetime import datetime, timedelta


st.title("Snittempo")

oar = ["Skeppsholmen", "Långholmen", "Reimersholme"]
oar_dist = {"Skeppsholmen": 3.0, "Långholmen": 3.5, "Reimersholme": 2.8}

if "deltagare" not in st.session_state or not st.session_state["deltagare"]:
    st.warning("Inga deltagare har lagts in ännu.")
else:
    # Bygg dataframe för chart
    rows = []
    for d in st.session_state["deltagare"]:
        for oe in oar:
            if d["lopptider"].get(oe):
                pace = d["lopptider"][oe] / oar_dist[oe]  # sekunder/km
                rows.append({
                    "Namn": d["namn"],
                    "Ö": oe,
                    "Tempo (min/km)": pace / 60  # konvertera till minuter/km
                })

    df = pd.DataFrame(rows)

    # Pivota för line_chart (Ö som index, Namn som kolumner)
    df_pivot = df.pivot(index="Ö", columns="Namn", values="Tempo (min/km)")

    st.line_chart(df_pivot)

    st.markdown("""
    **Förklaring**:  
    - Lägre värde = snabbare tempo.  
    - Varje linje motsvarar en deltagare.  
    """)
