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
├── run.py                 # Entry point lokal
├── wsgi.py                # Entry point WSGI (PythonAnywhere)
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

## Deployment gratis (PythonAnywhere)

Aplikasi di-hosting di [PythonAnywhere](https://www.pythonanywhere.com) tier gratis (Beginner).
Tidak perlu kartu kredit; web app tersedia terus-menerus di `nino27.pythonanywhere.com`.

Cara deploy (panduan lengkap: `DEPLOY_PYTHONANYWHERE.md`):

1. Clone repo di PythonAnywhere Bash.
2. Buat venv, `pip install --no-cache-dir -r requirements.txt`.
3. Tab Web → Manual configuration → pilih versi Python sesuai venv.
4. Set Source code, Working directory, dan Virtualenv ke path repo.
5. Edit WSGI file: `from wsgi import app as application` + atur `SECRET_KEY` di `os.environ`.
6. Klik **Reload** di tab Web.

Catatan: web app perlu `git pull` manual setelah setiap push, lalu **Reload** di dashboard.

## Catatan Keamanan & Deployment
- Jangan gunakan `SECRET_KEY` default di production.
- `run.py` menjalankan `debug=True`; nonaktifkan debug di production.
- Folder `instance/`, `__pycache__/`, `.env`, dan output runtime diabaikan oleh `.gitignore`.

## Lisensi
akmalwashiatul08@gmail.com - alvinmaulanamks@gmail.com - ilminur528@gmail.com
