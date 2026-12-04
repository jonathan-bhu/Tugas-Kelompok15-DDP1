"""Halaman AI VISION untuk app.py, bergaya Obsidian Tech (memakai kelas CSS yang sudah ada di app.py).

Cara memasang di app.py (cukup SEKALI, dilakukan pemilik app.py), ganti seluruh isi blok AI VISION:

    elif st.session_state.page == "AI VISION":
        from ai_page import render_ai_page
        render_ai_page()

Hasil deteksi langsung memperbarui st.session_state.area_umum[<area>], jadi halaman OVERVIEW dan
PUBLIC AREAS ikut berubah. Kalau nanti ada database.py, cukup ganti isi `_terapkan_ke_state()`.
Prototipe: unggahan TIDAK disimpan ke disk (video hanya sementara untuk dibaca OpenCV).
"""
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
TAG_STATUS = {"AVAILABLE": "tag-available", "MODERATE": "tag-moderate", "FULL": "tag-occupied"}
DETAIL = {"Standard (640 px)": 640, "High (960 px)": 960, "Max (1280 px)": 1280}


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
        raise ValueError("No frames could be read from this video.")
    ringkas = vision.ringkas_video(jumlah)
    return {"jumlah": ringkas["median"], "gambar": puncak.gambar, "waktu_ms": total_ms / len(jumlah),
            "model": puncak.model, "mode": "Video", "seri": jumlah, "detik": detik, "puncak": puncak.jumlah}


def _terapkan_ke_state(area, kapasitas, hasil):
    """Save AI results and update the matching public-area card."""
    ok = vision.hitung_okupansi(hasil["jumlah"], kapasitas)
    hasil.update(area=area, kapasitas=kapasitas, **ok)
    # Simpan hasil AI Vision ke database
    backend.add_report(
        area_name=area,
        occupancy=ok["persen"],
        tags=["AI Vision"],
        message=f"AI detected {hasil['jumlah']} people"
    )

    # Keep the complete AI result for the AI Vision telemetry panel.
    st.session_state[KUNCI_HASIL] = hasil

    # Update the shared public-area data used by app.py.
    areas = st.session_state.get("areas", {})

    if area in areas:
        areas[area]["pct"] = ok["persen"]

        waktu = datetime.now().strftime("%H:%M")
        pesan = (
            f"AI estimate: {hasil['jumlah']} people detected "
            f"({ok['persen']}% occupancy)"
        )

        # Add the newest AI estimate without deleting previous pings.
        areas[area]["pings"] = (
            [[waktu, pesan]] + areas[area]["pings"]
        )[:4]

        st.toast(
            f"{area} updated to {ok['status']} by AI Vision",
            icon="🤖"
        )


# ------------------------------------------------------------------ tampilan
def _hud_menunggu():
    st.markdown(f"""
<div class="ai-viewport">
<div style="display:flex; justify-content:space-between; font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:#35C9E8;">
<span>CAM_01 // PROTOTYPE_FEED</span><span>GRID OVERLAY: ON</span>
</div>
<div class="hud-box">
<div style="font-family:'JetBrains Mono',monospace; font-size:0.76rem; color:#35C9E8; letter-spacing:0.14em; margin-bottom:0.5rem;">[ AWAITING VISUAL INPUT ]</div>
<div style="font-size:0.88rem; color:#8290A5;">Upload a snapshot or a short video below, then run YOLOv8 person detection to estimate crowd density.</div>
</div>
<div style="display:flex; justify-content:space-between; font-family:'JetBrains Mono',monospace; font-size:0.7rem; color:#8290A5;">
<span>MODEL: {vision.MODEL_DEFAULT.upper()} (ON DEMAND)</span><span>CLASS FILTER: PERSON [0]</span><span>RES: AUTO</span>
</div>
</div>""", unsafe_allow_html=True)


def _tampilkan_hasil():
    h = st.session_state.get(KUNCI_HASIL)
    if h is None:
        _hud_menunggu()
        return
    with st.container(border=True):
        judul = "PEAK FRAME" if h["mode"] == "Video" else "DETECTION OUTPUT"
        st.markdown(f'<div class="dir-sub" style="margin-bottom:0.6rem;">{judul} // {h["area"]} // '
                    f'{h["model"].upper()}</div>', unsafe_allow_html=True)
        st.image(h["gambar"])


def _panel_input():
    zona_hasil = st.container()  # diisi di AKHIR, supaya memakai hasil dari klik pada run ini juga
    # areas = st.session_state.get("areas", {})
    areas = st.session_state.get("areas", {})
    daftar_area = list(areas) or [
        "Kantin Pacil",
        "Student Lounge 1",
        "Student Lounge 5",
    ]

    c1, c2 = st.columns(2)
    with c1:
        area = st.selectbox("Monitored area", daftar_area)
    with c2:
        mode = st.radio("Input type", ["Photo", "Video"], horizontal=True)

    with st.expander("Detection settings"):
        nama_tampil = st.selectbox("Model", list(vision.MODEL_TERSEDIA))
        detail = st.selectbox(
            "Detail level",
            list(DETAIL),
            index=list(DETAIL.values()).index(vision.UKURAN_DEFAULT),
        )
        conf = st.slider("Confidence threshold", 0.10, 0.80, vision.CONF_DEFAULT, 0.05)
        kapasitas = st.number_input("Seat capacity of this area", 1, 1000, int(vision.KAPASITAS_AREA.get(area.upper(), 50)))
        blur = st.toggle("Blur heads in output (privacy)", value=True)

    if mode == "Photo":
        berkas = st.file_uploader("Input snapshot", type=["jpg", "jpeg", "png"], key="ai_foto")
        tiap, maks = 2, 20
    else:
        berkas = st.file_uploader("Input video", type=["mp4", "mov", "avi"], key="ai_video")
        tiap = st.slider("Sample one frame every (seconds)", 1, 5, 2)
        maks = st.slider("Maximum frames", 5, 60, 20)

    if st.button("RUN DETECTION", key="btn_ai_run", disabled=berkas is None) and berkas is not None:
        opsi = dict(nama_model=vision.MODEL_TERSEDIA[nama_tampil], conf=conf, ukuran=DETAIL[detail], blur_kepala=blur)
        try:
            with st.spinner("Running YOLOv8 inference... (the first run loads the model and is slower)"):
                hasil = _proses_foto(berkas, opsi) if mode == "Photo" else _proses_video(berkas, opsi, tiap, maks)
        except Exception as galat:  # batas UI: tampilkan pesan ramah, jangan biarkan halaman crash
            st.error(f"Detection failed: {galat}")
        else:
            _terapkan_ke_state(area, int(kapasitas), hasil)

    with zona_hasil:
        _tampilkan_hasil()


def _panel_telemetri():
    h = st.session_state.get(KUNCI_HASIL)
    jumlah = str(h["jumlah"]) if h else "--"
    tag = f'<span class="tag {TAG_STATUS[h["status"]]}">● {h["status"]}</span>' if h else \
        '<span style="font-family:\'Space Grotesk\',sans-serif; font-size:1.25rem; font-weight:600; color:#E8EDF5;">STANDBY</span>'
    okupansi = f'{h["persen"]}%' if h else "--"
    ekstra = ""
    if h:
        ekstra = f'<br>{h["jumlah"]} PEOPLE / {h["kapasitas"]} SEATS<br>MODEL: {h["model"].upper()} · {h["waktu_ms"]:.0f} MS'
        if h["persen_asli"] > 100:
            ekstra += "<br>OVER CAPACITY (STANDING / QUEUE)"
    with st.container(border=True):
        st.markdown(f"""
<div class="section-label" style="margin-bottom:1rem;">INFERENCE TELEMETRY</div>
<div style="margin-bottom:1.1rem;"><div class="dir-sub">DETECTED SUBJECTS</div>
<div style="font-family:'Space Grotesk',sans-serif; font-size:2.4rem; font-weight:700; color:#35C9E8; line-height:1.1;">{jumlah}</div></div>
<div style="margin-bottom:1.1rem;"><div class="dir-sub">OCCUPANCY ESTIMATE</div>
<div style="font-family:'Space Grotesk',sans-serif; font-size:1.6rem; font-weight:700; color:#E8EDF5;">{okupansi}</div></div>
<div style="margin-bottom:1.1rem;"><div class="dir-sub">COMPUTED STATUS</div><div style="margin-top:6px;">{tag}</div></div>
<div style="border-top:1px solid rgba(130,144,165,0.2); padding-top:0.9rem; font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:#8290A5; line-height:1.8;">
OCCUPANCY = PEOPLE / SEAT CAPACITY<br>
AVAILABLE &lt; {vision.AMBANG_MODERATE}%<br>
MODERATE {vision.AMBANG_MODERATE}% - {vision.AMBANG_FULL}%<br>
FULL &gt; {vision.AMBANG_FULL}%<br>
ENGINE: ULTRALYTICS + OPENCV{ekstra}
</div>""", unsafe_allow_html=True)
        if h and h.get("seri"):
            st.caption(f"People per sampled frame (peak {h['puncak']}). Status uses the median.")
            st.line_chart(pd.DataFrame({"people": h["seri"]}, index=h["detik"]))
        st.caption("Prototype estimate from a person count, not a free-table count.")


def render_ai_page():
    st.markdown("""
<div class="eyebrow">COMPUTER VISION // YOLOv8 MODULE</div>
<h1 class="hero-heading">AI Vision Monitoring.</h1>
<div class="hero-sub">Automated person detection pipeline for real-time crowd density classification.</div>
""", unsafe_allow_html=True)
    if vision is None:
        st.error(f"AI module is not ready: {ERROR_VISION}. Run `pip install -r requirements.txt` inside the venv.")
        return
    st.write("")
    kiri, kanan = st.columns([2.1, 1])
    with kiri:
        _panel_input()
    with kanan:  # dijalankan setelah kolom kiri, jadi telemetri selalu memakai hasil terbaru
        _panel_telemetri()
