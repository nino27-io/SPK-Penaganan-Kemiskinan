# Deploy ke PythonAnywhere (Gratis — Beginner)

## File yang diperlukan di PythonAnywhere

Clone repo sudah cukup. Isi repo yang **dipakai saat runtime**:

```
config.py
wsgi.py
run.py
requirements.txt
web/            -> __init__.py, routes.py, models.py, services/, templates/, static/
src/            -> semua modul AHP, clustering, TOPSIS, sensitivity, preprocessing
data/           -> data_kemiskinan_kabupaten_kota_indonesia_timur.xlsx
```

File yang **tidak perlu** di-upload / tidak dipakai runtime:

```
.venv/, venv/       -> dibuat ulang di PythonAnywhere
tests/              -> hanya untuk lokal
instance/, *.db     -> dibuat otomatis saat startup (sudah diperbaiki di web/__init__.py)
outputs/, uploads/  -> dibuat otomatis saat startup
api/, vercel.json   -> khusus Vercel
Dockerfile          -> khusus HF Spaces
README*.md          -> dokumentasi
.git/               -> tetap ada karena clone via git, tidak masalah
```

Ukuran source < 5 MB. Dependensi setelah `pip install --no-cache-dir` ≈ 288 MB, masih di bawah kuota disk 512 MB gratis.

## Langkah dari dashboard PythonAnywhere (user: nino27)

### 1. Bash console

```bash
cd ~
git clone https://github.com/nino27-io/SPK-Penaganan-Kemiskinan.git
cd SPK-Penaganan-Kemiskinan
git pull origin master
python3.10 -m venv venv
source venv/bin/activate
pip install --no-cache-dir -r requirements.txt
```

Versi Python venv **harus sama** dengan versi yang dipilih di tab Web.

### 2. Tab Web → Add a new web app

- Pilih **Manual configuration**, bukan Flask.
- Pilih **Python 3.10**.

### 3. Konfigurasi

- **Source code**: `/home/nino27/SPK-Penaganan-Kemiskinan`
- **Working directory**: `/home/nino27/SPK-Penaganan-Kemiskinan`
- **Virtualenv**: `/home/nino27/SPK-Penaganan-Kemiskinan/venv`
- **WSGI configuration file** (`/var/www/nino27_pythonanywhere_com_wsgi.py`), isi:

```python
import sys

path = '/home/nino27/SPK-Penaganan-Kemiskinan'
if path not in sys.path:
    sys.path.insert(0, path)

from wsgi import app as application
```

### 4. Environment variable

Tab Web → **Environment variables**:

```
SECRET_KEY = <string-acak-panjang>
```

### 5. Reload

Klik **Reload nino27.pythonanywhere.com**, lalu buka:

```
https://nino27.pythonanywhere.com/health
```

Harus balas:

```json
{"message":"SPK Kemiskinan berjalan dengan baik.","status":"success"}
```

Lalu uji alur penuh: Input Dataset → Evaluasi Cluster → Profil Cluster → AHP → TOPSIS → Hasil Ranking.

## Jika masih error

Buka tab **Web → Logs → Error log**. Penyebab umum:

| Error | Fix |
|---|---|
| `unable to open database file` | Pull commit `7e6cfc0` (`git pull origin master`), lalu Reload |
| `No module named 'flask'` | Virtualenv path salah, atau versi Python beda. Buat ulang venv |
| `No module named 'src'` | Source code / Working directory salah |
| `template not found` | Clone repo belum lengkap; jalankan `git pull origin master` |

## Batas paket gratis (Beginner)

- Web app **tidak tidur** otomatis; siapa pun bisa buka kapan saja.
- Akun perlu login ke dashboard minimal sekali per ~3 bulan agar tetap aktif.
- Kuota CPU ≈ 100 detik/hari. Cukup untuk demo (satu alur penuh ≈ 1–3 detik CPU).
- Tidak ada kartu kredit, tidak ada domain custom; alamat `nino27.pythonanywhere.com`.
