import streamlit as st
import pandas as pd

st.title("📊 Resultat per ö")

oar_dist = {"Skeppsholmen": 1.7, "Långholmen": 3.3, "Reimersholme": 1.4}

def format_seconds(sec: int) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m:02d}:{s:02d}"

if "deltagare" not in st.session_state or not st.session_state["deltagare"]:
    st.warning("Inga deltagare har lagts in ännu.")
else:
    for oe, dist in oar_dist.items():
        st.subheader(f"🏝️ {oe}")

        rows = []
        for d in st.session_state["deltagare"]:
            if d["lopptider"].get(oe):
                tid = d["lopptider"][oe]
                pace = tid / dist
                rows.append({
                    "Namn": d["namn"],
                    "Totaltid": format_seconds(tid),
                    "Pace (min/km)": f"{int(pace//60)}:{int(pace%60):02d}"
                })

        if rows:
            df = pd.DataFrame(rows)
            df = df.sort_values(by="Totaltid").reset_index(drop=True)
            df.index = df.index + 1  # Placering börjar på 1
            df.index.name = "Placering"
            st.dataframe(df)
        else:
            st.info(f"Inga tider inlagda för {oe}.")
