import streamlit as st
import pandas as pd
from datetime import datetime, timedelta


st.title("Jaktstart")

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