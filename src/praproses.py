import numpy as np

KATEGORI = [
    "Day_of_week", "Area_accident_occured", "Lanes_or_Medians", "Road_allignment",
    "Types_of_Junction", "Road_surface_type", "Road_surface_conditions",
    "Light_conditions", "Weather_conditions", "Type_of_collision", "Type_of_vehicle",
]
NUMERIK = ["Number_of_vehicles_involved", "Number_of_casualties"]


def buat_vektor(laporan, parameter):
    nilai = {}
    jam = laporan["jam"] + laporan["menit"] / 60
    nilai["jam_sin"] = np.sin(2 * np.pi * jam / 24)
    nilai["jam_cos"] = np.cos(2 * np.pi * jam / 24)
    for kolom in NUMERIK:
        x = laporan.get(kolom)
        if x is None:
            x = parameter["median"][kolom]
        nilai[kolom + "_z"] = (x - parameter["rata_rata"][kolom]) / parameter["simpangan_baku"][kolom]
    for kolom in KATEGORI:
        pilihan = laporan.get(kolom) or "Missing"
        if pilihan not in parameter["kategori"][kolom]:
            pilihan = "Other"
        nilai[f"{kolom}={pilihan}"] = 1.0
    return np.array([nilai.get(f, 0.0) for f in parameter["fitur"]])
