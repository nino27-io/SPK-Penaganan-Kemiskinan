# Manual Pengguna

## SPK Penanganan Kemiskinan Indonesia Timur

> **[POSISI GAMBAR — COVER / SAMPUL]**  
> File: `docs/assets/screenshots/cover.png` *(opsional)*  
> Isi yang disarankan: logo aplikasi, judul manual, nama sistem, versi dokumen, nama tim/penyusun, institusi/mata kuliah, tahun.

---

**Nama Sistem:** SPK Penanganan Kemiskinan Indonesia Timur  
**Versi Dokumen:** 1.0  
**Tanggal:** [isi tanggal]  
**Disusun oleh:** [isi nama tim/penyusun]  
**Institusi / Mata Kuliah:** [isi institusi/mata kuliah]  
**Audiens:** Pengguna sistem  

---

## Daftar Isi

- [1. Pendahuluan](#1-pendahuluan)
- [2. Akses Sistem dan Persyaratan](#2-akses-sistem-dan-persyaratan)
- [3. Gambaran Umum Antarmuka](#3-gambaran-umum-antarmuka)
- [4. Langkah 1 — Input Dataset](#4-langkah-1--input-dataset)
- [5. Langkah 2 — Evaluasi K-Means](#5-langkah-2--evaluasi-k-means)
- [6. Langkah 3 — Profil Cluster & Penetapan Wilayah Sasaran](#6-langkah-3--profil-cluster--penetapan-wilayah-sasaran)
- [7. Langkah 4 — Pembobotan AHP](#7-langkah-4--pembobotan-ahp)
- [8. Langkah 5 — Konfigurasi TOPSIS](#8-langkah-5--konfigurasi-topsis)
- [9. Langkah 6 — Hasil Ranking](#9-langkah-6--hasil-ranking)
- [10. Penanganan Masalah](#10-penanganan-masalah)
- [11. Glosarium](#11-glosarium)
- [12. Daftar Gambar yang Perlu Ditambahkan](#12-daftar-gambar-yang-perlu-ditambahkan)

---

## 1. Pendahuluan

### 1.1 Tujuan Sistem

SPK Penanganan Kemiskinan Indonesia Timur adalah sistem pendukung keputusan untuk membantu pengguna menentukan prioritas wilayah penanganan kemiskinan. Sistem mengolah data indikator kemiskinan, mengelompokkan wilayah, menghitung bobot kriteria, lalu menghasilkan peringkat prioritas wilayah sasaran.

### 1.2 Metode yang Digunakan

| Metode | Fungsi dalam sistem |
|---|---|
| **K-Means** | Mengelompokkan wilayah berdasarkan kemiripan karakteristik kemiskinan. |
| **AHP (Analytical Hierarchy Process)** | Menghitung bobot prioritas kriteria melalui matriks perbandingan berpasangan dan uji konsistensi. |
| **TOPSIS** | Menghasilkan peringkat wilayah sasaran berdasarkan kedekatan dengan solusi ideal. |

### 1.3 Alur Penggunaan

Sistem digunakan melalui 6 tahap berurutan:

1. **Input Dataset** — memilih atau mengunggah data.
2. **Evaluasi K-Means** — memilih jumlah cluster (K).
3. **Penetapan Wilayah Sasaran** — memilih cluster prioritas.
4. **Pembobotan AHP** — mengisi perbandingan kriteria dan uji konsistensi.
5. **Konfigurasi TOPSIS** — menetapkan benefit/cost dan menghitung ranking.
6. **Hasil Ranking** — melihat prioritas wilayah.

> **[POSISI GAMBAR 1.1 — Diagram Alur Sistem]**  
> File: `docs/assets/screenshots/alur-sistem.png` *(opsional)*  
> Isi yang disarankan: diagram 6 tahap dari Input Dataset sampai Hasil Ranking, dengan panah urutan proses.  
> Catatan: gambar ini opsional; jika tidak ada, tabel alur di atas sudah cukup.

---

## 2. Akses Sistem dan Persyaratan

### 2.1 Alamat Akses

| Kebutuhan | Alamat |
|---|---|
| Halaman utama | `https://nino27.pythonanywhere.com/` |
| Cek status sistem | `https://nino27.pythonanywhere.com/health` |

Respon normal pada `/health`:

```json
{"message":"SPK Kemiskinan berjalan dengan baik.","status":"success"}
```

### 2.2 Persyaratan Pengguna

- Peramban modern: Chrome, Edge, Firefox, atau Safari versi terbaru.
- Koneksi internet stabil.
- File dataset Excel `.xlsx` jika ingin menggunakan data sendiri.
- Tidak diperlukan akun atau login.

### 2.3 Catatan Penting Sesi Analisis

- Sistem menyimpan alur analisis sementara selama proses berlangsung.
- Jika muncul pesan **"Sesi analisis tidak ditemukan. Mulai kembali."**, pengguna harus mengulang dari tahap Input Dataset.
- Hindari menekan tombol reload peramban saat sedang mengirim formulir penting.

---

## 3. Gambaran Umum Antarmuka

### 3.1 Komponen Utama

| Komponen | Fungsi |
|---|---|
| **Header / Navigasi** | Menampilkan identitas aplikasi dan akses ke halaman utama. |
| **Stepper / Indikator Tahap** | Menampilkan posisi pengguna dalam 6 tahap analisis. |
| **Kartu / Panel Konten** | Menampilkan formulir, tabel, grafik, atau hasil analisis. |
| **Tombol Aksi** | Menjalankan proses seperti validasi, lanjut, hitung, atau cetak. |
| **Pesan Notifikasi (Flash)** | Menampilkan pesan sukses, peringatan, atau kesalahan. |

### 3.2 Status Tahap pada Stepper

| Status | Arti |
|---|---|
| **Aktif** | Tahap yang sedang dibuka. |
| **Selesai** | Tahap sudah berhasil dilewati. |
| **Terkunci** | Tahap belum dapat diakses karena tahap sebelumnya belum selesai. |

> **[POSISI GAMBAR 3.1 — Tampilan Umum Antarmuka]**  
> File: `docs/assets/screenshots/antarmuka-umum.png`  
> Isi yang harus terlihat: header aplikasi, area stepper 6 tahap, contoh panel konten, dan contoh tombol aksi.  
> Catatan: bisa diambil dari halaman mana saja yang paling jelas menampilkan seluruh komponen.

---

## 4. Langkah 1 — Input Dataset

**Alamat halaman:** `/input-dataset`  
**Tujuan:** Menentukan sumber data yang akan dianalisis.

### 4.1 Pilihan Sumber Data

Pengguna dapat memilih salah satu:

1. **Dataset Bawaan**  
   Menggunakan dataset kemiskinan kabupaten/kota Indonesia Timur yang sudah tersedia di sistem.
2. **Unggah Dataset**  
   Menggunakan file Excel `.xlsx` milik pengguna dengan struktur kolom yang sesuai.

### 4.2 Tombol dan Aksi

| Tombol / Elemen | Fungsi |
|---|---|
| **Unduh Template Data (.xlsx)** | Mengunduh template format dataset. |
| Pilihan **Dataset Bawaan** | Memilih data default sistem. |
| Pilihan **Unggah Dataset** | Menampilkan panel unggah file. |
| Input file `.xlsx` | Memilih file dari perangkat pengguna. |
| **Validasi & Evaluasi Dataset** | Memvalidasi data dan masuk ke tahap Evaluasi K-Means. |

### 4.3 Format Dataset yang Diterima

File harus berformat `.xlsx` dan memiliki struktur kolom yang sesuai.

| Kolom | Keterangan | Aturan |
|---|---|---|
| `No` | Nomor urut wilayah | Unik, berurutan |
| `Nama Kabupaten/Kota` | Nama wilayah | Tidak boleh kosong/duplikat |
| `Jumlah Penduduk Miskin` | Indikator JPM | Numerik, tidak negatif |
| `P1` | Indeks Kedalaman Kemiskinan | Numerik, rentang 0–100 |
| `P2` | Indeks Keparahan Kemiskinan | Numerik, rentang 0–100, P2 ≤ P1 |
| `Pendidikan <SD` | Persentase pendidikan | Numerik, 0–100 |
| `Tamat SD/SMP` | Persentase pendidikan | Numerik, 0–100 |
| `>=SMA` | Persentase pendidikan | Numerik, 0–100 |

### 4.4 Validasi Otomatis

Sistem memeriksa:
- Nilai kosong.
- Baris duplikat.
- Nomor/wilayah duplikat.
- Nilai negatif atau di luar rentang wajar.
- Konsistensi P1/P2.
- Total persentase pendidikan.
- Kesesuaian struktur kolom.

### 4.5 Hasil yang Diharapkan

Jika data valid, sistem menampilkan pesan sukses dan mengarahkan pengguna ke halaman **Evaluasi K-Means**. Jika tidak valid, sistem menampilkan pesan kesalahan dan pengguna tetap di halaman Input Dataset.

> **[POSISI GAMBAR 4.1 — Halaman Input Dataset]**  
> File: `docs/assets/screenshots/step01-input-dataset.png`  
> Isi yang harus terlihat: judul "Input Dataset", tombol "Unduh Template Data (.xlsx)", opsi "Dataset Bawaan", opsi "Unggah Dataset", panel upload, dan tombol "Validasi & Evaluasi Dataset".

> **[POSISI GAMBAR 4.2 — Contoh Pesan Validasi/Error Dataset]** *(opsional)*  
> File: `docs/assets/screenshots/step01-validasi-error.png`  
> Isi yang harus terlihat: contoh pesan flash error/sukses setelah validasi dataset.

---

## 5. Langkah 2 — Evaluasi K-Means

**Alamat halaman:** `/evaluasi-cluster`  
**Tujuan:** Memilih jumlah cluster (K) terbaik untuk segmentasi wilayah.

### 5.1 Informasi yang Ditampilkan

- Ringkasan dataset yang divalidasi.
- Tabel hasil evaluasi model untuk beberapa nilai K.
- Grafik metrik evaluasi.
- Form pemilihan nilai K.

### 5.2 Metrik Evaluasi

| Metrik | Arti | Cara membaca |
|---|---|---|
| **Silhouette Score** | Mengukur seberapa baik objek cocok dengan clusternya. | Lebih tinggi cenderung lebih baik. |
| **Davies-Bouldin Index (DBI)** | Mengukur pemisahan antar cluster. | Lebih rendah cenderung lebih baik. |
| **Inertia / Elbow** | Mengukur kedekatan data dalam cluster. | Digunakan untuk melihat titik elbow; bukan satu-satunya penentu. |

### 5.3 Aksi Pengguna

1. Tinjau tabel dan grafik evaluasi.
2. Pilih nilai **K** pada opsi yang tersedia.
3. Klik **Lanjut ke Profil Cluster**.

### 5.4 Hasil yang Diharapkan

Sistem menyimpan K terpilih, membentuk profil cluster, lalu mengarahkan ke halaman **Profil Cluster & Penetapan Wilayah Sasaran**.

> **[POSISI GAMBAR 5.1 — Tabel Evaluasi K-Means]**  
> File: `docs/assets/screenshots/step02-evaluasi-tabel.png`  
> Isi yang harus terlihat: tabel metrik K (Silhouette, DBI, Inertia) dan nilai K yang tersedia.

> **[POSISI GAMBAR 5.2 — Grafik Evaluasi K-Means]**  
> File: `docs/assets/screenshots/step02-evaluasi-grafik.png`  
> Isi yang harus terlihat: grafik Silhouette, grafik DBI, dan grafik Elbow/Inertia.

> **[POSISI GAMBAR 5.3 — Form Pilih K]**  
> File: `docs/assets/screenshots/step02-pilih-k.png`  
> Isi yang harus terlihat: pilihan nilai K dan tombol "Lanjut ke Profil Cluster".

---

## 6. Langkah 3 — Profil Cluster & Penetapan Wilayah Sasaran

**Alamat halaman:** `/profil-cluster`  
**Tujuan:** Memahami karakteristik cluster dan memilih cluster yang menjadi wilayah sasaran.

### 6.1 Informasi yang Ditampilkan

Setiap kartu cluster menampilkan:
- Nomor cluster.
- Jumlah anggota.
- Skor kerentanan.
- Rata-rata indikator kriteria.
- Checkbox pemilihan cluster sasaran.

### 6.2 Memahami Skor Kerentanan

Skor kerentanan dihitung dari rata-rata indikator normalisasi yang relevan. Skor ini membantu mengidentifikasi cluster yang lebih rentan, tetapi **bukan** pengganti metrik kualitas cluster seperti Silhouette.

### 6.3 Aksi Pengguna

1. Baca profil setiap cluster.
2. Centang satu atau lebih cluster pada bagian **"Tetapkan cluster ini sebagai wilayah sasaran"**.
3. Klik **Tetapkan Wilayah Sasaran**.

### 6.4 Hasil yang Diharapkan

Sistem menyimpan cluster terpilih sebagai alternatif TOPSIS dan mengarahkan ke halaman **Pembobotan AHP**.

> **[POSISI GAMBAR 6.1 — Halaman Profil Cluster]**  
> File: `docs/assets/screenshots/step03-profil-cluster.png`  
> Isi yang harus terlihat: beberapa kartu cluster, skor kerentanan, indikator kriteria, checkbox pemilihan, dan tombol "Tetapkan Wilayah Sasaran".

> **[POSISI GAMBAR 6.2 — Contoh Cluster Terpilih]** *(opsional)*  
> File: `docs/assets/screenshots/step03-cluster-terpilih.png`  
> Isi yang harus terlihat: kondisi saat satu/lebih cluster sudah dicentang sebelum submit.

---

## 7. Langkah 4 — Pembobotan AHP

**Alamat halaman:** `/konfigurasi-ahp`  
**Tujuan:** Menentukan bobot kepentingan kriteria dan memastikan penilaian konsisten.

### 7.1 Kriteria yang Dinilai

| Kode | Nama Kriteria |
|---|---|
| `jpm` | Jumlah Penduduk Miskin |
| `p1` | Indeks Kedalaman Kemiskinan (P1) |
| `p2` | Indeks Keparahan Kemiskinan (P2) |
| `pendidikan_bawah_sd` | Pendidikan di Bawah SD |
| `pendidikan_sd_smp` | Tamat SD/SMP |
| `pendidikan_sma` | Pendidikan >= SMA |

### 7.2 Skala Perbandingan Saaty

| Nilai | Makna |
|---:|---|
| 1 | Sama penting |
| 2 | Antara sama dan sedikit lebih penting |
| 3 | Sedikit lebih penting |
| 4 | Antara sedikit dan jelas lebih penting |
| 5 | Jelas lebih penting |
| 6 | Antara jelas dan sangat penting |
| 7 | Sangat penting |
| 8 | Antara sangat dan mutlak penting |
| 9 | Mutlak penting |

### 7.3 Aksi Pengguna

1. Isi matriks perbandingan berpasangan.
2. Klik **Uji Konsistensi Matriks**.
3. Periksa nilai **Consistency Ratio (CR)**.
4. Jika konsisten, klik **Lanjut ke Konfigurasi TOPSIS**.

### 7.4 Aturan Konsistensi

- **CR < 0,10**: matriks konsisten, dapat lanjut.
- **CR ≥ 0,10**: matriks belum konsisten, nilai perbandingan harus diperbaiki.

### 7.5 Hasil yang Diharapkan

Sistem menampilkan bobot prioritas kriteria, status konsistensi, dan mengaktifkan langkah TOPSIS jika CR memenuhi syarat.

> **[POSISI GAMBAR 7.1 — Matriks Perbandingan AHP]**  
> File: `docs/assets/screenshots/step04-ahp-matriks.png`  
> Isi yang harus terlihat: matriks perbandingan berpasangan 6 kriteria dan tombol "Uji Konsistensi Matriks".

> **[POSISI GAMBAR 7.2 — Hasil Konsistensi AHP]**  
> File: `docs/assets/screenshots/step04-ahp-konsistensi.png`  
> Isi yang harus terlihat: bobot kriteria, nilai CR/CI/RI (jika ditampilkan), status konsisten/tidak konsisten, dan tombol "Lanjut ke Konfigurasi TOPSIS".

---

## 8. Langkah 5 — Konfigurasi TOPSIS

**Alamat halaman:** `/konfigurasi-topsis`  
**Tujuan:** Menetapkan arah kriteria (benefit/cost) dan menghitung peringkat wilayah.

### 8.1 Prasyarat

Pengguna hanya dapat masuk tahap ini jika AHP sudah konsisten.

### 8.2 Informasi yang Ditampilkan

- Ringkasan bobot AHP.
- Pengaturan tipe kriteria: **Benefit** atau **Cost**.
- Daftar alternatif wilayah sasaran.
- Ringkasan konfigurasi sebelum perhitungan.

### 8.3 Default Tipe Kriteria

| Kriteria | Default |
|---|---|
| Jumlah Penduduk Miskin | Benefit |
| P1 | Benefit |
| P2 | Benefit |
| Pendidikan di Bawah SD | Benefit |
| Tamat SD/SMP | Benefit |
| Pendidikan >= SMA | Cost |

> Catatan: pengguna dapat menyesuaikan tipe kriteria sesuai kebutuhan analisis sebelum menghitung ranking.

### 8.4 Aksi Pengguna

1. Tinjau bobot AHP.
2. Pastikan tipe Benefit/Cost tiap kriteria sudah sesuai.
3. Tinjau daftar alternatif.
4. Klik **Hitung Perangkingan TOPSIS**.

### 8.5 Hasil yang Diharapkan

Sistem menghitung nilai preferensi TOPSIS dan mengarahkan ke halaman **Hasil Ranking**.

> **[POSISI GAMBAR 8.1 — Konfigurasi Kriteria TOPSIS]**  
> File: `docs/assets/screenshots/step05-topsis-kriteria.png`  
> Isi yang harus terlihat: bobot AHP, pilihan Benefit/Cost per kriteria, dan daftar alternatif.

> **[POSISI GAMBAR 8.2 — Tombol Hitung TOPSIS]**  
> File: `docs/assets/screenshots/step05-topsis-hitung.png`  
> Isi yang harus terlihat: ringkasan konfigurasi dan tombol "Hitung Perangkingan TOPSIS".

---

## 9. Langkah 6 — Hasil Ranking

**Alamat halaman:** `/hasil-ranking`  
**Tujuan:** Menampilkan prioritas wilayah hasil perhitungan TOPSIS.

### 9.1 Informasi yang Ditampilkan

- Wilayah prioritas teratas.
- Nilai preferensi TOPSIS.
- Grafik/tabel peringkat wilayah.
- Bobot kriteria yang digunakan.
- Tabel lengkap hasil ranking.

### 9.2 Cara Membaca Hasil

| Elemen | Arti |
|---|---|
| **Nilai Preferensi** | Skor kedekatan dengan solusi ideal; makin besar biasanya makin prioritas. |
| **Peringkat** | Urutan prioritas wilayah berdasarkan nilai preferensi. |
| **Bobot AHP** | Kontribusi kepentingan tiap kriteria dalam perhitungan. |

### 9.3 Aksi Pengguna

- Meninjau hasil ranking.
- Menggunakan tombol **Cetak Hasil Ranking** jika ingin menyimpan/mencetak tampilan hasil.
- Memulai analisis baru dari awal jika ingin mengubah dataset, K, cluster, AHP, atau TOPSIS.

### 9.4 Batasan Interpretasi

Hasil ranking adalah rekomendasi berbasis data dan konfigurasi yang dipilih pengguna. Perubahan pada dataset, nilai K, cluster sasaran, bobot AHP, atau tipe kriteria dapat menghasilkan ranking berbeda.

> **[POSISI GAMBAR 9.1 — Ringkasan Hasil Ranking]**  
> File: `docs/assets/screenshots/step06-hasil-ringkasan.png`  
> Isi yang harus terlihat: wilayah prioritas #1, nilai preferensi, dan ringkasan hasil utama.

> **[POSISI GAMBAR 9.2 — Tabel/Grafik Hasil Ranking]**  
> File: `docs/assets/screenshots/step06-hasil-tabel-grafik.png`  
> Isi yang harus terlihat: tabel peringkat lengkap, grafik Top 10 (jika ada), dan tombol "Cetak Hasil Ranking".

---

## 10. Penanganan Masalah

| Masalah | Kemungkinan Penyebab | Tindakan Pengguna |
|---|---|---|
| Muncul "Sesi analisis tidak ditemukan" | Sesi habis atau alur belum dimulai | Kembali ke Input Dataset dan mulai ulang analisis. |
| File dataset ditolak | Format bukan `.xlsx` atau struktur kolom tidak sesuai | Unduh template, sesuaikan kolom, lalu unggah ulang. |
| Tidak bisa lanjut ke TOPSIS | AHP belum konsisten (CR ≥ 0,10) | Perbaiki nilai perbandingan AHP dan uji ulang. |
| Tidak bisa masuk tahap tertentu | Tahap sebelumnya belum selesai | Selesaikan tahap sebelumnya sesuai urutan stepper. |
| Hasil ranking tidak muncul | TOPSIS belum dihitung atau sesi hilang | Jalankan Konfigurasi TOPSIS kembali. |
| Halaman tidak dapat diakses | Server sedang tidur/gangguan koneksi | Cek `/health`, tunggu beberapa saat, lalu muat ulang. |

> **[POSISI GAMBAR 10.1 — Contoh Pesan Error/Sesi Hilang]** *(opsional)*  
> File: `docs/assets/screenshots/error-sesi.png`  
> Isi yang harus terlihat: contoh pesan flash "Sesi analisis tidak ditemukan..." atau pesan error umum.

---

## 11. Glosarium

| Istilah | Penjelasan singkat |
|---|---|
| **AHP** | Metode pembobotan kriteria berdasarkan perbandingan berpasangan. |
| **Benefit** | Kriteria yang semakin besar nilainya semakin baik. |
| **Cost** | Kriteria yang semakin kecil nilainya semakin baik. |
| **CR (Consistency Ratio)** | Ukuran konsistensi matriks AHP; batas umum < 0,10. |
| **DBI** | Davies-Bouldin Index, metrik evaluasi cluster. |
| **Elbow/Inertia** | Pendekatan melihat penurunan inertia untuk membantu memilih K. |
| **K-Means** | Algoritma pengelompokan data ke K cluster. |
| **Silhouette Score** | Metrik kualitas pemisahan cluster. |
| **TOPSIS** | Metode perangkingan alternatif berdasarkan solusi ideal. |
| **Wilayah Sasaran** | Wilayah dari cluster yang dipilih untuk dihitung prioritasnya. |

---

## 12. Daftar Gambar yang Perlu Ditambahkan

Tambahkan file gambar ke folder `docs/assets/screenshots/`. Nama file di bawah ini disesuaikan dengan placeholder pada dokumen.

| No | Nama File | Penempatan | Wajib | Keterangan |
|---:|---|---|:---:|---|
| 1 | `cover.png` | Cover | Opsional | Sampul manual. |
| 2 | `alur-sistem.png` | Bab 1.3 | Opsional | Diagram alur 6 tahap. |
| 3 | `antarmuka-umum.png` | Bab 3.2 | Disarankan | Tampilan umum komponen UI. |
| 4 | `step01-input-dataset.png` | Bab 4.5 | Wajib | Halaman Input Dataset. |
| 5 | `step01-validasi-error.png` | Bab 4.5 | Opsional | Contoh pesan validasi. |
| 6 | `step02-evaluasi-tabel.png` | Bab 5.4 | Wajib | Tabel evaluasi K-Means. |
| 7 | `step02-evaluasi-grafik.png` | Bab 5.4 | Wajib | Grafik evaluasi K-Means. |
| 8 | `step02-pilih-k.png` | Bab 5.4 | Wajib | Form pilih K. |
| 9 | `step03-profil-cluster.png` | Bab 6.4 | Wajib | Halaman profil cluster. |
| 10 | `step03-cluster-terpilih.png` | Bab 6.4 | Opsional | Contoh cluster terpilih. |
| 11 | `step04-ahp-matriks.png` | Bab 7.5 | Wajib | Matriks AHP. |
| 12 | `step04-ahp-konsistensi.png` | Bab 7.5 | Wajib | Hasil konsistensi AHP. |
| 13 | `step05-topsis-kriteria.png` | Bab 8.5 | Wajib | Konfigurasi benefit/cost TOPSIS. |
| 14 | `step05-topsis-hitung.png` | Bab 8.5 | Opsional | Ringkasan/tombol hitung TOPSIS. |
| 15 | `step06-hasil-ringkasan.png` | Bab 9.4 | Wajib | Ringkasan hasil ranking. |
| 16 | `step06-hasil-tabel-grafik.png` | Bab 9.4 | Wajib | Tabel/grafik hasil ranking. |
| 17 | `error-sesi.png` | Bab 10 | Opsional | Contoh pesan error/sesi hilang. |

### Catatan Pengambilan Gambar

- Gunakan data bawaan agar contoh tampilan konsisten.
- Ambil screenshot dengan resolusi jelas (minimal lebar 1280px).
- Hindari menampilkan data sensitif yang tidak perlu.
- Gunakan nama file persis seperti tabel di atas agar mudah dipetakan.
- Jika nama file berbeda, perbarui juga path gambar di dokumen ini.