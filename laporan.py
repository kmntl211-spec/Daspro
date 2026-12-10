import os
from datetime import date
from penyimpanan import BASE_DIR, MIN_KEHADIRAN, garis, pilih_matkul
from analisis import statistik_matkul, bar, level_penguasaan, ringkasan_topik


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
