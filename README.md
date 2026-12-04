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
├── data/                              # Dataset bawaan & output eksperimen
│   ├── data_kemiskinan_..._timur.xlsx # Dataset default (sumber data)
│   ├── eksperimen_lengkap.ipynb       # Notebook eksperimen awal
│   ├── hasil_ranking_topsis.csv       # Output eksperimen
│   └── hasil_ranking_topsis.xlsx      # Output eksperimen
├── src/                               # Logika inti SPK (pure Python, tanpa framework)
│   ├── data_loader.py                 #   Memuat & memvalidasi dataset
│   ├── preprocessing.py               #   Normalisasi Min-Max
│   ├── clustering.py                  #   Evaluasi K-Means (K=2..5)
│   ├── cluster_analysis.py            #   Profil cluster & seleksi kerentanan
│   ├── ahp.py                         #   Pembobotan AHP + uji konsistensi
│   ├── topsis.py                      #   Perhitungan ranking TOPSIS
│   ├── sensitivity.py                 #   Analisis sensitivitas bobot & orientasi
│   ├── reporting.py                   #   Ringkasan hasil per cluster
│   └── pipeline.py                    #   Orkestrasi seluruh tahap (untuk eksperimen)
├── web/                               # Aplikasi Flask (antarmuka pengguna)
│   ├── __init__.py                    #   Application factory (create_app)
│   ├── routes.py                      #   Blueprint rute + stepper 6 tahap
│   ├── models.py                      #   (Kosong, siap model SQLAlchemy)
│   ├── services/
│   │   └── spk_service.py             #   State workflow in-memory + jembatan ke src/
│   ├── templates/                     #   Jinja2 (9 halaman + base)
│   └── static/
│       ├── css/                       #   style.css, workflow.css
│       └── images/                    #   logo.svg, Info.png
├── tests/                             # Unit test (pytest, 29 test)
├── config.py                          # Konfigurasi Flask (SECRET_KEY, SQLite, dll.)
├── run.py                             # Entry point lokal (debug)
├── wsgi.py                            # Entry point WSGI (PythonAnywhere)
├── requirements.txt                   # Dependensi runtime
├── .env.example                       # Template SECRET_KEY untuk dev
├── .gitignore                         # Aturan file yang diabaikan Git
├── DEPLOY_PYTHONANYWHERE.md           # Panduan deploy PythonAnywhere
└── README.md                          # Dokumen ini
```

## Arsitektur Aplikasi

Aplikasi memakai pola **layered architecture** dengan pemisahan tegas antara logika dan presentasi:

| Lapisan | Lokasi | Tanggung jawab |
|---|---|---|
| Presentasi | `web/templates`, `web/static` | Tampilan Jinja2, CSS, interaksi klien |
| Rute | `web/routes.py` | Menerima request, validasi input, flash, redirect |
| Layanan | `web/services/spk_service.py` | Menyimpan state workflow in-memory, menjembatani rute ke `src/` |
| Logika | `src/` | Perhitungan AHP, K-Means, TOPSIS, sensitivitas (tanpa Flask) |
| Data | `data/`, `instance/` | Dataset Excel, SQLite runtime, file upload |

Alur data satu arah:

```text
Upload/Pilih Dataset → src/data_loader → src/preprocessing → src/clustering
      → src/cluster_analysis → src/ahp → src/topsis → web/routes → templates
```

Catatan arsitektur:

- `src/` tidak mengimpor Flask sehingga dapat diuji terpisah (lihat `tests/`).
- State analisis disimpan di `_WORKFLOWS` (memori proses), sehingga deployment harus berjalan satu proses (PythonAnywhere memakai uWSGI dengan worker tunggal).
- `instance/` dan `outputs/` dibuat otomatis saat aplikasi start dan tidak dilacak Git.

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
