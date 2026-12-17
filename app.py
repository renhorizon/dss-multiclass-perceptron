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

parameter = json.loads(Path("model/parameter_model.json").read_text())

st.set_page_config(page_title="DSS Prioritas Kecelakaan", layout="centered")
st.title("DSS Prioritas Penanganan Kecelakaan Lalu Lintas")
st.write("Multiclass Perceptron menetapkan prioritas Rendah, Sedang, atau Tinggi dari satu laporan kecelakaan.")

with st.form("laporan"):
    kolom1, kolom2 = st.columns(2)
    laporan = {}
    with kolom1:
        laporan["jam"] = st.number_input("Jam kejadian", 0, 23, 17)
        laporan["menit"] = st.number_input("Menit", 0, 59, 0)
        laporan["Number_of_vehicles_involved"] = st.number_input("Perkiraan jumlah kendaraan", 1, 20, 2)
        laporan["Number_of_casualties"] = st.number_input("Perkiraan jumlah korban", 1, 30, 1)
    with kolom2:
        for kolom in KATEGORI:
            pilihan = parameter["kategori"][kolom]
            laporan[kolom] = st.selectbox(LABEL[kolom], pilihan)
    terkirim = st.form_submit_button("Tetapkan prioritas")

if terkirim:
    vektor = buat_vektor(laporan, parameter)
    awal, akhir, skor, margin = prediksi(vektor, parameter)
    st.subheader(f"Prioritas akhir: {PRIORITAS[akhir]}")
    if akhir != awal:
        st.info(f"Prediksi awal {PRIORITAS[awal]} dinaikkan satu tingkat karena margin {margin:.2f} tidak melebihi ambang.")
    st.write("Skor kelas:", {PRIORITAS[i]: round(float(skor[i]), 2) for i in range(3)})
    st.write("Tiga faktor paling berpengaruh:")
    for nama, nilai in faktor_berpengaruh(vektor, parameter, akhir):
        st.write(f"- {nama}: {nilai:.2f}")
