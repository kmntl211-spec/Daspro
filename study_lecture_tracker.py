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
import sys
from datetime import date, datetime, timedelta
from penyimpanan import DATA_FILE, TXT_FILE, LOG_FILE, muat_data, simpan_data
from fitur import tambah_matkul, catat_sesi, catat_evaluasi, sesi_fokus
from laporan import dashboard, detail_matkul, rekomendasi, ekspor_laporan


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


# Rekaman output per menu + jeda (break) setelah selesai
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


# Program utama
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
            simpan_data(data)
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
            input("Tekan Enter untuk kembali ke menu...")
        except (KeyboardInterrupt, EOFError):
            print()


if __name__ == "__main__":
    main()
