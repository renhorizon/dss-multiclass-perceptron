import json
from pathlib import Path

import streamlit as st

from src.perceptron import PRIORITAS, faktor_berpengaruh, perbarui_bobot, prediksi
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
WARNA = {"Rendah": "#4688bd", "Sedang": "#304b8e", "Tinggi": "#304b8e"}

if "parameter" not in st.session_state:
    st.session_state.parameter = json.loads(Path("model/parameter_model.json").read_text())
    st.session_state.log = []
    st.session_state.terakhir = None
parameter = st.session_state.parameter

st.set_page_config(page_title="DSS Prioritas Kecelakaan", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #eaf7fc; color: #304b8e; }
    .stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp p { color: #304b8e !important; }
    .block-container { padding-top: 2rem; max-width: 1200px; }
    .kartu { background: #ffffff; border: 1px solid #83d7ea; border-radius: 14px;
             padding: 1.25rem 1.5rem; margin-bottom: 1rem; }
    .kartu h3 { margin: 0 0 .5rem 0; font-size: 1rem; color: #4688bd;
                text-transform: uppercase; letter-spacing: .06em; }
    .prioritas { font-size: 2.6rem; font-weight: 700; line-height: 1.1; }
    .kecil { color: #4688bd; font-size: .9rem; }
    div[data-testid="stForm"] { background: #ffffff; border: 1px solid #83d7ea;
                               border-radius: 14px; padding: 1.25rem 1.5rem; }
    
    div[data-testid="stFormSubmitButton"] button {
        background: #4688bd !important; color: #ffffff !important;
        border: none !important; border-radius: 10px !important;
        padding: .8rem 1.5rem !important; font-size: 1.05rem !important;
        font-weight: 700 !important; width: 100%;
        box-shadow: 0 4px 14px rgba(70,136,189,.4);
    }
    div[data-testid="stFormSubmitButton"] button:hover { background: #304b8e !important; }
    div[data-testid="stFormSubmitButton"] button p { color: #ffffff !important; }
    .stApp h1 { color: #304b8e !important; }
    div[data-testid="stMetric"] { background: #d9f1f9; border-radius: 10px; padding: .6rem .9rem; }

    div[data-testid="stNumberInput"] input,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: #ffffff !important; color: #304b8e !important;
        border: 1px solid #83d7ea !important;
    }
    div[data-testid="stSelectbox"] svg { fill: #4688bd !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("DSS Prioritas Penanganan Kecelakaan")
st.caption("Multiclass Perceptron menetapkan prioritas Rendah, Sedang, atau Tinggi dari satu laporan kecelakaan.")

gelap = st.context.theme.type == "dark"
if gelap:
    st.markdown(
        """
        <style>
        .stApp { background: #131b2b; color: #cfeae0; }
        .stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp p { color: #cfeae0 !important; }
        .kartu, div[data-testid="stForm"] { background: #2f4a63; border-color: #5b91a3; }
        .kartu h3, .kecil { color: #cfeae0; }
        div[data-testid="stMetric"] { background: #131b2b; }
        div[data-testid="stNumberInput"] input,
        div[data-testid="stSelectbox"] div[data-baseweb="select"],
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        div[data-testid="stSelectbox"] input {
            background: #131b2b !important; color: #cfeae0 !important;
            border: 1px solid #5b91a3 !important;
        }
        div[data-testid="stFormSubmitButton"] button { background: #5b91a3 !important; color: #131b2b !important; }
        div[data-testid="stFormSubmitButton"] button p { color: #131b2b !important; }
        div[data-testid="stFormSubmitButton"] button:hover { background: #cfeae0 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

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
            korban_belum_diketahui = st.checkbox("Jumlah korban belum diketahui")
            laporan["Number_of_casualties"] = st.number_input(
                "Perkiraan jumlah korban", 1, 30, 1, disabled=korban_belum_diketahui)
        with kolom2:
            for kolom in KATEGORI:
                pilihan = parameter["kategori"][kolom]
                if kolom == "Type_of_collision":
                    pilihan = ["Belum diketahui"] + pilihan
                laporan[kolom] = st.selectbox(LABEL[kolom], pilihan, index=1 if kolom == "Type_of_collision" else 0)
        terkirim = st.form_submit_button("Tetapkan prioritas", use_container_width=True)

with kanan:
    if terkirim:
        vektor = buat_vektor(laporan, parameter)
        belum_diketahui = korban_belum_diketahui or laporan["Type_of_collision"] == "Belum diketahui"
        awal, akhir, skor, margin = prediksi(vektor, parameter, belum_diketahui)
        st.session_state.terakhir = {"vektor": vektor, "akhir": akhir}
        nama = PRIORITAS[akhir]
        st.markdown(
            f"""
            <div class="kartu" style="border-left: 8px solid {WARNA[nama]}">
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


st.divider()
st.subheader("Label aktual dan log keputusan")
st.caption("Simulasi umpan balik flowchart: masukkan label aktual dari hasil penanganan. "
           "Jika tidak sesuai prioritas akhir, bobot model diperbarui dan dicatat di log sesi ini.")
if st.session_state.terakhir is None:
    st.info("Tetapkan prioritas terlebih dahulu, lalu masukkan label aktualnya di sini.")
else:
    kolom_label, kolom_tombol = st.columns([2, 1])
    with kolom_label:
        label_aktual = st.selectbox("Label aktual", PRIORITAS)
    with kolom_tombol:
        st.write("")
        if st.button("Kirim label aktual", use_container_width=True):
            terakhir = st.session_state.terakhir
            aktual = PRIORITAS.index(label_aktual)
            berubah = perbarui_bobot(parameter, terakhir["vektor"], aktual, terakhir["akhir"])
            st.session_state.log.append({
                "prioritas_akhir": PRIORITAS[terakhir["akhir"]],
                "label_aktual": label_aktual,
                "sesuai": "Ya" if aktual == terakhir["akhir"] else "Tidak",
                "bobot_diperbarui": "Ya" if berubah else "Tidak",
            })
            st.session_state.terakhir = None
            st.rerun()
if st.session_state.log:
    st.dataframe(st.session_state.log, use_container_width=True)
