import json
from pathlib import Path

import streamlit as st

from src.perceptron import PRIORITAS, faktor_berpengaruh, prediksi
from src.praproses import KATEGORI, buat_vektor

LABEL = {
    "Day_of_week": "Hari kejadian",
    "Area_accident_occured": "Jenis area",
    "Lanes_or_Medians": "Lajur atau median",
    "Road_allignment": "Bentuk jalan",
    "Types_of_Junction": "Jenis persimpangan",
    "Road_surface_type": "Jenis permukaan jalan",
    "Road_surface_conditions": "Kondisi permukaan jalan",
    "Light_conditions": "Pencahayaan",
    "Weather_conditions": "Cuaca",
    "Type_of_collision": "Jenis tabrakan",
    "Type_of_vehicle": "Jenis kendaraan",
}
WARNA = {"Rendah": "#1d9e75", "Sedang": "#e8a13a", "Tinggi": "#d64545"}

parameter = json.loads(Path("model/parameter_model.json").read_text())

st.set_page_config(page_title="DSS Prioritas Kecelakaan", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f6f7f9; color: #101828; }
    .stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp p { color: #101828 !important; }
    .block-container { padding-top: 2rem; max-width: 1200px; }
    .kartu { background: #ffffff; border: 1px solid #e4e7ec; border-radius: 14px;
             padding: 1.25rem 1.5rem; margin-bottom: 1rem; }
    .kartu h3 { margin: 0 0 .5rem 0; font-size: 1rem; color: #667085;
                text-transform: uppercase; letter-spacing: .06em; }
    .prioritas { font-size: 2.6rem; font-weight: 700; line-height: 1.1; }
    .kecil { color: #667085; font-size: .9rem; }
    div[data-testid="stForm"] { background: #ffffff; border: 1px solid #e4e7ec;
                               border-radius: 14px; padding: 1.25rem 1.5rem; }
    
    div[data-testid="stFormSubmitButton"] button {
        background: #4f46e5 !important; color: #ffffff !important;
        border: none !important; border-radius: 10px !important;
        padding: .8rem 1.5rem !important; font-size: 1.05rem !important;
        font-weight: 700 !important; width: 100%;
        box-shadow: 0 4px 14px rgba(79,70,229,.35);
    }
    div[data-testid="stFormSubmitButton"] button:hover { background: #4338ca !important; }
    div[data-testid="stFormSubmitButton"] button p { color: #ffffff !important; }
    .stApp h1 { color: #312e81 !important; }
    div[data-testid="stMetric"] { background: #eef2ff; border-radius: 10px; padding: .6rem .9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("DSS Prioritas Penanganan Kecelakaan")
st.caption("Multiclass Perceptron menetapkan prioritas Rendah, Sedang, atau Tinggi dari satu laporan kecelakaan.")

kiri, kanan = st.columns([3, 2], gap="large")

with kiri:
    with st.form("laporan"):
        st.subheader("Laporan kecelakaan")
        kolom1, kolom2 = st.columns(2)
        laporan = {}
        with kolom1:
            laporan["jam"] = st.number_input("Jam kejadian", 0, 23, 17)
            laporan["menit"] = st.number_input("Menit", 0, 59, 0)
            laporan["Number_of_vehicles_involved"] = st.number_input("Perkiraan jumlah kendaraan", 1, 20, 2)
            laporan["Number_of_casualties"] = st.number_input("Perkiraan jumlah korban", 1, 30, 1)
        with kolom2:
            for kolom in KATEGORI:
                laporan[kolom] = st.selectbox(LABEL[kolom], parameter["kategori"][kolom])
        terkirim = st.form_submit_button("Tetapkan prioritas", use_container_width=True)

with kanan:
    if terkirim:
        vektor = buat_vektor(laporan, parameter)
        awal, akhir, skor, margin = prediksi(vektor, parameter)
        nama = PRIORITAS[akhir]
        st.markdown(
            f"""
            <div class="kartu">
              <h3>Prioritas akhir</h3>
              <div class="prioritas" style="color:{WARNA[nama]}">{nama}</div>
              <div class="kecil">Prediksi awal {PRIORITAS[awal]} · margin {margin:.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if akhir != awal:
            st.info("Prioritas dinaikkan satu tingkat karena margin tidak melebihi ambang keraguan model.")
        with st.container(border=True):
            st.markdown("**SKOR KELAS**")
            for i, kelas in enumerate(PRIORITAS):
                st.metric(kelas, f"{skor[i]:.2f}")
        st.markdown("**FAKTOR PALING BERPENGARUH**")
        faktor = faktor_berpengaruh(vektor, parameter, akhir)
        if faktor:
            terbesar = faktor[0][1]
            for nama_faktor, nilai in faktor:
                st.write(nama_faktor)
                st.progress(min(nilai / terbesar, 1.0), text=f"{nilai:.2f}")
        else:
            st.write("Tidak ada faktor positif yang menonjol.")
    else:
        st.markdown(
            """
            <div class="kartu">
              <h3>Hasil</h3>
              <div class="kecil">Isi laporan kecelakaan di sebelah kiri, lalu klik
              <b>Tetapkan prioritas</b>. Prioritas akhir, skor ketiga kelas, dan
              tiga faktor paling berpengaruh akan tampil di sini.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
