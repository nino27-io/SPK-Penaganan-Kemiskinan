---
title: SPK Kemiskinan Indonesia Timur
emoji: 🏔️
colorFrom: green
colorTo: pink
sdk: docker
app_port: 7860
pinned: false
---

# SPK Penanganan Kemiskinan Indonesia Timur

Sistem Pendukung Keputusan (SPK) untuk memprioritaskan wilayah penanganan kemiskinan di Indonesia Timur menggunakan hybrid method:
- **K-Means** untuk segmentasi wilayah berdasarkan karakteristik kemiskinan.
- **AHP (Analytical Hierarchy Process)** untuk pembobotan preferensi kriteria.
- **TOPSIS** untuk perangkingan prioritas wilayah dalam cluster sasaran.

## Fitur
- Input dataset default atau upload Excel.
- Evaluasi cluster K-Means (K=2..5) dengan metrik Silhouette, Davies-Bouldin, Inertia/Elbow.
- Profil cluster dan pemilihan cluster sasaran.
- Konfigurasi matriks perbandingan berpasangan AHP + uji konsistensi (CR < 0.10).
- Konfigurasi jenis kriteria TOPSIS (benefit/cost) dan perangkingan.
- Hasil ranking prioritas dengan visualisasi.

## Struktur Proyek
```text
.
├── data/                  # Dataset default & output eksperimen
├── src/                   # Logika inti SPK (AHP, K-Means, TOPSIS, dll.)
├── tests/                 # Unit tests
├── web/                   # Flask app (routes, templates, static, services)
├── config.py              # Konfigurasi Flask
├── run.py                 # Entry point
└── requirements.txt       # Dependensi Python
```

## Persyaratan
- Python 3.10+ (disarankan 3.12/3.14 sesuai environment)
- pip

## Instalasi
```bash
# 1. Clone repo
git clone https://github.com/nino27-io/SPK-Penaganan-Kemiskinan.git
cd SPK-Penaganan-Kemiskinan

# 2. Buat virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

# 3. Install dependensi
pip install -r requirements.txt

# 4. Konfigurasi environment
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
# Edit .env dan set SECRET_KEY yang kuat
```

## Menjalankan Aplikasi
```bash
python run.py
```
Aplikasi berjalan di `http://127.0.0.1:5000` (mode debug default di `run.py`).

## Menjalankan Test
```bash
python -m pytest -q
```

## Environment Variables
| Variable | Deskripsi | Default |
|---|---|---|
| `SECRET_KEY` | Kunci rahasia Flask session | `dev-key-spk-kemiskinan` (dev fallback, **ganti untuk production**) |

## Deployment gratis (Hugging Face Spaces — direkomendasikan)

`Dockerfile` dan metadata `sdk: docker` di bagian atas README ini dipakai Hugging Face Spaces.

Langkah:
1. Push repo ke GitHub.
2. Buka https://huggingface.co/new-space → pilih **Docker** SDK, Space **public**.
3. Hubungkan repo `https://github.com/nino27-io/SPK-Penaganan-Kemiskinan`, branch `master`.
4. Tambah environment variable `SECRET_KEY` (string acak).
5. Build otomatis berjalan; aplikasi tersedia di URL Space.

Space gratis tidur setelah ~48 jam tanpa kunjungan dan otomatis hidup saat dibuka.

## Catatan Keamanan & Deployment
- Jangan gunakan `SECRET_KEY` default di production.
- `run.py` menjalankan `debug=True`; nonaktifkan debug di production.
- Folder `instance/`, `__pycache__/`, `.env`, dan output runtime diabaikan oleh `.gitignore`.

## Lisensi
akmalwashiatul08@gmail.com - alvinmaulanamks@gmail.com - ilminur528@gmail.com
