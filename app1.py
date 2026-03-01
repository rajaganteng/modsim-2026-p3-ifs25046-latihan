import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

# =============================
# 🎨 ADVANCED UI & THEME CONFIG
# =============================
st.set_page_config(
    page_title="Simulasi Piket IT Del v3.0",
    layout="wide",
    page_icon="⚡"
)

# Custom CSS untuk Background Gradient dan Efek Kaca (Glassmorphism)
st.markdown("""
<style>
    /* Background Utama */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        color: white;
    }
    
    /* Card Styling */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 20px;
        transition: transform 0.3s ease;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border-color: #00f5a0;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(0, 0, 0, 0.3);
    }

    /* Teks Header */
    h1, h2, h3 {
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        font-weight: 800;
        letter-spacing: -1px;
    }
    
    /* Custom Button */
    .stButton>button {
        background: linear-gradient(45deg, #00f5a0, #00d9f5);
        color: #000;
        font-weight: bold;
        border: none;
        border-radius: 10px;
        height: 3em;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        box-shadow: 0 0 20px rgba(0, 245, 160, 0.6);
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

# =============================
# ⚙️ SIDEBAR CONFIGURATION
# =============================
with st.sidebar:
    st.image("https://www.del.ac.id/wp-content/uploads/2021/07/Logo-IT-Del-1.png", width=80)
    st.markdown("### 🛠️ Control Panel")
    
    with st.container():
        st.info("Atur parameter tim untuk memulai simulasi efisiensi.")
        meja_count = st.select_slider("Kapasitas Meja", options=[20, 40, 60, 80, 100], value=60)
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            speed = st.selectbox("Speed", ["Slow", "Normal", "Fast"])
        with col_s2:
            seed_val = st.number_input("Seed", value=77)

    st.markdown("---")
    st.markdown("#### 👥 Alokasi SDM")
    t_lauk = st.slider("Tim Lauk", 1, 5, 2)
    t_nasi = st.slider("Tim Nasi", 1, 5, 2)
    t_angkat = st.slider("Tim Angkat", 1, 5, 2)
    
    run_btn = st.button("✨ JALANKAN ANALISIS", use_container_width=True)

# =============================
# 🧠 SIMULATION ENGINE
# =============================
def get_sim_data(n_meja, seed):
    np.random.seed(seed)
    # Log-Normal distribution agar lebih mirip waktu pelayanan nyata (jarang sangat cepat, sering rata-rata, sesekali sangat lambat)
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
# 🖥️ MAIN VIEWPORT
# =============================
st.title("⚡ IT Del Smart-Picket System")
st.markdown("##### *Optimasi Distribusi Konsumsi & Analitik Pelayanan Mahasiswa*")

if run_btn:
    # Progress Animation
    msg = st.empty()
    bar = st.progress(0)
    for i in range(100):
        time.sleep(0.01)
        bar.progress(i + 1)
        msg.write(f"🧬 Menghitung probabilitas pelayanan... {i+1}%")
    msg.empty()
    bar.empty()
    
    df_result = get_sim_data(meja_count, seed_val)
    st.session_state["v3_data"] = df_result

if "v3_data" in st.session_state:
    df = st.session_state["v3_data"]
    avg_total = df["Total"].mean()

    # --- TOP METRICS ---
    c1, c2, c3, c4 = st.columns(4)
    
    # Status Dinamis
    status_color = "🟢 Optimal" if avg_total < 35 else "🟡 Warning" if avg_total < 50 else "🔴 Critical"
    
    c1.metric("Status Sistem", status_color)
    c2.metric("Rata-rata Servis", f"{avg_total:.1f}s")
    c3.metric("Peak Time", f"{df['Total'].max():.1f}s")
    c4.metric("Kapasitas Meja", len(df))

    st.markdown("<br>", unsafe_allow_html=True)

    # --- VISUAL ANALYTICS SECTION ---
    row1_left, row1_right = st.columns([1.2, 0.8])

    with row1_left:
        # Area Chart untuk beban kerja
        fig_area = px.area(df, x="Meja", y=["Lauk", "Nasi", "Angkat"],
                           title="📊 Beban Kerja Kumulatif per Meja",
                           color_discrete_map={"Lauk": "#FF4B4B", "Nasi": "#00F5A0", "Angkat": "#00D9F5"},
                           template="plotly_dark")
        fig_area.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_area, use_container_width=True)

    with row1_right:
        # Donut Chart untuk kontribusi waktu
        pie_data = pd.DataFrame({
            "Proses": ["Lauk", "Nasi", "Angkat"],
            "Waktu": [df["Lauk"].mean(), df["Nasi"].mean(), df["Angkat"].mean()]
        })
        fig_pie = px.pie(pie_data, values="Waktu", names="Proses", hole=0.6,
                         title="⌛ Proporsi Waktu Rata-rata",
                         color_discrete_sequence=["#FF4B4B", "#00F5A0", "#00D9F5"])
        fig_pie.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_pie, use_container_width=True)

    # --- INTERACTIVE HEATMAP ---
    st.markdown("### 🌡️ Heatmap Efisiensi Pelayanan")
    # Mengubah data ke bentuk matrix untuk heatmap sederhana
    heatmap_data = df.set_index("Meja")[["Lauk", "Nasi", "Angkat"]].T
    fig_heat = px.imshow(heatmap_data, 
                         labels=dict(x="Meja", y="Proses", color="Detik"),
                         color_continuous_scale="Viridis",
                         aspect="auto")
    fig_heat.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_heat, use_container_width=True)

    # --- DETAIL DATA & DOWNLOAD ---
    with st.expander("📂 Lihat Data Mentah & Download Report"):
        st.dataframe(df.style.format(precision=2).background_gradient(cmap='Blues', subset=['Total']), 
                     use_container_width=True)
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 Download Hasil Simulasi (.csv)", 
                           data=csv, 
                           file_name="report_piket_del.csv", 
                           mime="text/csv")

else:
    # Tampilan awal saat belum ada data
    st.markdown("""
    <div style="background: rgba(255,255,255,0.05); padding: 50px; border-radius: 20px; text-align: center; border: 1px dashed rgba(255,255,255,0.2);">
        <h2 style="color: rgba(255,255,255,0.5);">Aplikasi Siap Dijalankan</h2>
        <p style="color: rgba(255,255,255,0.3);">Gunakan panel kiri untuk mengatur parameter dan klik tombol Jalankan Analisis</p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.caption("Developed for IT Del Simulation Project 2026 | Built with Streamlit & Plotly")