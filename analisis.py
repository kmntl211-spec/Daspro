from datetime import datetime, timedelta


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
            "skor": skor, "level": level_penguasaan(skor), "jumlah": len(evs),
            "tren": tren(evs), "terakhir": terakhir, "jatuh_tempo": jatuh_tempo,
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
        "total_sesi": len(sesi), "hadir": hadir, "persen_hadir": persen_hadir,
        "jam_belajar": menit / 60, "sesi_fokus": len(fokus), "menit_fokus": menit_fokus,
        "menit_istirahat": menit_istirahat, "topik": topik, "rata_penguasaan": rata,
    }


def bar(persen, panjang=20):
    isi = int(round(persen / 100 * panjang))
    return "█" * isi + "░" * (panjang - isi)
