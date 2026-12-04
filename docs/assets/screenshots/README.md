# Panduan Gambar Manual Book

Tempatkan screenshot di folder ini agar referensi di `MANUAL_BOOK.md` muncul dengan benar.

## Daftar file yang dibutuhkan

| File | Digunakan di bab | Keterangan |
|------|------------------|------------|
| `step01-input-dataset.png` | Langkah 1 | Halaman Input Dataset (pilihan dataset bawaan / unggah + tombol lanjut) |
| `step02-evaluasi-cluster.png` | Langkah 2 | Halaman Evaluasi Cluster (tabel metrik K=2..5 + 3 grafik + pilihan K) |
| `step03-profil-cluster.png` | Langkah 3 | Halaman Profil Cluster (tabel profil, checkbox cluster, tombol tetapkan) |
| `step04-ahp.png` | Langkah 4 | Halaman AHP (matriks perbandingan, tombol hitung, hasil konsistensi CR) |
| `step05-topsis.png` | Langkah 5 | Halaman TOPSIS (review bobot, benefit/cost, daftar alternatif, tombol hitung) |
| `step06-hasil-ranking.png` | Langkah 6 | Halaman Hasil Ranking (grafik Top 10, bobot AHP, tabel lengkap) |
| `cover.png` | Cover | Sampul manual (opsional) |
| `alur-lengkap.png` | Bab 1 | Diagram alur enam tahap (opsional, bisa pakai teks saja) |

## Catatan untuk penambahan gambar

1. Ambil screenshot dari aplikasi yang berjalan di:
   ```
   https://nino27.pythonanywhere.com/
   ```
   atau dari localhost saat development.

2. Gunakan satu browser yang sama untuk semua screenshot agar tampilan konsisten.

3. Gunakan **dataset bawaan** (bukan unggahan pribadi) agar hasil yang ditampilkan bisa direproduksi siapa pun.

4. Simpan file dalam format PNG atau JPG dengan nama persis seperti tabel di atas.

5. Jika ingin menambahkan lebih banyak gambar, edit baris gambar di `MANUAL_BOOK.md` dan sesuaikan jalur file.

6. Jangan mengubah isi file lain di luar folder `docs/` kecuali Anda sengaja ingin memperbarui manual.
