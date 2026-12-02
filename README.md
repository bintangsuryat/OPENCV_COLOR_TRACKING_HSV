# HSV Color Tracking

Program kalibrasi warna HSV dengan deteksi centroid dan bounding box untuk OpenCV.

## Fitur

- ✅ Trackbar kalibrasi HSV interaktif
- ✅ 3 window: Original | Mask | Result
- ✅ Bounding box + centroid di tengah bounding box
- ✅ Centroid ditampilkan di **kedua** window (Original dan Result)
- ✅ Indikator FPS real-time (hitung siklus komputasi: kamera → resize → HSV → mask → contour → centroid)
- ✅ Simpan ke `hsv_calibration.json` (otomatis di folder that script)
- ✅ Compatibel OpenCV 4.5+ / 5.x

## Persyaratan

| Item | Requirement |
|------|-------------|
| Python | **3.7+** |
| OpenCV | **cv2** (4.5+ / 5.x) |
| NumPy | **numpy** (1.19+) |

---

## Instalasi Library

### Windows (VS Code + Command Palette)

1. Buka VS Code
2. Buka Command Palette (`Ctrl+Shift+P`)
3. Pilih **Python: Select Interpreter**
4. Pilih Python 3.7+ yang terinstall

**Instal library:**
- Jalankan terminal di VS Code (`Ctrl+` ` ` atau **Terminal → New Terminal**)
- Atau buka PowerShell / CMD biasa

```bash
pip install opencv-python mediapipe numpy
```

**Verifikasi instalasi:**
```bash
python -c "import cv2; print(cv2.__version__)"
```
Output: `5.0.0` (atau versi lain, pastikan ≥4.5)

### Ubuntu (VS Code + Terminal)

**1. Buka VS Code:**
```bash
code .
```

**2. Install Python 3 (jika belum):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-dev
```

**3. Install library:**
```bash
pip3 install --break-system-packages opencv-python numpy
```

**Atau pakai venv (recommended di VS Code):**
```bash
# Buat virtual environment
python3 -m venv venv

# Aktifkan (Ubuntu/Linux)
source venv/bin/activate

# Install library
pip install opencv-python numpy
```

---

## Cara Menjalankan

### Langkah 1: Pastikan folder benar

Pastikan Anda berada di folder program:
```bash
cd color_tracking_hsv
```

### Langkah 2: Jalankan program

```bash
python hsv_calibration.py
```

atau:
```bash
python3 hsv_calibration.py
```

### Output Awal

```
Loaded hsv_calibration.json
Controls: s=save  r=reset  q=quit
```

---

## Kontrol Program

| Tombol | Fungsi |
|--------|--------|
| **s** | Simpan nilai HSV saat ini ke `hsv_calibration.json` |
| **r** | Reset ke nilai default (`h_min=0, h_max=179, ...`) |
| **q** atau **ESC** | Keluar dari program |

---

## Struktur Folder

```
color_tracking_hsv/
├── hsv_calibration.py   # Main program
├── hsv_calibration.json # Hasil save (otomatis dibuat, bisa di-edit manual)
└── README.md            # Dokumentasi ini
```

---

## Penggunaan

### 1. Arsipkalibrasi Warna

**Langkah:**
1. Jalankan program
2. Geser trackbar di window `Calibration` hingga object warna yang ingin dideteksi terlihat di window `Result` (putih hijau)
3. Tekan `s` untuk menimpan

Contoh kalibrasi:
```json
{
  "h_min": 20,
  "h_max": 40,
  "s_min": 100,
  "s_max": 255,
  "v_min": 100,
  "v_max": 255
}
```

### 2. Penggunaan di Program Lain

Copy nilai dari `hsv_calibration.json` ke program specific Anda:

```python
import json

with open("hsv_calibration.json") as f:
    hsv = json.load(f)

lower = np.array([hsv["h_min"], hsv["s_min"], hsv["v_min"]])
upper = np.array([hsv["h_max"], hsv["s_max"], hsv["v_max"]])
mask = cv2.inRange(hsv_frame, lower, upper)
```

---

## Troubleshooting

### Masalah 1: ImportError: DLL load failed

**Error:**
```
ImportError:DLL load failed while importing cv2: The specified module could not be found
```

**Solusi (Windows):**
Download rebuilt wheels dari dukungan Python:
```bash
pip uninstall opencv-python
pip install opencv-contrib-python
```

### Masalah 2: `cv2` tidak ditemukan

**Solusi:**
Install OpenCV:
```bash
pip install opencv-python
# atau untuk Ubuntu
pip3 install opencv-python --break-system-packages
```

### Masalah 3: Tidak ada kamera (No camera)

**Solusi:**
- Windows: Pastikan kamera terdeteksi (`cmake -p`)
- Ubuntu: Berikan akses kamera (`sudo usermod -aG video $USER`), lalu restart

### Masalah 4: Tidak ada output FPS / FPS NaN

**Solusi:**
Pastikan `time` module terinstall (built-in Python, tidak perlu install):
```bash
pip show time
```

---

## Kompatibilitas

| OS | Python | Status |
|----|--------|--------|
| Windows | 3.7+ | ✅ Support |
| Ubuntu Linux | 3.7+ | ✅ Support |
| macOS | 3.7+ | ✅ Support (kamera tambahan perlu -i 0) |

---

## Fitur Penting Kode

### 1. FPS Real-Time

FPS dihitung menggunakan EMA (Exponential Smoothing):

```
dt = time.perf_counter() - prev_time
fps = 1.0 / dt              # FPS instan per frame
fps_smoothed = 0.9 * fps_smoothed + 0.1 * fps   # EMA α = 0.1
```

Aplikasi untuk mengukur performa rendering (kamera + OpenCV processing).

### 2. Centroid di Tengah Bounding Box

```python
x, y, w, h = cv2.boundingRect(contour)
cx, cy = x + w // 2, y + h // 2  # Tengah bounding box
```

Drawing di `small` (Original) dan `result` (Mask visualization).

### 3. Persistensi Data

File JSON dibuat otomatis saat tekan `s`, atau bisa disalin ke folder lain/nama file berbeda:

```bash
copy hsv_calibration.json kalibrasi_manual.json  # Windows
cp hsv_calibration.json kalibrasi_manual.json   # Ubuntu
```

---

## Referensi OpenCV

- Trackbar: `cv2.createTrackbar()`, `cv2.getTrackbarPos()`
- Contour: `cv2.findContours()`, `cv2.contourArea()`, `cv2.boundingRect()`
- Centroid: `cv2.moments()`, `M["m10"] / M["m00"]`
- Color: `cv2.inRange()`, `cv2.cvtColor()`, `cv2.COLOR_BGR2HSV`

---

## Copyright & License

Dibuat dengan Claude Code.

Program boleh digunakan untuk tujuan pendidikan dan komersial.