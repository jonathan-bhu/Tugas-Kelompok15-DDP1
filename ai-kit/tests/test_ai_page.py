"""Uji integrasi halaman AI dengan Streamlit PALSU (tidak perlu streamlit): memastikan hasil deteksi
benar-benar memperbarui st.session_state.area_umum seperti yang dibaca app.py."""
import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
from PIL import Image

import vision
from tests.test_vision import _buat_video


class _Sesi(dict):
    """session_state palsu: bisa diakses seperti dict maupun atribut (st.session_state.area_umum)."""
    __getattr__ = dict.get

    def __setattr__(self, k, v):
        self[k] = v


def _sesi_awal():
    return _Sesi(areas={
        "Kantin Pacil": {
            "pct": 56,
            "tags": ["Short Queue", "Open Tables"],
            "pings": [],
        },
        "Student Lounge 1": {
            "pct": 92,
            "tags": ["Busy Study Groups", "Outlets Full"],
            "pings": [],
        },
        "Student Lounge 5": {
            "pct": 40,
            "tags": ["Cold AC"],
            "pings": [],
        },
    })


def _png_bytes():
    buf = __import__("io").BytesIO()
    Image.new("RGB", (64, 48)).save(buf, "PNG")
    return buf.getvalue()


def _muat_halaman(sesi, klik, video=False, berkas=None):
    st = mock.MagicMock(name="st")
    st.session_state = sesi
    st.columns.side_effect = lambda spec, **k: [mock.MagicMock() for _ in range(spec if isinstance(spec, int) else len(spec))]
    st.selectbox.side_effect = lambda label, options, **k: options[0]
    st.radio.side_effect = lambda label, options, **k: options[1 if video else 0]
    st.slider.side_effect = lambda label, a, b, v, *x, **k: v
    st.number_input.side_effect = lambda label, a, b, v, **k: v
    st.toggle.side_effect = lambda label, **k: k.get("value", False)
    st.file_uploader.return_value = berkas
    st.button.return_value = klik
    sys.modules.pop("ai_page", None)
    # Hanya kunci "streamlit" yang diganti sementara. Jangan pakai patch.dict(sys.modules): ia ikut membuang
    # modul lain (mis. pandas) yang pertama kali diimpor di dalam blok, sehingga pandas "terbelah dua".
    asli = sys.modules.get("streamlit")
    sys.modules["streamlit"] = st
    try:
        halaman = importlib.import_module("ai_page")
    finally:
        if asli is None:
            sys.modules.pop("streamlit", None)
        else:
            sys.modules["streamlit"] = asli
    return halaman, st


class TestAIPage(unittest.TestCase):
    def tearDown(self):
        sys.modules.pop("ai_page", None)

    def test_standby_tanpa_klik(self):
        sesi = _sesi_awal()
        halaman, _ = _muat_halaman(sesi, klik=False)
        halaman.render_ai_page()
        self.assertNotIn("ai_hasil", sesi)
        self.assertEqual(sesi.areas["Kantin Pacil"]["pct"], 56)

    def test_foto_memperbarui_area(self):
        sesi = _sesi_awal()
        berkas = SimpleNamespace(getvalue=_png_bytes, name="a.png")
        halaman, st = _muat_halaman(sesi, klik=True, berkas=berkas)

        palsu = vision.HasilDeteksi(
            100,
            gambar=np.zeros((10, 10, 3), np.uint8),
            waktu_ms=50.0,
        )

        with mock.patch("vision.hitung_orang", return_value=palsu):
            halaman.render_ai_page()

        kantin = sesi.areas["Kantin Pacil"]

        # 100 / 230 seats = 43% -> MODERATE
        self.assertEqual(kantin["pct"], 43)
        self.assertIn("AI estimate:", kantin["pings"][0][1])
        self.assertEqual(sesi["ai_hasil"]["jumlah"], 100)

        # Other areas must remain unchanged.
        self.assertEqual(sesi.areas["Student Lounge 1"]["pct"], 92)
        self.assertEqual(sesi.areas["Student Lounge 5"]["pct"], 40)

    def test_foto_tanpa_orang_memperbarui_area(self):
        sesi = _sesi_awal()
        berkas = SimpleNamespace(getvalue=_png_bytes, name="kosong.png")
        halaman, _ = _muat_halaman(sesi, klik=True, berkas=berkas)

        palsu = vision.HasilDeteksi(
            0,
            gambar=np.zeros((10, 10, 3), np.uint8),
            waktu_ms=20.0,
        )

        with mock.patch("vision.hitung_orang", return_value=palsu):
            halaman.render_ai_page()

        kantin = sesi.areas["Kantin Pacil"]

        self.assertEqual(kantin["pct"], 0)
        self.assertIn("AI estimate: 0 people detected", kantin["pings"][0][1])
        self.assertEqual(sesi["ai_hasil"]["jumlah"], 0)
        self.assertEqual(sesi["ai_hasil"]["status"], "AVAILABLE")

    def test_video_pakai_median(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "v.avi"
            if not _buat_video(p):
                self.skipTest("codec MJPG tidak tersedia")
            data = p.read_bytes()
        sesi = _sesi_awal()
        berkas = SimpleNamespace(getvalue=lambda: data, name="v.avi")
        halaman, _ = _muat_halaman(sesi, klik=True, video=True, berkas=berkas)
        urutan = iter([20, 90, 30])                           # 3 frame; median 30, puncak 90
        palsu = lambda *a, **k: vision.HasilDeteksi(next(urutan), gambar=np.zeros((4, 4, 3), np.uint8), waktu_ms=10.0)
        with mock.patch("vision.hitung_orang", side_effect=palsu):
            halaman.render_ai_page()
        h = sesi["ai_hasil"]
        self.assertEqual((h["jumlah"], h["puncak"], h["seri"]), (30, 90, [20, 90, 30]))
        self.assertEqual(sesi.areas["Kantin Pacil"]["pct"], 13)

    def test_error_deteksi_tidak_mengubah_state(self):
        sesi = _sesi_awal()
        berkas = SimpleNamespace(getvalue=lambda: b"rusak", name="a.png")
        halaman, st = _muat_halaman(sesi, klik=True, berkas=berkas)
        halaman.render_ai_page()                              # gambar rusak -> ValueError ditangkap halaman
        st.error.assert_called()
        self.assertNotIn("ai_hasil", sesi)
        self.assertEqual(sesi.areas["Kantin Pacil"]["pct"], 56)


if __name__ == "__main__":
    unittest.main()
