import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.title("🏁 Jaktstart - Djurgården")

if "deltagare" not in st.session_state or not st.session_state["deltagare"]:
    st.warning("Inga deltagare har lagts in ännu.")
else:
    oar_dist = {"Skeppsholmen": 1.7, "Långholmen": 3.3, "Reimersholme": 1.4}
    deltagare = st.session_state["deltagare"]

    # Beräkna snittpace och simulerad Djurgårdstid
    for d in deltagare:
        tider_med_dist = [(t, oar_dist[oe]) for oe, t in d["lopptider"].items() if t is not None]

        if tider_med_dist:
            total_tid = sum(t for t, _ in tider_med_dist)
            total_dist = sum(dist for _, dist in tider_med_dist)

            snitt_pace = total_tid / total_dist  # sek/km
            d["snitt_pace"] = snitt_pace
            d["djurgården_tid"] = snitt_pace * 5  # simulera 5 km
        else:
            d["snitt_pace"] = None
            d["djurgården_tid"] = None

    # Långsammaste tid → referens för jaktstart
    max_tid = max(d["djurgården_tid"] for d in deltagare if d["djurgården_tid"])

    for d in deltagare:
        if d["djurgården_tid"]:
            d["jaktstart_offset"] = max_tid - d["djurgården_tid"]
        else:
            d["jaktstart_offset"] = 0

    # Sortera i startordning
    startlista = sorted(deltagare, key=lambda x: x["jaktstart_offset"])

    # Basstarttid
    base_start = datetime.strptime("14:00:00", "%H:%M:%S")

    # Bygg dataframe
    df_start = pd.DataFrame([
        {
            "Namn": d["namn"],
            "Snittpace": (
                f"{int(d['snitt_pace']//60)}:{int(d['snitt_pace']%60):02d} min/km"
                if d["snitt_pace"] else "-"
            ),
            "Starttid": (
                (base_start + timedelta(seconds=d["jaktstart_offset"])).strftime("%H:%M:%S")
                if d["djurgården_tid"] else "-"
            )
        }
        for d in startlista
    ])

    st.subheader("Startlista")
    st.dataframe(df_start, hide_index=True)

    st.markdown("""
    👉 **Förklaring**:  
    - Snittpace beräknas på de öar deltagaren faktiskt har sprungit.  
    - Djurgården (5 km) simuleras från detta snitt.  
    - Långsammaste startar kl 14:00, övriga senare.  
    """)
