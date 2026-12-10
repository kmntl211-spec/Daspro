# Study & Lecture Tracker

### Sistem Pelacakan Perkuliahan & Evaluasi Penguasaan Materi

**Kelompok 8 — Dasar Pemrograman**

**SDGs 4: Quality Education (Pendidikan Berkualitas)**

## 1. Deskripsi Program

Study & Lecture Tracker merupakan program berbasis bahasa pemrograman Python yang dirancang untuk membantu mahasiswa dalam mengelola aktivitas perkuliahan dan memantau perkembangan belajar secara terstruktur.

Program ini memungkinkan pengguna mencatat mata kuliah, kehadiran, durasi belajar, nilai evaluasi, serta mengetahui tingkat penguasaan materi. Program ini juga dilengkapi dengan rekomendasi pengulangan materi dan timer Pomodoro untuk membantu meningkatkan produktivitas belajar mahasiswa.

## 2. Tujuan Program

- Membantu mahasiswa mengelola kegiatan perkuliahan.
- Memantau perkembangan dan penguasaan materi.
- Meningkatkan kedisiplinan dalam belajar.
- Membantu mahasiswa mengatur waktu belajar dan istirahat.
- Mendukung SDGs 4 dalam mewujudkan pendidikan berkualitas.

## 3. Fitur Program

| No. | Fitur | Keterangan |
|---|---|---|
| 1 | Tambah Mata Kuliah | Menambahkan informasi mata kuliah, dosen, dan SKS. |
| 2 | Catat Sesi Perkuliahan | Mencatat kehadiran, topik, dan durasi belajar. |
| 3 | Evaluasi Materi | Mencatat nilai kuis, latihan, dan tugas. |
| 4 | Dashboard Progres | Menampilkan perkembangan belajar mahasiswa. |
| 5 | Detail Penguasaan | Menampilkan tingkat pemahaman setiap topik. |
| 6 | Rekomendasi Review | Memberikan rekomendasi pengulangan materi. |
| 7 | Ekspor Laporan | Menyimpan laporan belajar dalam format TXT. |
| 8 | Data Contoh | Menyediakan data untuk demonstrasi program. |
| 9 | Pomodoro | Mengatur waktu fokus belajar dan istirahat. |
| 0 | Keluar | Menyimpan data dan menutup program. |

## 4. Struktur File Program

| Nama File | Fungsi |
|---|---|
| `study_lecture_tracker.py` | Program utama yang menghubungkan seluruh fitur dan mengatur menu. |
| `penyimpanan.py` | Mengatur penyimpanan, pembacaan data, dan validasi input. |
| `analisis.py` | Menghitung skor penguasaan materi dan statistik belajar. |
| `fitur.py` | Mengatur pencatatan perkuliahan, evaluasi, dan timer Pomodoro. |
| `laporan.py` | Mengatur dashboard, rekomendasi review, dan ekspor laporan. |
| `README.md` | Dokumentasi proyek. |

## 5. Teknologi yang Digunakan

Program dikembangkan menggunakan Python dan GitHub sebagai media kolaborasi antaranggota kelompok.

Library Python yang digunakan:

- `json` — Membaca dan menyimpan data.
- `os` — Mengatur lokasi file.
- `sys` — Mengatur dan merekam output program.
- `time` — Menjalankan timer Pomodoro.
- `datetime` — Mengelola tanggal dan waktu.

Konsep dasar pemrograman yang diterapkan:

- Variabel dan tipe data.
- Operator aritmatika dan logika.
- Percabangan (if, elif, else).
- Perulangan (for dan while).
- Function.
- List, dictionary, dan tuple.
- Object Oriented Programming (OOP).
- Exception handling.
- File handling.
- Modular programming.

## 6. Cara Menjalankan Program

### Persyaratan

- Python 3.
- Visual Studio Code atau editor kode lainnya.
- Terminal atau Command Prompt.
- Seluruh file Python berada dalam satu folder.

### Langkah-langkah

1. Buka repository GitHub proyek.
2. Pilih tombol **Code**, kemudian pilih **Download ZIP**.
3. Ekstrak file ZIP yang telah diunduh.
4. Buka folder proyek menggunakan Visual Studio Code.
5. Buka terminal melalui menu **Terminal > New Terminal**.
6. Pastikan Python sudah terinstal dengan menjalankan:

   `python --version`

7. Jalankan program menggunakan perintah:

   `python study_lecture_tracker.py`

8. Pilih menu sesuai kebutuhan dengan memasukkan angka 0–9.
9. Untuk mencoba program menggunakan data yang sudah tersedia, pilih menu 8.
10. Pilih menu 0 untuk menyimpan data dan keluar dari program.

Program menggunakan library bawaan Python sehingga tidak memerlukan instalasi library tambahan.

## 7. Penyimpanan Data

Program menggunakan penyimpanan lokal agar data pengguna tidak hilang ketika program ditutup.

| File | Keterangan |
|---|---|
| `tracker_data.json` | Menyimpan seluruh data utama program. |
| `tracker_data.txt` | Menyimpan salinan data dalam bentuk teks yang mudah dibaca. |
| `riwayat_output.txt` | Menyimpan riwayat output setiap pilihan menu. |
| `laporan_belajar_YYYY-MM-DD.txt` | Menyimpan hasil laporan perkembangan belajar. |

File tersebut dibuat ketika fungsi penyimpanan, pencatatan riwayat, atau ekspor laporan dijalankan.

## 8. Dokumentasi Pengujian Program

Pengujian dilakukan menggunakan metode Black Box Testing, yaitu menguji fungsi program berdasarkan input dan output yang dihasilkan.

| No. | Pengujian | Hasil yang Diharapkan | Status |
|---|---|---|---|
| 1 | Tambah mata kuliah | Data mata kuliah tersimpan. | Berhasil |
| 2 | Catat sesi perkuliahan | Data sesi dan kehadiran tercatat. | Berhasil |
| 3 | Catat evaluasi | Nilai evaluasi tersimpan dan dihitung. | Berhasil |
| 4 | Dashboard progres | Statistik belajar ditampilkan. | Berhasil |
| 5 | Detail penguasaan | Skor dan tingkat pemahaman ditampilkan. | Berhasil |
| 6 | Rekomendasi review | Rekomendasi materi ditampilkan. | Berhasil |
| 7 | Ekspor laporan | File laporan TXT berhasil dibuat. | Berhasil |
| 8 | Data contoh | Data demonstrasi berhasil ditambahkan. | Berhasil |
| 9 | Pomodoro non-real-time | Durasi fokus dan istirahat tercatat. | Berhasil |
| 10 | Penyimpanan data | File JSON dan TXT berhasil disimpan. | Berhasil |
| 11 | Membuka kembali program | Data sebelumnya berhasil dimuat. | Berhasil |
| 12 | Pomodoro real-time | Timer berjalan sesuai durasi. | Belum diuji penuh |

### Kesimpulan Pengujian

Berdasarkan pengujian awal, fitur utama program dapat berjalan dan saling terhubung dengan baik. Penyimpanan, pengolahan data, dashboard, serta ekspor laporan dapat digunakan sesuai dengan fungsi masing-masing. Pengujian timer Pomodoro secara real-time masih perlu diselesaikan.

## 9. Kontribusi Anggota Kelompok

### 1. Haikal Mubaraq

**Tanggung jawab: Program utama dan laporan akhir**

- Mengerjakan file `study_lecture_tracker.py` sebagai program utama.
- Mengintegrasikan seluruh modul Python menjadi satu kesatuan program.
- Mengatur sistem menu dan alur program.
- Mengelola modul dashboard dan laporan pada `laporan.py`.
- Menyusun laporan akhir proyek.
- Memastikan setiap bagian program dapat saling terhubung.

### 2. Haikal Febrian

**Tanggung jawab: Penyimpanan data**

- Mengerjakan file `penyimpanan.py`.
- Mengatur proses penyimpanan dan pembacaan data JSON.
- Mengatur penyimpanan salinan data dalam format TXT.
- Membuat validasi input pengguna.
- Mengatur pemilihan mata kuliah.
- Memastikan data dapat digunakan kembali ketika program dibuka.

### 3. Zaky Arka Ginting

**Tanggung jawab: Analisis dan pengolahan data**

- Mengerjakan file `analisis.py`.
- Membuat algoritma perhitungan skor penguasaan materi.
- Menentukan kategori tingkat pemahaman mahasiswa.
- Menghitung persentase kehadiran dan durasi belajar.
- Mengolah statistik perkembangan belajar.
- Menentukan interval pengulangan materi menggunakan metode Spaced Repetition.

### 4. Fahri Maulana

**Tanggung jawab: Study & Lecture Picture dan desain visual**

- Membuat gambar visual Study & Lecture Tracker.
- Menyiapkan desain pendukung identitas proyek.
- Membantu penyajian visual program agar lebih menarik dan mudah dipahami.
- Menyiapkan materi gambar pendukung dokumentasi proyek.

### 5. Rio Aldimas Fioza

**Tanggung jawab: Pengembangan fitur program**

- Mengerjakan file `fitur.py`.
- Membuat fitur penambahan mata kuliah.
- Mengembangkan pencatatan sesi perkuliahan dan kehadiran.
- Membuat fitur pencatatan evaluasi penguasaan materi.
- Mengembangkan timer fokus dan istirahat menggunakan metode Pomodoro.
- Mengatur interaksi pengguna pada fitur utama program.

## 10. Ringkasan Pembagian Tugas

| No. | Nama Anggota | Kontribusi |
|---|---|---|
| 1 | Haikal Mubaraq | Program utama dan laporan akhir |
| 2 | Haikal Febrian | `penyimpanan.py` |
| 3 | Zaky Arka Ginting | `analisis.py` |
| 4 | Fahri Maulana | Study & Lecture Picture |
| 5 | Rio Aldimas Fioza | `fitur.py` |

## 11. Kelebihan Program

- Mudah digunakan.
- Tidak memerlukan koneksi internet untuk menjalankan program.
- Data tersimpan secara lokal.
- Memiliki struktur kode modular.
- Membantu mahasiswa mengatur aktivitas belajar.
- Dapat dikembangkan lebih lanjut.

## 12. Rencana Pengembangan

- Menambahkan antarmuka grafis (GUI).
- Menambahkan fitur edit dan hapus data.
- Menambahkan grafik perkembangan belajar.
- Menambahkan notifikasi jadwal belajar.
- Mengembangkan program menjadi aplikasi berbasis web atau mobile.

## 13. Kesimpulan

Study & Lecture Tracker merupakan hasil kolaborasi kelompok dalam menerapkan materi Dasar Pemrograman menggunakan Python. Program ini diharapkan dapat membantu mahasiswa mengatur kegiatan perkuliahan, mengevaluasi pemahaman materi, dan meningkatkan produktivitas belajar.

Proyek ini juga menjadi sarana pembelajaran mengenai kerja sama tim, pengembangan perangkat lunak, dan penggunaan GitHub sebagai media kolaborasi.

---

**Developed by Kelompok 8**

**Dasar Pemrograman | Python | SDGs 4 — Quality Education**
