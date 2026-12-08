"""Halaman Deteksi AI (YOLOv8) untuk SpaceChill."""
import csv
import os
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
import backend

try:
    import vision
    ERROR_VISION = None
except ImportError as galat:  # mis. opencv/pillow belum terpasang: halaman lain tetap jalan
    vision = None
    ERROR_VISION = galat

KUNCI_HASIL = "ai_hasil"  # kunci st.session_state untuk hasil deteksi terakhir
DETAIL = {"Standard (640 px)": 640, "High (960 px)": 960, "Max (1280 px)": 1280}
FOLDER_UJI = Path(__file__).resolve().parent / "data" / "uji_akurasi"

SAMPEL_UJI = [
    ("Sampel 1 · Kondisi Lengang (img_017 · 7 orang)", "img_017.jpg", 7),
    ("Sampel 2 · Kondisi Sedang (img_004 · 21 orang)", "img_004.jpg", 21),
    ("Sampel 3 · Kondisi Ramai (img_018 · 31 orang)", "img_018.jpg", 31),
    ("Sampel 4 · Kondisi Padat (img_001 · 101 orang)", "img_001.jpg", 101),
]

LABEL_AREA = {
    "Kantin Pacil": "Kantin Pacil",
    "Student Lounge 1": "Student Lounge Lt. 1",
    "Student Lounge 5": "Student Lounge Lt. 5",
}
LABEL_MODEL = {
    "Nano (fastest)": "YOLOv8 Nano (Paling Cepat)",
    "Small (balanced)": "YOLOv8 Small (Seimbang)",
    "Medium (most accurate)": "YOLOv8 Medium (Paling Akurat)",
}
LABEL_DETAIL = {
    "Standard (640 px)": "Standar (640 px)",
    "High (960 px)": "Tinggi (960 px)",
    "Max (1280 px)": "Maksimal (1280 px)",
}
STATUS_INFO = {
    "AVAILABLE": ("Lengang", "b-open"),
    "MODERATE": ("Cukup Ramai", "b-mod"),
    "FULL": ("Padat", "b-busy"),
}

KONFIG_BENCHMARK = [
    ("YOLOv8 Nano", 640, "hasil_yolov8n_640.csv", False),
    ("YOLOv8 Nano", 960, "hasil_yolov8n_960.csv", True),
    ("YOLOv8 Small", 640, "hasil_yolov8s_640.csv", False),
    ("YOLOv8 Small", 960, "hasil_yolov8s_960.csv", False),
    ("YOLOv8 Medium", 640, "hasil_yolov8m_640.csv", False),
    ("YOLOv8 Medium", 960, "hasil_yolov8m_960.csv", False),
]


class _BerkasSampel:
    """Pembungkus berkas gambar sampel uji agar antarmukanya sama dengan UploadedFile."""

    def __init__(self, path: Path, manual: int):
        self._path = path
        self.name = path.name
        self.manual = manual

    def getvalue(self) -> bytes:
        return self._path.read_bytes()


# ------------------------------------------------------------------ pemrosesan
def _proses_foto(berkas, opsi):
    h = vision.hitung_orang(berkas.getvalue(), **opsi)
    return {"jumlah": h.jumlah, "gambar": h.gambar, "waktu_ms": h.waktu_ms, "model": h.model, "mode": "Photo"}


def _proses_video(berkas, opsi, tiap_detik, maks):
    """Proses video per sampel frame. Hanya frame dengan hitungan TERTINGGI yang disimpan (hemat memori)."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(berkas.name).suffix or ".mp4") as tmp:
        tmp.write(berkas.getvalue())
        jalur = tmp.name
    detik, jumlah, total_ms, puncak = [], [], 0.0, None
    bar = st.progress(0.0)
    try:
        for sampel in vision.proses_video(jalur, tiap_detik=float(tiap_detik), maks_sampel=int(maks), **opsi):
            h = sampel["hasil"]
            detik.append(sampel["detik"])
            jumlah.append(h.jumlah)
            total_ms += h.waktu_ms
            if puncak is None or h.jumlah > puncak.jumlah:
                puncak = h
            bar.progress(min(1.0, len(jumlah) / maks))
    finally:
        os.unlink(jalur)  # video tidak disimpan (privasi)
        bar.empty()
    if not jumlah:
        raise ValueError("Tidak ada frame yang berhasil dibaca dari video ini.")
    ringkas = vision.ringkas_video(jumlah)
    return {"jumlah": ringkas["median"], "gambar": puncak.gambar, "waktu_ms": total_ms / len(jumlah),
            "model": puncak.model, "mode": "Video", "seri": jumlah, "detik": detik, "puncak": puncak.jumlah}


def _terapkan_ke_state(area, kapasitas, hasil):
    """Simpan hasil deteksi ke database dan perbarui data area di session_state."""
    ok = vision.hitung_okupansi(hasil["jumlah"], kapasitas)
    hasil.update(area=area, kapasitas=kapasitas, **ok)
    backend.add_report(
        area_name=area,
        occupancy=ok["persen"],
        tags=["AI Vision"],
        message=f"AI detected {hasil['jumlah']} people",
    )

    st.session_state[KUNCI_HASIL] = hasil

    areas = st.session_state.get("areas", {})
    if area in areas:
        areas[area]["pct"] = ok["persen"]

        waktu = datetime.now().strftime("%H:%M")
        pesan = (
            f"AI estimate: {hasil['jumlah']} people detected "
            f"({ok['persen']}% occupancy)"
        )

        areas[area]["pings"] = (
            [[waktu, pesan]] + areas[area]["pings"]
        )[:4]

        st.toast(f"Data {LABEL_AREA.get(area, area)} diperbarui ({ok['persen']}%)")


# ------------------------------------------------------------------ benchmark CSV
def _hitung_ringkas_csv(jalur_csv: Path):
    """Membaca CSV hasil uji akurasi dan menghitung metrik MAE, bias, akurasi <=2, dan rata-rata ms."""
    with jalur_csv.open(newline="", encoding="utf-8") as f:
        baris = list(csv.DictReader(f))
    if not baris:
        return None
    manual = [int(r["jumlah_manual"]) for r in baris]
    yolo = [int(r["jumlah_yolo"]) for r in baris]
    ms = [float(r["ms"]) for r in baris]
    selisih = [y - m for m, y in zip(manual, yolo)]
    n = len(selisih)
    return {
        "n": n,
        "mae": sum(abs(s) for s in selisih) / n,
        "bias": sum(selisih) / n,
        "dalam2": sum(abs(s) <= 2 for s in selisih) / n * 100,
        "ms": sum(ms) / n,
        "baris": list(zip(manual, yolo)),
    }


def _ringkas_kelompok(pasangan):
    """Kelompokkan hasil benchmark menurut tingkat keramaian manual."""
    aturan = [
        ("Sepi (<10 orang)", lambda m: m < 10),
        ("Sedang (10–24 orang)", lambda m: 10 <= m < 25),
        ("Ramai (>=25 orang)", lambda m: m >= 25),
    ]
    keluaran = []
    for label, pred in aturan:
        sub = [(m, y) for m, y in pasangan if pred(m)]
        if sub:
            sel = [y - m for m, y in sub]
            n = len(sel)
            keluaran.append({
                "label": label,
                "n": n,
                "mae": sum(abs(s) for s in sel) / n,
                "dalam2": sum(abs(s) <= 2 for s in sel) / n * 100,
            })
    return keluaran


def _panel_evaluasi():
    """Menampilkan hasil eksperimen evaluasi 6 konfigurasi YOLOv8 pada 31 foto uji."""
    hasil_model = []
    data_default = None
    for nama, res, fn, is_def in KONFIG_BENCHMARK:
        p = FOLDER_UJI / fn
        if not p.exists():
            continue
        r = _hitung_ringkas_csv(p)
        if not r:
            continue
        hasil_model.append((nama, res, is_def, r))
        if is_def:
            data_default = r

    if not hasil_model:
        return

    st.write("")
    st.markdown("""
<div class="page-head" style="margin-top:0.8rem; margin-bottom:0.9rem;">
<div class="kicker"><span class="k-dot"></span>EVALUASI EKSPERIMEN · 31 SAMPEL BERLABEL MANUAL</div>
<div class="eval-heading">Perbandingan Akurasi &amp; Kecepatan Model YOLOv8</div>
<p class="page-sub">Pengujian mandiri dilakukan terhadap 31 foto area kampus dan ruang publik untuk memilih konfigurasi yang paling seimbang antara akurasi dan waktu inferensi.</p>
</div>""", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown("""
<div class="metric-card">
<div class="metric-label">Konfigurasi Terpilih</div>
<div class="metric-val" style="font-size:1.3rem;">YOLOv8n · 960 px</div>
<div class="metric-sub">MAE terendah 9,03 orang dengan waktu inferensi rata-rata 148 ms/foto</div>
</div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
<div class="metric-card accent-red">
<div class="metric-label">Pengaruh Resolusi Input</div>
<div class="metric-val" style="font-size:1.3rem;">Galat Turun 36%</div>
<div class="metric-sub">Menaikkan resolusi 640 → 960 px menaikkan akurasi (≤2 org) dari 38,7% ke 58,1%</div>
</div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""
<div class="metric-card">
<div class="metric-label">Karakteristik Keramaian</div>
<div class="metric-val" style="font-size:1.3rem;">Konservatif saat Padat</div>
<div class="metric-sub">Akurat pada area sepi–sedang; cenderung undercount saat ≥25 orang karena oklusi</div>
</div>""", unsafe_allow_html=True)

    st.write("")
    kol_kiri, kol_kanan = st.columns([1.4, 1], gap="large")

    with kol_kiri:
        baris_html = []
        for nama, res, is_def, r in hasil_model:
            cls = ' class="row-active"' if is_def else ""
            tag = ' <span class="badge b-open" style="margin-left:4px;">Default</span>' if is_def else ""
            baris_html.append(
                f"<tr{cls}>"
                f"<td>{nama}{tag}</td>"
                f'<td class="mono-num">{res} px</td>'
                f'<td class="mono-num">{r["mae"]:.2f}</td>'
                f'<td class="mono-num">{r["bias"]:+.2f}</td>'
                f'<td class="mono-num">{r["dalam2"]:.1f}%</td>'
                f'<td class="mono-num">{r["ms"]:.0f} ms</td>'
                "</tr>"
            )
        st.markdown(
            '<div class="sc-card">'
            '<div class="panel-head"><div class="card-title">Benchmark 6 Konfigurasi Model</div>'
            '<span class="badge b-neutral">31 foto uji</span></div>'
            '<table class="eval-table">'
            '<thead><tr><th>Model</th><th>Resolusi</th><th>MAE</th><th>Bias</th><th>Selisih ≤2 Org</th><th>Waktu</th></tr></thead>'
            f'<tbody>{"".join(baris_html)}</tbody>'
            '</table>'
            '<div class="eval-note">MAE: rata-rata selisih absolut (orang) · Bias negatif berarti model menghitung lebih sedikit dari hitungan manual.</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    with kol_kanan:
        if data_default:
            kelompok = _ringkas_kelompok(data_default["baris"])
            kel_html = "".join(
                f"<tr><td>{k['label']}</td>"
                f'<td class="mono-num">{k["n"]} foto</td>'
                f'<td class="mono-num">{k["mae"]:.2f}</td>'
                f'<td class="mono-num">{k["dalam2"]:.0f}%</td></tr>'
                for k in kelompok
            )
            st.markdown(
                '<div class="sc-card">'
                '<div class="panel-head"><div class="card-title">Akurasi per Tingkat Kepadatan</div>'
                '<span class="badge b-neutral">YOLOv8n · 960 px</span></div>'
                '<table class="eval-table">'
                '<thead><tr><th>Kategori</th><th>Sampel</th><th>MAE</th><th>Selisih ≤2</th></tr></thead>'
                f'<tbody>{kel_html}</tbody>'
                '</table>'
                '<div class="eval-note">Pada kondisi ramai (≥25 orang), sebagian tubuh saling menutupi (oklusi) sehingga deteksi bersifat batas bawah yang aman.</div>'
                '</div>',
                unsafe_allow_html=True,
            )


# ------------------------------------------------------------------ tampilan
def _hud_menunggu():
    st.markdown("""
<div class="sc-card ai-empty">
<div class="ai-empty-title">Belum Ada Media yang Dianalisis</div>
<div class="ai-empty-sub">Pilih area pantauan serta sumber foto/sampel uji di atas, lalu klik <b>Jalankan Deteksi</b> untuk menghitung keterisian area.</div>
<div class="ai-empty-meta">Model bawaan: YOLOv8n (960 px) · Privasi: pemburaman kepala aktif secara bawaan</div>
</div>""", unsafe_allow_html=True)


def _tampilkan_hasil():
    h = st.session_state.get(KUNCI_HASIL)
    if h is None:
        _hud_menunggu()
        return
    with st.container(border=True):
        judul = "Frame Puncak Video" if h["mode"] == "Video" else "Hasil Deteksi Foto"
        nama_area = LABEL_AREA.get(h["area"], h["area"])
        st.markdown(
            f'<div class="card-kicker" style="margin-bottom:0.5rem;">{judul} · {nama_area} · {h["model"]}</div>',
            unsafe_allow_html=True,
        )
        st.image(h["gambar"])


def _panel_input():
    zona_hasil = st.container()  # diisi di akhir agar langsung menampilkan hasil pada run yang sama
    areas = st.session_state.get("areas", {})
    daftar_area = list(areas) or [
        "Kantin Pacil",
        "Student Lounge 1",
        "Student Lounge 5",
    ]

    c1, c2 = st.columns(2)
    with c1:
        area = st.selectbox(
            "Area pantauan",
            daftar_area,
            format_func=lambda x: LABEL_AREA.get(x, x),
        )
    with c2:
        mode = st.radio("Jenis media", ["Foto", "Video"], horizontal=True)

    with st.expander("Pengaturan deteksi lanjutan"):
        nama_tampil = st.selectbox(
            "Ukuran model YOLO",
            list(vision.MODEL_TERSEDIA),
            format_func=lambda x: LABEL_MODEL.get(x, x),
        )
        detail = st.selectbox(
            "Resolusi pemindaian",
            list(DETAIL),
            index=list(DETAIL.values()).index(vision.UKURAN_DEFAULT),
            format_func=lambda x: LABEL_DETAIL.get(x, x),
        )
        conf = st.slider("Batas keyakinan deteksi (confidence)", 0.10, 0.80, vision.CONF_DEFAULT, 0.05)
        kapasitas = st.number_input("Kapasitas kursi area ini", 1, 1000, int(vision.KAPASITAS_AREA.get(area.upper(), 50)))
        blur = st.toggle("Buramkan bagian kepala pada hasil gambar (privasi)", value=True)

    manual_gt = None
    if mode == "Foto":
        sampel_tersedia = [
            (lbl, FOLDER_UJI / "images" / fn, man)
            for lbl, fn, man in SAMPEL_UJI
            if (FOLDER_UJI / "images" / fn).exists()
        ]
        sumber = "Unggah foto sendiri"
        if sampel_tersedia:
            opsi_sumber = ["Unggah foto sendiri"] + [s[0] for s in sampel_tersedia]
            sumber = st.selectbox("Sumber foto (bisa langsung coba foto sampel)", opsi_sumber)

        if sumber == "Unggah foto sendiri":
            berkas = st.file_uploader("Unggah foto area (.jpg, .png)", type=["jpg", "jpeg", "png"], key="ai_foto")
        else:
            _, path_img, manual_gt = next(s for s in sampel_tersedia if s[0] == sumber)
            berkas = _BerkasSampel(path_img, manual_gt)
            st.caption(
                f"Sampel uji `{path_img.name}` siap dianalisis (hitungan manual sebenarnya: **{manual_gt} orang**). "
                "Klik **Jalankan Deteksi** di bawah."
            )
        tiap, maks = 2, 20
    else:
        berkas = st.file_uploader("Unggah rekaman video (.mp4, .mov, .avi)", type=["mp4", "mov", "avi"], key="ai_video")
        tiap = st.slider("Ambil sampel setiap (detik)", 1, 5, 2)
        maks = st.slider("Maksimal sampel frame", 5, 60, 20)

    if st.button("Jalankan Deteksi", key="btn_ai_run", type="primary", disabled=berkas is None) and berkas is not None:
        opsi = dict(nama_model=vision.MODEL_TERSEDIA[nama_tampil], conf=conf, ukuran=DETAIL[detail], blur_kepala=blur)
        try:
            with st.spinner("Menjalankan deteksi YOLOv8..."):
                hasil = _proses_foto(berkas, opsi) if mode == "Foto" else _proses_video(berkas, opsi, tiap, maks)
        except Exception as galat:  # batas UI: tampilkan pesan ramah, jangan biarkan halaman crash
            st.error(f"Gagal memproses media: {galat}")
        else:
            if manual_gt is not None:
                hasil["manual"] = manual_gt
            _terapkan_ke_state(area, int(kapasitas), hasil)

    with zona_hasil:
        _tampilkan_hasil()


def _panel_telemetri():
    h = st.session_state.get(KUNCI_HASIL)
    jumlah = f'{h["jumlah"]} orang' if h else "—"
    if h:
        lbl, cls = STATUS_INFO.get(h["status"], (h["status"], "b-neutral"))
        tag = f'<span class="badge {cls}">{lbl}</span>'
    else:
        tag = '<span class="badge b-neutral">Menunggu Input</span>'
    okupansi = f'{h["persen"]}%' if h else "—"
    ekstra = ""
    if h:
        ekstra = f'<br>{h["jumlah"]} orang dari kapasitas {h["kapasitas"]} kursi · {h["model"]} ({h["waktu_ms"]:.0f} ms)'
        if h.get("manual") is not None:
            selisih = h["jumlah"] - h["manual"]
            tanda = f"+{selisih}" if selisih > 0 else str(selisih)
            ekstra += f'<br>Hitungan manual (asli): {h["manual"]} orang (selisih {tanda})'
        if h["persen_asli"] > 100:
            ekstra += "<br>Melebihi kapasitas kursi (terdapat antrean/berdiri)"
    with st.container(border=True):
        st.markdown(f"""
<div class="card-title" style="margin-bottom:1rem;">Ringkasan Hasil Deteksi</div>
<div class="ai-stat-block">
<div class="ai-stat-label">Jumlah Orang Terdeteksi</div>
<div class="ai-stat-val accent-blue">{jumlah}</div>
</div>
<div class="ai-stat-block">
<div class="ai-stat-label">Estimasi Keterisian</div>
<div class="ai-stat-val">{okupansi}</div>
</div>
<div class="ai-stat-block">
<div class="ai-stat-label">Status Kepadatan</div>
<div style="margin-top:6px;">{tag}</div>
</div>
<div class="ai-tech-meta">
Acuan status: &lt;{vision.AMBANG_MODERATE}% Lengang · {vision.AMBANG_MODERATE}–{vision.AMBANG_FULL}% Cukup Ramai · &gt;{vision.AMBANG_FULL}% Padat<br>
Mesin deteksi: Ultralytics YOLOv8 + OpenCV{ekstra}
</div>""", unsafe_allow_html=True)
        if h and h.get("seri"):
            st.caption(f"Jumlah orang per frame sampel (puncak {h['puncak']} orang). Status akhir menggunakan nilai median.")
            st.line_chart(pd.DataFrame({"Jumlah Orang": h["seri"]}, index=h["detik"]))
        st.caption("Catatan: Estimasi dihitung dari jumlah orang yang terdeteksi kamera, bukan jumlah meja kosong secara langsung.")


def render_ai_page():
    st.markdown("""
<div class="page-head">
<div class="kicker"><span class="k-dot"></span>MODUL VISI KOMPUTER · YOLOv8</div>
<h1 class="page-title">Estimasi Kepadatan Area</h1>
<p class="page-sub">Unggah foto, video singkat, atau pilih foto sampel uji untuk menghitung jumlah orang dan memperbarui persentase keterisian kursi secara otomatis.</p>
</div>""", unsafe_allow_html=True)
    if vision is None:
        st.error(f"Modul AI belum siap: {ERROR_VISION}. Jalankan `pip install -r requirements.txt` di dalam venv.")
        return
    kiri, kanan = st.columns([2.05, 1], gap="large")
    with kiri:
        _panel_input()
    with kanan:  # dijalankan setelah kolom kiri agar ringkasan selalu memakai hasil terbaru
        _panel_telemetri()
    _panel_evaluasi()
