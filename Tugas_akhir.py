"""
Study & Lecture Tracker
Sistem Pelacakan Perkuliahan & Evaluasi Penguasaan Materi
Mendukung SDGs 4: Pendidikan Berkualitas (Quality Education)

Fitur:
  1. Manajemen mata kuliah
  2. Pencatatan sesi perkuliahan (kehadiran, topik, durasi belajar mandiri)
  3. Pencatatan evaluasi (kuis/latihan/tugas) per topik
  4. Skor penguasaan materi (bobot lebih besar untuk evaluasi terbaru)
  5. Rekomendasi review berbasis spaced repetition
  6. Dashboard progres & ekspor laporan
  7. Sesi fokus + istirahat (Pomodoro) dengan timer
  8. Penyimpanan data ke JSON dan file TXT yang mudah dibaca

Jalankan: python study_lecture_tracker.py
"""

import json
import os
import sys
import time
from datetime import date, datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # folder file .py ini

DATA_FILE = os.path.join(BASE_DIR, "tracker_data.json")   # dipakai program untuk memuat data
TXT_FILE = os.path.join(BASE_DIR, "tracker_data.txt")     # salinan teks yang mudah dibaca
LOG_FILE = os.path.join(BASE_DIR, "riwayat_output.txt")   # rekaman output setiap pilihan menu
MIN_KEHADIRAN = 75  # persen, batas minimal kehadiran


# ---------------------------------------------------------------------------
# Penyimpanan data
# ---------------------------------------------------------------------------
def muat_data():
    data = {"courses": {}, "sessions": [], "evaluations": [], "breaks": []}
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data.update(json.load(f))
        except (json.JSONDecodeError, OSError):
            print("[!] File data rusak, memulai dengan data kosong.")
    return data


def simpan_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    tulis_txt(data)


def tulis_txt(data):
    """Tulis seluruh data ke file TXT yang mudah dibaca."""
    baris = [
        "STUDY & LECTURE TRACKER - DATA TERSIMPAN",
        f"Diperbarui: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 64,
        "",
        "[MATA KULIAH]",
    ]
    if data["courses"]:
        for kode, c in data["courses"].items():
            baris.append(
                f"  {kode} | {c['nama']} | Dosen: {c['dosen']} | "
                f"{c['sks']} SKS | Target pertemuan: {c['target_pertemuan']}"
            )
    else:
        baris.append("  (kosong)")

    baris += ["", "[SESI PERKULIAHAN]"]
    if data["sessions"]:
        for s in sorted(data["sessions"], key=lambda x: x["tanggal"]):
            hadir = "Hadir" if s["hadir"] else "Tidak hadir"
            baris.append(
                f"  {s['tanggal']} | {s['course']} | {s['topik']} | {hadir} | "
                f"belajar mandiri {s['durasi']} mnt | {s.get('catatan') or '-'}"
            )
    else:
        baris.append("  (kosong)")

    baris += ["", "[EVALUASI]"]
    if data["evaluations"]:
        for e in sorted(data["evaluations"], key=lambda x: x["tanggal"]):
            baris.append(
                f"  {e['tanggal']} | {e['course']} | {e['topik']} | "
                f"{e['jenis']} | skor {e['skor']:.0f}"
            )
    else:
        baris.append("  (kosong)")

    baris += ["", "[SESI FOKUS & ISTIRAHAT]"]
    if data["breaks"]:
        for b in sorted(data["breaks"], key=lambda x: x["tanggal"]):
            baris.append(
                f"  {b['tanggal']} | {b['course']} | fokus {b['fokus']:.0f} mnt | "
                f"istirahat {b['istirahat']:.0f} mnt | {b['siklus']} siklus"
            )
    else:
        baris.append("  (kosong)")

    with open(TXT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")


# ---------------------------------------------------------------------------
# Helper input
# ---------------------------------------------------------------------------
def input_teks(prompt, wajib=True, default=None):
    while True:
        teks = input(prompt).strip()
        if teks:
            return teks
        if default is not None:
            return default
        if not wajib:
            return ""
        print("  Input tidak boleh kosong.")


def input_angka(prompt, minimum, maksimum, default=None):
    while True:
        teks = input(prompt).strip()
        if not teks and default is not None:
            return default
        try:
            nilai = float(teks)
            if minimum <= nilai <= maksimum:
                return nilai
        except ValueError:
            pass
        print(f"  Masukkan angka antara {minimum} dan {maksimum}.")


def input_tanggal(prompt):
    while True:
        teks = input(f"{prompt} (YYYY-MM-DD, Enter = hari ini): ").strip()
        if not teks:
            return date.today().isoformat()
        try:
            return datetime.strptime(teks, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("  Format tanggal salah.")


def pilih_matkul(data):
    if not data["courses"]:
        print("  Belum ada mata kuliah. Tambahkan terlebih dahulu (menu 1).")
        return None
    print("\nDaftar mata kuliah:")
    for kode, c in data["courses"].items():
        print(f"  [{kode}] {c['nama']} ({c['sks']} SKS) - {c['dosen']}")
    while True:
        kode = input("Pilih kode mata kuliah: ").strip().upper()
        if kode in data["courses"]:
            return kode
        print("  Kode tidak ditemukan.")


def garis(char="=", n=64):
    print(char * n)


# ---------------------------------------------------------------------------
# Logika analisis
# ---------------------------------------------------------------------------
def level_penguasaan(skor):
    if skor >= 85:
        return "Menguasai"
    if skor >= 70:
        return "Paham"
    if skor >= 50:
        return "Cukup"
    return "Belum Paham"


def interval_review(skor):
    """Interval hari sebelum materi perlu diulang (spaced repetition)."""
    if skor >= 85:
        return 14
    if skor >= 70:
        return 7
    if skor >= 50:
        return 3
    return 1


def skor_penguasaan(daftar_eval):
    """Rata-rata berbobot: evaluasi terbaru punya bobot lebih besar."""
    if not daftar_eval:
        return 0.0
    urut = sorted(daftar_eval, key=lambda e: e["tanggal"])
    bobot = list(range(1, len(urut) + 1))
    total = sum(e["skor"] * w for e, w in zip(urut, bobot))
    return total / sum(bobot)


def tren(daftar_eval):
    urut = sorted(daftar_eval, key=lambda e: e["tanggal"])
    if len(urut) < 2:
        return "-"
    selisih = urut[-1]["skor"] - urut[-2]["skor"]
    if selisih > 0:
        return f"naik (+{selisih:.0f})"
    if selisih < 0:
        return f"turun ({selisih:.0f})"
    return "stabil"


def ringkasan_topik(data, kode):
    """Kembalikan dict topik -> info penguasaan untuk satu mata kuliah."""
    per_topik = {}
    for e in data["evaluations"]:
        if e["course"] == kode:
            per_topik.setdefault(e["topik"], []).append(e)
    hasil = {}
    for topik, evs in per_topik.items():
        skor = skor_penguasaan(evs)
        terakhir = max(e["tanggal"] for e in evs)
        jatuh_tempo = datetime.strptime(terakhir, "%Y-%m-%d").date() + timedelta(
            days=interval_review(skor)
        )
        hasil[topik] = {
            "skor": skor,
            "level": level_penguasaan(skor),
            "jumlah": len(evs),
            "tren": tren(evs),
            "terakhir": terakhir,
            "jatuh_tempo": jatuh_tempo,
        }
    return hasil


def statistik_matkul(data, kode):
    sesi = [s for s in data["sessions"] if s["course"] == kode]
    hadir = sum(1 for s in sesi if s["hadir"])
    persen_hadir = (hadir / len(sesi) * 100) if sesi else 0.0
    fokus = [b for b in data["breaks"] if b["course"] == kode]
    menit_fokus = sum(b["fokus"] for b in fokus)
    menit_istirahat = sum(b["istirahat"] for b in fokus)
    menit = sum(s["durasi"] for s in sesi) + menit_fokus
    topik = ringkasan_topik(data, kode)
    rata = sum(t["skor"] for t in topik.values()) / len(topik) if topik else 0.0
    return {
        "total_sesi": len(sesi),
        "hadir": hadir,
        "persen_hadir": persen_hadir,
        "jam_belajar": menit / 60,
        "sesi_fokus": len(fokus),
        "menit_fokus": menit_fokus,
        "menit_istirahat": menit_istirahat,
        "topik": topik,
        "rata_penguasaan": rata,
    }


def bar(persen, panjang=20):
    isi = int(round(persen / 100 * panjang))
    return "█" * isi + "░" * (panjang - isi)


# ---------------------------------------------------------------------------
# Timer fokus & istirahat
# ---------------------------------------------------------------------------
def jalankan_timer(menit, label):
    """Hitung mundur real-time. Ctrl+C untuk berhenti lebih awal.
    Mengembalikan (menit_terpakai, dihentikan)."""
    total_detik = int(round(menit * 60))
    mulai = time.time()
    try:
        for sisa in range(total_detik, 0, -1):
            m, d = divmod(sisa, 60)
            print(f"\r  {label}: {m:02d}:{d:02d} tersisa (Ctrl+C untuk berhenti)   ", end="", flush=True)
            time.sleep(1)
        print(f"\r  {label}: selesai!{' ' * 40}")
        return menit, False
    except KeyboardInterrupt:
        terpakai = (time.time() - mulai) / 60
        print(f"\r  {label}: dihentikan setelah {terpakai:.1f} menit.{' ' * 20}")
        return terpakai, True


def sesi_fokus(data):
    print("\n--- Sesi Fokus + Istirahat (Pomodoro) ---")
    kode = pilih_matkul(data)
    if not kode:
        return
    fokus = input_angka("Durasi fokus per siklus (menit, default 25): ", 1, 180, default=25)
    istirahat = input_angka("Durasi istirahat per siklus (menit, default 5): ", 0, 60, default=5)
    siklus = int(input_angka("Jumlah siklus (default 2): ", 1, 12, default=2))
    realtime = input_teks("Jalankan timer real-time? (y/n, default n): ", default="n").lower().startswith("y")

    total_fokus = 0.0
    total_istirahat = 0.0
    selesai = 0
    if realtime:
        for i in range(1, siklus + 1):
            print(f"\nSiklus {i}/{siklus}")
            terpakai, berhenti = jalankan_timer(fokus, "Fokus")
            total_fokus += terpakai
            if berhenti:
                selesai += 1 if terpakai >= 1 else 0
                break
            selesai += 1
            if i < siklus and istirahat > 0:
                terpakai, berhenti = jalankan_timer(istirahat, "Istirahat")
                total_istirahat += terpakai
                if berhenti:
                    break
    else:
        selesai = siklus
        total_fokus = fokus * siklus
        total_istirahat = istirahat * max(siklus - 1, 0)

    if total_fokus < 0.1:
        print("  Tidak ada waktu fokus yang tercatat.")
        return
    data["breaks"].append(
        {
            "course": kode,
            "tanggal": date.today().isoformat(),
            "fokus": round(total_fokus, 1),
            "istirahat": round(total_istirahat, 1),
            "siklus": selesai,
        }
    )
    simpan_data(data)
    print(
        f"  ✔ Tercatat: fokus {total_fokus:.0f} menit, istirahat {total_istirahat:.0f} menit "
        f"({selesai} siklus)."
    )


# ---------------------------------------------------------------------------
# Fitur menu
# ---------------------------------------------------------------------------
def tambah_matkul(data):
    print("\n--- Tambah Mata Kuliah ---")
    kode = input_teks("Kode mata kuliah (mis. IF101): ").upper()
    if kode in data["courses"]:
        print("  Kode sudah ada.")
        return
    data["courses"][kode] = {
        "nama": input_teks("Nama mata kuliah: "),
        "dosen": input_teks("Nama dosen: ", wajib=False, default="-"),
        "sks": int(input_angka("Jumlah SKS (1-6): ", 1, 6)),
        "target_pertemuan": int(
            input_angka("Target jumlah pertemuan (default 16): ", 1, 60, default=16)
        ),
    }
    simpan_data(data)
    print("  ✔ Mata kuliah berhasil ditambahkan.")


def catat_sesi(data):
    print("\n--- Catat Sesi Perkuliahan ---")
    kode = pilih_matkul(data)
    if not kode:
        return
    tanggal = input_tanggal("Tanggal pertemuan")
    topik = input_teks("Topik/materi yang dibahas: ")
    hadir = input_teks("Hadir? (y/n): ").lower().startswith("y")
    durasi = int(
        input_angka("Durasi belajar mandiri terkait materi (menit, 0 jika tidak ada): ", 0, 1440, default=0)
    )
    catatan = input_teks("Catatan (opsional): ", wajib=False)
    data["sessions"].append(
        {
            "course": kode,
            "tanggal": tanggal,
            "topik": topik,
            "hadir": hadir,
            "durasi": durasi,
            "catatan": catatan,
        }
    )
    simpan_data(data)
    print("  ✔ Sesi tercatat.")


def catat_evaluasi(data):
    print("\n--- Catat Evaluasi Penguasaan Materi ---")
    kode = pilih_matkul(data)
    if not kode:
        return
    topik_ada = sorted({s["topik"] for s in data["sessions"] if s["course"] == kode})
    if topik_ada:
        print("Topik yang pernah dicatat:", "; ".join(topik_ada))
    topik = input_teks("Topik yang dievaluasi: ")
    jenis = input_teks("Jenis (kuis/latihan/tugas/self-test): ", default="kuis")
    skor = input_angka("Skor (0-100): ", 0, 100)
    tanggal = input_tanggal("Tanggal evaluasi")
    data["evaluations"].append(
        {"course": kode, "topik": topik, "jenis": jenis, "skor": skor, "tanggal": tanggal}
    )
    simpan_data(data)
    skor_baru = skor_penguasaan(
        [e for e in data["evaluations"] if e["course"] == kode and e["topik"] == topik]
    )
    print(f"  ✔ Tersimpan. Penguasaan topik '{topik}': {skor_baru:.1f} ({level_penguasaan(skor_baru)})")


def dashboard(data):
    print()
    garis()
    print(" DASHBOARD PROGRES BELAJAR  |  SDGs 4: Pendidikan Berkualitas")
    garis()
    if not data["courses"]:
        print(" Belum ada data.")
        return
    total_jam = 0
    for kode, c in data["courses"].items():
        st = statistik_matkul(data, kode)
        total_jam += st["jam_belajar"]
        target = c["target_pertemuan"]
        progres = min(st["total_sesi"] / target * 100, 100)
        print(f"\n[{kode}] {c['nama']} ({c['sks']} SKS)")
        print(f"  Pertemuan   : {st['total_sesi']}/{target}  {bar(progres)} {progres:.0f}%")
        print(f"  Kehadiran   : {st['hadir']}/{st['total_sesi']} ({st['persen_hadir']:.0f}%)", end="")
        if st["total_sesi"] and st["persen_hadir"] < MIN_KEHADIRAN:
            print(f"  ⚠ di bawah {MIN_KEHADIRAN}%", end="")
        print()
        print(f"  Jam belajar : {st['jam_belajar']:.1f} jam")
        if st["sesi_fokus"]:
            print(
                f"  Fokus/break : {st['menit_fokus']:.0f} mnt fokus, "
                f"{st['menit_istirahat']:.0f} mnt istirahat ({st['sesi_fokus']} sesi)"
            )
        if st["topik"]:
            print(
                f"  Penguasaan  : {st['rata_penguasaan']:.1f}  "
                f"{bar(st['rata_penguasaan'])} ({level_penguasaan(st['rata_penguasaan'])})"
            )
        else:
            print("  Penguasaan  : belum ada evaluasi")
    print(f"\nTotal waktu belajar seluruh mata kuliah: {total_jam:.1f} jam")


def detail_matkul(data):
    print("\n--- Detail Mata Kuliah ---")
    kode = pilih_matkul(data)
    if not kode:
        return
    c = data["courses"][kode]
    st = statistik_matkul(data, kode)
    garis("-")
    print(f"{kode} - {c['nama']} | Dosen: {c['dosen']}")
    garis("-")
    if not st["topik"]:
        print("Belum ada evaluasi untuk mata kuliah ini.")
        return
    print(f"{'Topik':<28}{'Skor':>7}  {'Level':<12}{'Eval':>5}  Tren")
    for topik, t in sorted(st["topik"].items(), key=lambda x: x[1]["skor"]):
        print(f"{topik[:27]:<28}{t['skor']:>7.1f}  {t['level']:<12}{t['jumlah']:>5}  {t['tren']}")


def rekomendasi(data, cetak=True):
    """Topik yang perlu direview: skor rendah atau sudah jatuh tempo."""
    hari_ini = date.today()
    daftar = []
    for kode, c in data["courses"].items():
        for topik, t in ringkasan_topik(data, kode).items():
            terlambat = (hari_ini - t["jatuh_tempo"]).days
            if t["skor"] < 70 or terlambat >= 0:
                prioritas = (70 - t["skor"]) + max(terlambat, 0) * 2
                daftar.append((prioritas, kode, c["nama"], topik, t, terlambat))
    daftar.sort(key=lambda x: x[0], reverse=True)

    if not cetak:
        return daftar
    print("\n--- Rekomendasi Review (Spaced Repetition) ---")
    if not daftar:
        print("  🎉 Semua materi dalam kondisi baik. Tidak ada yang mendesak untuk direview.")
        return daftar
    for i, (_, kode, nama, topik, t, terlambat) in enumerate(daftar, 1):
        if terlambat > 0:
            status = f"terlambat {terlambat} hari"
        elif terlambat == 0:
            status = "jatuh tempo hari ini"
        else:
            status = f"review dalam {-terlambat} hari"
        print(f"  {i}. [{kode}] {topik} - skor {t['skor']:.0f} ({t['level']}), {status}")
    return daftar


def ekspor_laporan(data):
    nama_file = os.path.join(BASE_DIR, f"laporan_belajar_{date.today().isoformat()}.txt")
    baris = [
        "LAPORAN PROGRES BELAJAR - STUDY & LECTURE TRACKER",
        "Mendukung SDGs 4: Pendidikan Berkualitas",
        f"Tanggal laporan: {date.today().isoformat()}",
        "=" * 64,
    ]
    for kode, c in data["courses"].items():
        st = statistik_matkul(data, kode)
        baris += [
            "",
            f"[{kode}] {c['nama']} ({c['sks']} SKS) - Dosen: {c['dosen']}",
            f"  Pertemuan  : {st['total_sesi']}/{c['target_pertemuan']}",
            f"  Kehadiran  : {st['hadir']}/{st['total_sesi']} ({st['persen_hadir']:.0f}%)",
            f"  Jam belajar: {st['jam_belajar']:.1f}",
            f"  Fokus/istirahat: {st['menit_fokus']:.0f} / {st['menit_istirahat']:.0f} menit "
            f"({st['sesi_fokus']} sesi)",
            f"  Rata-rata penguasaan: {st['rata_penguasaan']:.1f} ({level_penguasaan(st['rata_penguasaan'])})",
        ]
        for topik, t in sorted(st["topik"].items(), key=lambda x: x[1]["skor"]):
            baris.append(f"    - {topik}: {t['skor']:.1f} ({t['level']}), tren {t['tren']}")
    baris += ["", "REKOMENDASI REVIEW:"]
    rek = rekomendasi(data, cetak=False)
    if rek:
        for _, kode, _, topik, t, _ in rek:
            baris.append(f"  - [{kode}] {topik} (skor {t['skor']:.0f})")
    else:
        baris.append("  Tidak ada.")
    with open(nama_file, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    print(f"  ✔ Laporan diekspor ke '{nama_file}'")


def data_contoh(data):
    """Isi data demo agar fitur mudah dicoba."""
    if data["courses"]:
        print("  Data sudah ada, data contoh tidak ditambahkan.")
        return
    hari = date.today()
    data["courses"] = {
        "IF101": {"nama": "Algoritma & Pemrograman", "dosen": "Dr. Budi", "sks": 3, "target_pertemuan": 16},
        "MT201": {"nama": "Kalkulus", "dosen": "Dr. Sari", "sks": 3, "target_pertemuan": 16},
    }
    for i, (kode, topik, hadir) in enumerate(
        [("IF101", "Variabel & Tipe Data", True), ("IF101", "Perulangan", True),
         ("IF101", "Fungsi", False), ("MT201", "Limit", True), ("MT201", "Turunan", True)]
    ):
        data["sessions"].append(
            {"course": kode, "tanggal": (hari - timedelta(days=20 - i * 3)).isoformat(),
             "topik": topik, "hadir": hadir, "durasi": 60 + i * 15, "catatan": ""}
        )
    for kode, topik, skor, d in [
        ("IF101", "Variabel & Tipe Data", 90, 15), ("IF101", "Perulangan", 60, 12),
        ("IF101", "Perulangan", 75, 5), ("IF101", "Fungsi", 45, 4),
        ("MT201", "Limit", 55, 10), ("MT201", "Turunan", 80, 3),
    ]:
        data["evaluations"].append(
            {"course": kode, "topik": topik, "jenis": "kuis", "skor": skor,
             "tanggal": (hari - timedelta(days=d)).isoformat()}
        )
    data["breaks"] += [
        {"course": "IF101", "tanggal": (hari - timedelta(days=2)).isoformat(),
         "fokus": 50.0, "istirahat": 5.0, "siklus": 2},
        {"course": "MT201", "tanggal": (hari - timedelta(days=1)).isoformat(),
         "fokus": 25.0, "istirahat": 0.0, "siklus": 1},
    ]
    simpan_data(data)
    print("  ✔ Data contoh ditambahkan.")


# ---------------------------------------------------------------------------
# Rekaman output per menu + jeda (break) setelah selesai
# ---------------------------------------------------------------------------
class Tee:
    """Tampilkan output ke layar sekaligus merekamnya."""

    def __init__(self, asli):
        self.asli = asli
        self.buffer = []

    def write(self, teks):
        self.asli.write(teks)
        self.buffer.append(teks)
        return len(teks)

    def flush(self):
        self.asli.flush()

    def isi(self):
        return "".join(self.buffer).replace("\r", "\n")


def simpan_log(nama_menu, isi):
    """Tambahkan output satu pilihan menu ke riwayat_output.txt."""
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("=" * 64 + "\n")
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {nama_menu}\n")
        f.write("=" * 64 + "\n")
        f.write(isi.strip("\n") + "\n\n")


# ---------------------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------------------
MENU = """
==================== STUDY & LECTURE TRACKER ====================
          Pendidikan Berkualitas (SDGs 4) - Python
=================================================================
 1. Tambah mata kuliah
 2. Catat sesi perkuliahan
 3. Catat evaluasi penguasaan materi
 4. Dashboard progres
 5. Detail penguasaan per mata kuliah
 6. Rekomendasi review
 7. Ekspor laporan (.txt)
 8. Isi data contoh (demo)
 9. Sesi fokus + istirahat (Pomodoro)
 0. Keluar
"""


def main():
    data = muat_data()
    aksi = {
        "1": ("Tambah mata kuliah", tambah_matkul),
        "2": ("Catat sesi perkuliahan", catat_sesi),
        "3": ("Catat evaluasi penguasaan materi", catat_evaluasi),
        "4": ("Dashboard progres", dashboard),
        "5": ("Detail penguasaan per mata kuliah", detail_matkul),
        "6": ("Rekomendasi review", rekomendasi),
        "7": ("Ekspor laporan (.txt)", ekspor_laporan),
        "8": ("Isi data contoh (demo)", data_contoh),
        "9": ("Sesi fokus + istirahat (Pomodoro)", sesi_fokus),
    }
    while True:
        print(MENU)
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            simpan_data(data)  # pastikan file JSON & TXT terbaru tersimpan
            print(f"Data tersimpan di '{DATA_FILE}' dan '{TXT_FILE}'.")
            print(f"Riwayat output tersimpan di '{LOG_FILE}'.")
            print("Terus semangat belajar! 📚")
            break
        item = aksi.get(pilihan)
        if not item:
            print("  Pilihan tidak valid.")
            continue

        nama_menu, fungsi = item
        tee = Tee(sys.stdout)
        sys.stdout = tee
        try:
            fungsi(data)
        except (KeyboardInterrupt, EOFError):
            print("\n  Dibatalkan.")
        finally:
            sys.stdout = tee.asli

        print(f"\n✔ Selesai: {nama_menu}")
        try:
            simpan_log(nama_menu, tee.isi())
            print(f"  (output disimpan ke '{LOG_FILE}')")
        except OSError:
            print("  [!] Gagal menyimpan riwayat output.")
        try:
            input("Tekan Enter untuk kembali ke menu...")  # break/jeda
        except (KeyboardInterrupt, EOFError):
            print()


if __name__ == "__main__":
    main()
