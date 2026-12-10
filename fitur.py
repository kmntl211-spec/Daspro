import time
from datetime import date
from penyimpanan import simpan_data, input_teks, input_angka, input_tanggal, pilih_matkul
from analisis import skor_penguasaan, level_penguasaan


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
    data["breaks"].append({
        "course": kode, "tanggal": date.today().isoformat(),
        "fokus": round(total_fokus, 1), "istirahat": round(total_istirahat, 1),
        "siklus": selesai,
    })
    simpan_data(data)
    print(
        f"  ✔ Tercatat: fokus {total_fokus:.0f} menit, istirahat {total_istirahat:.0f} menit "
        f"({selesai} siklus)."
    )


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
        "target_pertemuan": int(input_angka("Target jumlah pertemuan (default 16): ", 1, 60, default=16)),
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
    durasi = int(input_angka("Durasi belajar mandiri terkait materi (menit, 0 jika tidak ada): ", 0, 1440, default=0))
    catatan = input_teks("Catatan (opsional): ", wajib=False)
    data["sessions"].append({
        "course": kode, "tanggal": tanggal, "topik": topik, "hadir": hadir,
        "durasi": durasi, "catatan": catatan,
    })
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
