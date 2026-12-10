import json
import os
from datetime import date, datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "tracker_data.json")
TXT_FILE = os.path.join(BASE_DIR, "tracker_data.txt")
LOG_FILE = os.path.join(BASE_DIR, "riwayat_output.txt")
MIN_KEHADIRAN = 75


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
        "=" * 64, "", "[MATA KULIAH]",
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


# Helper input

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
