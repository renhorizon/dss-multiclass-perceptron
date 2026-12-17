# DSS Prioritas Penanganan Kecelakaan Lalu Lintas

Prototipe Sistem Pendukung Keputusan (DSS) yang menetapkan prioritas penanganan kecelakaan lalu lintas, yaitu Rendah, Sedang, atau Tinggi, menggunakan Multiclass Perceptron.

## Cara kerja

1. Pengguna mengisi laporan kecelakaan: waktu, hari, jenis area, kondisi jalan, cuaca, pencahayaan, jenis tabrakan, jenis kendaraan, serta perkiraan jumlah kendaraan dan korban.
2. Laporan diubah menjadi vektor fitur. Jam diubah menjadi nilai sin dan cos agar pukul 23.59 dan 00.00 berdekatan, jumlah kendaraan dan korban distandardisasi menjadi skor-z, dan fitur kategorikal diubah menjadi kolom one-hot.
3. Multiclass Perceptron menghitung skor ketiga kelas. Setiap kelas memiliki satu vektor bobot dan bias sendiri, lalu kelas dengan skor tertinggi menjadi prediksi awal.
4. Jika selisih dua skor tertinggi (margin) tidak melebihi ambang, prioritas dinaikkan satu tingkat karena model dianggap ragu.
5. Aplikasi menampilkan prioritas akhir, skor ketiga kelas, dan tiga faktor yang paling berpengaruh terhadap keputusan.

Model dilatih dari dataset Road Traffic Severity Classification (12.316 catatan kecelakaan di Addis Ababa, Ethiopia) dengan pembagian data latih, validasi, dan uji per kelompok kejadian. Konfigurasi terpilih adalah 50 epoch, bobot kelas (1; 3; 10), dan ambang margin pada persentil ke-10 margin validasi. Pada data uji, recall prioritas Tinggi rata-rata 0,383 dengan proporsi prioritas Tinggi 17,1%. Dataset mentah tidak disertakan di repo ini, hanya parameter model hasil pelatihan.

## Struktur folder

```text
.
├── app.py                      # antarmuka Streamlit
├── model/
│   └── parameter_model.json    # bobot, bias, kategori, dan parameter standardisasi
├── src/
│   ├── perceptron.py           # prediksi, aturan margin, dan faktor berpengaruh
│   └── praproses.py            # pengubahan laporan menjadi vektor fitur
├── requirements.txt
└── README.md
```

## Instalasi lokal

Prasyarat: Python 3.10 atau lebih baru.

```bash
git clone https://github.com/renhorizon/dss-multiclass-perceptron.git
cd dss-multiclass-perceptron
python -m venv .venv
```

Aktifkan virtual environment:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

Pasang dependensi lalu jalankan aplikasi:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi akan terbuka di browser pada alamat `http://localhost:8501`. Isi formulir laporan kecelakaan, lalu klik tombol **Tetapkan prioritas**.
