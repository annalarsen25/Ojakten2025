import streamlit as st
import pandas as pd

st.title("Tider per ö - Linjediagram")

if "deltagare" not in st.session_state or not st.session_state["deltagare"]:
    st.warning("Inga deltagare inlagda än!")
else:
    oar = ["Skeppsholmen", "Långholmen", "Reimersholme"]

    # Konvertera till dataframe (minuter)
    df = pd.DataFrame([
        {
            "Namn": d["namn"],
            **{oe: (d["lopptider"][oe] / 60 if d["lopptider"][oe] is not None else None) for oe in oar}
        }
        for d in st.session_state["deltagare"]
    ])

    df_long = df.melt(id_vars="Namn", value_vars=oar, var_name="Ö", value_name="Tid (min)")

    st.line_chart(df_long, x="Ö", y="Tid (min)", color="Namn")

