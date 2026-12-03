import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np
from PIL import Image

import vision
from evaluasi.uji_akurasi import hitung_metrik, kelompok_kepadatan, metrik_per_kelompok


class _Tensor:
    def __init__(self, a):
        self.a = np.array(a, dtype=float)

    def cpu(self):
        return self

    def numpy(self):
        return self.a


class _ModelPalsu:
    """Pengganti YOLO: mengembalikan kotak yang sudah ditentukan dan mencatat argumen pemanggilan."""

    def __init__(self, xyxy, conf):
        self.xyxy, self.conf, self.panggilan = xyxy, conf, []

    def predict(self, frame, **kw):
        self.panggilan.append(kw)
        boxes = mock.Mock(xyxy=_Tensor(self.xyxy), conf=_Tensor(self.conf))
        return [mock.Mock(boxes=boxes)]


def _buat_video(path, fps=10, detik=5):
    w = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (64, 48))
    if not w.isOpened():
        return False
    for _ in range(fps * detik):
        w.write(np.zeros((48, 64, 3), dtype=np.uint8))
    w.release()
    return True


class TestOkupansi(unittest.TestCase):
    def test_batas_status(self):
        s = lambda n: vision.hitung_okupansi(n, 100)["status"]
        self.assertEqual([s(39), s(40), s(80), s(81)], ["AVAILABLE", "MODERATE", "MODERATE", "FULL"])

    def test_batas_status_kapasitas_40(self):
        hasil = [
            vision.hitung_okupansi(n, 40)
            for n in [15, 16, 32, 33]
        ]

        self.assertEqual(
            [h["persen"] for h in hasil],
            [38, 40, 80, 82]
        )
        self.assertEqual(
            [h["status"] for h in hasil],
            ["AVAILABLE", "MODERATE", "MODERATE", "FULL"]
        )

    def test_kapasitas_student_lounge(self):
        kapasitas = vision.KAPASITAS_AREA["STUDENT LOUNGE 1"]
        hasil = vision.hitung_okupansi(20, kapasitas)

        self.assertEqual(hasil["persen"], 40)
        self.assertEqual(hasil["status"], "MODERATE")

    def test_melebihi_kapasitas(self):
        h = vision.hitung_okupansi(150, 100)
        self.assertEqual((h["persen"], h["persen_asli"], h["status"]), (100, 150, "FULL"))

    def test_nol_orang(self):
        self.assertEqual(vision.hitung_okupansi(0, 50), {"persen": 0, "persen_asli": 0, "status": "AVAILABLE"})

    def test_kapasitas_tidak_valid(self):
        with self.assertRaises(ValueError):
            vision.hitung_okupansi(5, 0)

    def test_ambang_masuk_akal(self):
        self.assertLess(vision.AMBANG_MODERATE, vision.AMBANG_FULL)


class TestGambar(unittest.TestCase):
    def test_exif_foto_hp_diputar(self):
        img = Image.new("RGB", (40, 20))               # lebar 40, tinggi 20
        exif = img.getexif()
        exif[0x0112] = 6                               # orientasi: harus diputar 90 derajat
        buf = io.BytesIO()
        img.save(buf, "JPEG", exif=exif)
        self.assertEqual(vision.muat_gambar(buf.getvalue()).shape[:2], (40, 20))

    def test_gambar_rusak_atau_tidak_ada(self):
        with self.assertRaises(ValueError):
            vision.muat_gambar(b"bukan gambar")
        with self.assertRaises(ValueError):
            vision.muat_gambar("tidak_ada.jpg")

    def test_ndarray_dilewatkan_apa_adanya(self):
        a = np.zeros((5, 5, 3), np.uint8)
        self.assertIs(vision.muat_gambar(a), a)

    def test_perkecil(self):
        besar = np.zeros((2000, 4000, 3), np.uint8)
        self.assertEqual(vision.perkecil(besar).shape[:2], (960, 1920))
        kecil = np.zeros((100, 200, 3), np.uint8)
        self.assertIs(vision.perkecil(kecil), kecil)

    def test_anotasi_menggambar_kotak_cyan(self):
        out = vision.gambar_anotasi(np.zeros((100, 200, 3), np.uint8), [(30, 50, 90, 95, 0.9)])
        self.assertEqual(out.shape, (100, 200, 3))
        self.assertTrue(np.any(np.all(out == [53, 201, 232], axis=-1)))   # RGB cyan tema

    def test_blur_kepala_menurunkan_detail(self):
        derau = np.random.default_rng(0).integers(0, 255, (120, 120, 3), dtype=np.uint8)
        kotak = [(10, 50, 90, 110, 0.9)]
        tanpa = vision.gambar_anotasi(derau, kotak, blur_kepala=False)
        dengan = vision.gambar_anotasi(derau, kotak, blur_kepala=True)
        self.assertLess(dengan[54:60, 20:80].var(), tanpa[54:60, 20:80].var())

    def test_kotak_di_luar_gambar_tidak_crash(self):
        out = vision.gambar_anotasi(np.zeros((50, 50, 3), np.uint8), [(-10, -10, 500, 500, 0.5), (20, 20, 20, 20, 0.5)], True)
        self.assertEqual(out.shape, (50, 50, 3))


class TestDeteksi(unittest.TestCase):
    def test_hitung_orang_dengan_model_palsu(self):
        palsu = _ModelPalsu([[10, 10, 50, 80], [100, 20, 140, 90]], [0.9, 0.6])
        with mock.patch("vision.muat_model", return_value=palsu):
            h = vision.hitung_orang(np.zeros((100, 200, 3), np.uint8), conf=0.4, ukuran=960)
        self.assertEqual(h.jumlah, 2)
        self.assertEqual(len(h.kotak), 2)
        self.assertEqual(h.gambar.shape, (100, 200, 3))
        self.assertEqual(palsu.panggilan[0]["classes"], [0])         # hanya kelas person
        self.assertEqual((palsu.panggilan[0]["conf"], palsu.panggilan[0]["imgsz"]), (0.4, 960))

    def test_tidak_ada_orang(self):
        with mock.patch("vision.muat_model", return_value=_ModelPalsu([], [])):
            h = vision.hitung_orang(np.zeros((60, 60, 3), np.uint8))
        self.assertEqual((h.jumlah, h.kotak), (0, []))

    def test_ringkas_video(self):
        r = vision.ringkas_video([3, 10, 12])
        self.assertEqual((r["median"], r["maks"]), (10, 12))
        self.assertEqual(vision.ringkas_video([2, 4])["median"], 3)
        with self.assertRaises(ValueError):
            vision.ringkas_video([])

    def test_sampling_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "uji.avi"
            if not _buat_video(p):
                self.skipTest("codec MJPG tidak tersedia")
            with mock.patch("vision.hitung_orang", return_value=vision.HasilDeteksi(7)):
                semua = list(vision.proses_video(p, tiap_detik=1.0))
                dua = list(vision.proses_video(p, tiap_detik=1.0, maks_sampel=2))
        self.assertEqual([s["detik"] for s in semua], [0.0, 1.0, 2.0, 3.0, 4.0])
        self.assertEqual(semua[0]["hasil"].jumlah, 7)
        self.assertEqual(len(dua), 2)

    def test_video_tidak_ada(self):
        with self.assertRaises(ValueError):
            list(vision.proses_video("tidak_ada.avi"))


class TestMetrik(unittest.TestCase):
    def test_metrik(self):
        m = hitung_metrik([10, 20, 30], [12, 20, 25])
        self.assertAlmostEqual(m["mae"], (2 + 0 + 5) / 3)
        self.assertAlmostEqual(m["bias"], (2 + 0 - 5) / 3)
        self.assertAlmostEqual(m["dalam2"], 2 / 3 * 100)

    def test_metrik_tidak_valid(self):
        with self.assertRaises(ValueError):
            hitung_metrik([], [])
        with self.assertRaises(ValueError):
            hitung_metrik([1], [1, 2])

    def test_per_kelompok(self):
        r = metrik_per_kelompok([5, 15, 40], [5, 18, 30])
        self.assertEqual(set(r), {"sepi (<10)", "sedang (10-24)", "ramai (>=25)"})
        self.assertEqual(r["ramai (>=25)"]["bias"], -10)
        self.assertEqual(kelompok_kepadatan(25), "ramai (>=25)")


if __name__ == "__main__":
    unittest.main()
