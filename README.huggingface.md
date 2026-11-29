---
title: SPK Kemiskinan Indonesia Timur
emoji: 🏔️
colorFrom: green
colorTo: pink
sdk: docker
app_port: 7860
pinned: false
---

# SPK Kemiskinan Indonesia Timur

Sistem Pendukung Keputusan (SPK) untuk memprioritaskan wilayah penanganan kemiskinan di Indonesia Timur menggunakan hybrid method K-Means + AHP + TOPSIS.

Dikerjakan dengan Flask dan di-deploy sebagai Docker Space di Hugging Face.

## Cara pakai
1. Buka aplikasi (akan aktif kembali otomatis setelah dikunjungi jika sebelumnya tidur).
2. Masuk melalui **Input Dataset** (pilih dataset bawaan atau unggah Excel `.xlsx`).
3. Lanjutkan **Evaluasi Cluster** → pilih K.
4. **Profil Cluster** → pilih cluster yang menjadi alternatif TOPSIS.
5. **Konfigurasi AHP & TOPSIS** → atur bobot & jenis kriteria, lalu hitung.
6. **Hasil Ranking** → lihat peringkat prioritas wilayah.

## Catatan deployment gratis
- Space gratis akan tidur setelah 48 jam tanpa kunjungan dan akan hidup kembali otomatis saat dibuka.
- State alur analisis disimpan di memori container selama Space aktif.
