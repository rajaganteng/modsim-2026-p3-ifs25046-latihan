import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import time

# =============================
# CONFIG STREAMLIT
# =============================
st.set_page_config(
    page_title="Simulasi Piket IT Del",
    layout="wide",
    page_icon="⚡"
)

# =============================
# SIDEBAR
# =============================
st.sidebar.title("Control Panel")

meja_count = st.sidebar.slider("Jumlah Meja", 20, 100, 60)
seed_val = st.sidebar.number_input("Seed", value=77)

t_lauk = st.sidebar.slider("Tim Lauk", 1, 5, 2)
t_nasi = st.sidebar.slider("Tim Nasi", 1, 5, 2)
t_angkat = st.sidebar.slider("Tim Angkat", 1, 5, 2)

run_btn = st.sidebar.button("Jalankan Simulasi")

# =============================
# SIMULATION FUNCTION
# =============================
def get_sim_data(n_meja, seed):
    
    np.random.seed(seed)

    lauk = np.random.lognormal(mean=3.4, sigma=0.2, size=n_meja) / (t_lauk * 0.9)
    nasi = np.random.lognormal(mean=3.2, sigma=0.15, size=n_meja) / (t_nasi * 0.9)
    angkat = np.random.lognormal(mean=3.0, sigma=0.25, size=n_meja) / (t_angkat * 0.9)

    df = pd.DataFrame({
        "Meja": [f"Meja {i+1}" for i in range(n_meja)],
        "Lauk": lauk,
        "Nasi": nasi,
        "Angkat": angkat
    })

    df["Total"] = df["Lauk"] + df["Nasi"] + df["Angkat"]

    return df.round(2)

# =============================
# MAIN PAGE
# =============================
st.title("⚡ Simulasi Sistem Piket IT Del")

if run_btn:

    progress = st.progress(0)

    for i in range(100):
        time.sleep(0.01)
        progress.progress(i + 1)

    df = get_sim_data(meja_count, seed_val)

    st.success("Simulasi selesai")

    st.subheader("Data Simulasi")
    st.dataframe(df)

    # =============================
    # VISUALISASI
    # =============================
    fig = px.area(df,
                  x="Meja",
                  y=["Lauk", "Nasi", "Angkat"],
                  title="Beban Kerja Per Meja")

    st.plotly_chart(fig, use_container_width=True)

    pie_data = pd.DataFrame({
        "Proses": ["Lauk", "Nasi", "Angkat"],
        "Waktu": [df["Lauk"].mean(), df["Nasi"].mean(), df["Angkat"].mean()]
    })

    fig2 = px.pie(pie_data,
                  values="Waktu",
                  names="Proses",
                  title="Proporsi Waktu")

    st.plotly_chart(fig2, use_container_width=True)

else:
    st.info("Klik tombol Jalankan Simulasi di sidebar")
