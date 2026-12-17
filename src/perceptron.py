import numpy as np

PRIORITAS = ["Rendah", "Sedang", "Tinggi"]


def prediksi(vektor, parameter, data_penting_hilang=False):
    bobot = np.array(parameter["bobot"])
    skor = bobot @ vektor + np.array(parameter["bias"])
    awal = int(np.argmax(skor))
    urut = np.sort(skor)
    margin = float(urut[-1] - urut[-2])
    akhir = awal
    if margin <= parameter["tau"] or data_penting_hilang:
        akhir = min(awal + 1, 2)
    return awal, akhir, skor, margin


def faktor_berpengaruh(vektor, parameter, kelas, jumlah=3):
    bobot = np.array(parameter["bobot"])
    lain = max((k for k in range(3) if k != kelas), key=lambda k: bobot[k] @ vektor)
    sumbangan = (bobot[kelas] - bobot[lain]) * vektor
    indeks = np.argsort(sumbangan)[::-1]
    hasil = []
    for i in indeks:
        if sumbangan[i] > 0 and len(hasil) < jumlah:
            hasil.append((parameter["fitur"][i], float(sumbangan[i])))
    return hasil


def perbarui_bobot(parameter, vektor, label_aktual, prediksi_akhir):
    if label_aktual == prediksi_akhir:
        return False
    bobot_kelas = parameter["konfigurasi"]["bobot_kelas"][label_aktual]
    bobot = np.array(parameter["bobot"], dtype=float)
    bias = np.array(parameter["bias"], dtype=float)
    bobot[label_aktual] += bobot_kelas * vektor
    bias[label_aktual] += bobot_kelas
    bobot[prediksi_akhir] -= bobot_kelas * vektor
    bias[prediksi_akhir] -= bobot_kelas
    parameter["bobot"] = bobot.tolist()
    parameter["bias"] = bias.tolist()
    return True
