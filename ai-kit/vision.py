"""Modul AI Vision: menghitung orang dengan YOLOv8 (model pretrained) lalu mengubahnya jadi status keramaian.

PROTOTIPE/SIMULASI: foto atau video direkam sendiri, BUKAN CCTV kampus.
Modul ini sengaja TIDAK mengimpor streamlit, sehingga bisa dites dan dipakai oleh skrip evaluasi.
Ultralytics YOLO berlisensi AGPL-3.0 (cantumkan di README).
"""
import io
import statistics
import time
from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageOps

# ------------------------------------------------------------------ konfigurasi
MODEL_TERSEDIA = {
    "Nano (fastest)": "yolov8n.pt",
    "Small (balanced)": "yolov8s.pt",
    "Medium (most accurate)": "yolov8m.pt",
}
MODEL_DEFAULT = "yolov8n.pt"
KELAS_PERSON = 0          # di dataset COCO, kelas 0 = person
CONF_DEFAULT = 0.30       # ambang keyakinan; lebih rendah = lebih banyak terdeteksi tapi lebih banyak salah
UKURAN_DEFAULT = 640      # sisi input YOLO (px); 960/1280 lebih teliti untuk orang kecil/jauh tapi lebih lambat
MAKS_SISI_GAMBAR = 1920   # foto HP yang lebih besar diperkecil dulu supaya tidak buang waktu

# TODO: ukur kapasitas kursi ASLI (hitung manual) lalu ganti angka PLACEHOLDER ini.
KAPASITAS_AREA = {
    "KANTIN PACIL": 120,
    "STUDENT LOUNGE 1": 40,
    "STUDENT LOUNGE 5": 40
}

# Status berdasarkan okupansi (persen) = orang / kapasitas kursi * 100
AMBANG_MODERATE = 40      # < 40%        -> AVAILABLE
AMBANG_FULL = 80          # 40% - 80%    -> MODERATE ; > 80% -> FULL

WARNA_KOTAK_BGR = (232, 201, 53)  # cyan tema Obsidian (RGB 53,201,232), urutan BGR untuk OpenCV
BAGIAN_KEPALA = 0.28              # bagian atas kotak orang yang di-blur untuk privasi


@dataclass
class HasilDeteksi:
    jumlah: int
    kotak: list = field(default_factory=list)  # [(x1, y1, x2, y2, conf), ...]
    gambar: object = None                       # ndarray RGB beranotasi, siap untuk st.image()
    waktu_ms: float = 0.0
    model: str = MODEL_DEFAULT


# ------------------------------------------------------------------ model
_cache_model = {}


def muat_model(nama=MODEL_DEFAULT):
    """Muat model sekali saja per nama (lazy: torch/ultralytics baru diimpor saat dibutuhkan).

    Pertama kali dipakai, bobot model diunduh otomatis (butuh internet), lalu tersimpan di laptop.
    """
    if nama not in _cache_model:
        from ultralytics import YOLO
        _cache_model[nama] = YOLO(nama)
    return _cache_model[nama]


# ------------------------------------------------------------------ gambar
def muat_gambar(sumber):
    """path | bytes | PIL.Image | ndarray(BGR) -> ndarray BGR.

    Foto dari HP diputar sesuai metadata EXIF, kalau tidak orang akan tampak miring dan akurasi turun.
    """
    if isinstance(sumber, np.ndarray):
        return sumber
    try:
        if isinstance(sumber, Image.Image):
            gambar = sumber
        elif isinstance(sumber, (bytes, bytearray)):
            gambar = Image.open(io.BytesIO(sumber))
        else:
            gambar = Image.open(sumber)
        gambar = ImageOps.exif_transpose(gambar).convert("RGB")
    except (OSError, ValueError) as galat:  # file tidak ada / rusak / bukan gambar
        raise ValueError(f"Gambar tidak bisa dibaca: {galat}") from galat
    return cv2.cvtColor(np.array(gambar), cv2.COLOR_RGB2BGR)


def perkecil(frame, maks_sisi=MAKS_SISI_GAMBAR):
    """Perkecil gambar bila sisi terpanjangnya melebihi maks_sisi (rasio dijaga)."""
    tinggi, lebar = frame.shape[:2]
    skala = maks_sisi / max(tinggi, lebar)
    if skala >= 1:
        return frame
    return cv2.resize(frame, (round(lebar * skala), round(tinggi * skala)), interpolation=cv2.INTER_AREA)


def gambar_anotasi(frame_bgr, kotak, blur_kepala=False):
    """Gambar kotak deteksi (dan opsional blur kepala untuk privasi). Mengembalikan ndarray RGB."""
    out = frame_bgr.copy()
    tinggi, lebar = out.shape[:2]
    valid = []
    for x1, y1, x2, y2, _conf in kotak:
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(lebar - 1, int(x2)), min(tinggi - 1, int(y2))
        if x2 > x1 and y2 > y1:
            valid.append((x1, y1, x2, y2))
    if blur_kepala:  # blur SEMUA dulu, baru gambar kotak, supaya garis kotak tidak ikut kabur
        for x1, y1, x2, y2 in valid:
            y_kepala = min(y2, y1 + max(1, int((y2 - y1) * BAGIAN_KEPALA)))
            roi = out[y1:y_kepala, x1:x2]
            k = max(3, (min(roi.shape[:2]) // 2) | 1)  # ukuran kernel harus ganjil
            out[y1:y_kepala, x1:x2] = cv2.GaussianBlur(roi, (k, k), 0)
    for x1, y1, x2, y2 in valid:
        cv2.rectangle(out, (x1, y1), (x2, y2), WARNA_KOTAK_BGR, 2)
    cv2.rectangle(out, (0, 0), (200, 40), (18, 11, 8), -1)  # lencana hitungan di pojok kiri atas
    cv2.putText(out, f"PERSON: {len(valid)}", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                WARNA_KOTAK_BGR, 2, cv2.LINE_AA)
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB)


# ------------------------------------------------------------------ deteksi
def hitung_orang(sumber, nama_model=MODEL_DEFAULT, conf=CONF_DEFAULT, ukuran=UKURAN_DEFAULT, blur_kepala=False):
    """Hitung orang pada satu gambar. `sumber` boleh path, bytes, PIL.Image, atau ndarray BGR."""
    frame = perkecil(muat_gambar(sumber))
    model = muat_model(nama_model)
    mulai = time.perf_counter()
    hasil = model.predict(frame, classes=[KELAS_PERSON], conf=conf, imgsz=ukuran, verbose=False)[0]
    waktu_ms = (time.perf_counter() - mulai) * 1000
    xyxy = hasil.boxes.xyxy.cpu().numpy()
    skor = hasil.boxes.conf.cpu().numpy()
    kotak = [(float(a), float(b), float(c), float(d), float(s)) for (a, b, c, d), s in zip(xyxy, skor)]
    return HasilDeteksi(len(kotak), kotak, gambar_anotasi(frame, kotak, blur_kepala), waktu_ms, nama_model)


def proses_video(path_video, tiap_detik=2.0, maks_sampel=60, **opsi):
    """Generator: ambil 1 frame tiap `tiap_detik` detik lalu hitung orangnya.

    Menghasilkan dict(detik, hasil=HasilDeteksi). `opsi` diteruskan ke hitung_orang().
    """
    cap = cv2.VideoCapture(str(path_video))
    if not cap.isOpened():
        raise ValueError(f"Video tidak bisa dibuka: {path_video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    langkah = max(1, int(round(fps * tiap_detik)))
    nomor, sampel = 0, 0
    try:
        while sampel < maks_sampel:
            if not cap.grab():            # grab() lebih cepat daripada read() untuk frame yang dilewati
                break
            if nomor % langkah == 0:
                ok, frame = cap.retrieve()
                if ok:
                    yield {"detik": round(nomor / fps, 1), "hasil": hitung_orang(frame, **opsi)}
                    sampel += 1
            nomor += 1
    finally:
        cap.release()


def ringkas_video(daftar_jumlah):
    """Satu angka perwakilan dari banyak frame. Median tahan terhadap frame yang meleset."""
    if not daftar_jumlah:
        raise ValueError("daftar_jumlah kosong")
    return {"median": int(round(statistics.median(daftar_jumlah))),
            "maks": max(daftar_jumlah),
            "rata": sum(daftar_jumlah) / len(daftar_jumlah)}


# ------------------------------------------------------------------ status keramaian
def hitung_okupansi(jumlah, kapasitas):
    """Okupansi (%) dan status AVAILABLE / MODERATE / FULL (sama dengan istilah di app.py).

    Status dihitung dari persen yang dibulatkan, supaya angka yang tampil dan statusnya selalu konsisten.
    persen dibatasi 0-100 untuk bar di UI; persen_asli bisa >100 (orang berdiri/antre).
    """
    if kapasitas <= 0:
        raise ValueError("Kapasitas harus > 0")
    asli = round(jumlah / kapasitas * 100)
    persen = max(0, min(100, asli))
    if persen < AMBANG_MODERATE:
        status = "AVAILABLE"
    elif persen <= AMBANG_FULL:
        status = "MODERATE"
    else:
        status = "FULL"
    return {"persen": persen, "persen_asli": asli, "status": status}
