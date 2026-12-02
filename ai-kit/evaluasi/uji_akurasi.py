"""Uji akurasi YOLO vs hitungan manual, plus perbandingan model (Nano vs Small vs Medium).

Persiapan:
  1. Taruh foto uji di data/uji_akurasi/ (foto TIDAK ikut di-commit, lihat .gitignore)
  2. Isi data/uji_akurasi/label_manual.csv dengan kolom: nama_file,jumlah_manual
Jalankan dari folder utama repo:
  python -m evaluasi.uji_akurasi                          # model & pengaturan default
  python -m evaluasi.uji_akurasi --model yolov8s.pt --imgsz 960 --conf 0.25
  python -m evaluasi.uji_akurasi --bandingkan             # nano vs small vs medium
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import vision

FOLDER = Path(__file__).resolve().parent.parent / "data" / "uji_akurasi"
FOLDER_GAMBAR = FOLDER / "images"
MODEL_BANDING = ["yolov8n.pt", "yolov8s.pt", "yolov8m.pt"]


def hitung_metrik(manual, yolo):
    """MAE (rata-rata |selisih|), bias (+ = kebanyakan menghitung), dan % foto dengan selisih <= 2 orang."""
    if not manual or len(manual) != len(yolo):
        raise ValueError("manual dan yolo harus berisi data yang sama panjang dan tidak kosong")
    selisih = [y - m for m, y in zip(manual, yolo)]
    n = len(selisih)
    return {"n": n, "mae": sum(abs(s) for s in selisih) / n, "bias": sum(selisih) / n,
            "dalam2": sum(abs(s) <= 2 for s in selisih) / n * 100}


def kelompok_kepadatan(jumlah_manual):
    """Pengelompokan berdasarkan hitungan manual, untuk melihat apakah akurasi turun saat ramai."""
    if jumlah_manual < 10:
        return "sepi (<10)"
    return "sedang (10-24)" if jumlah_manual < 25 else "ramai (>=25)"


def metrik_per_kelompok(manual, yolo):
    hasil = {}
    for nama in ("sepi (<10)", "sedang (10-24)", "ramai (>=25)"):
        pasangan = [(m, y) for m, y in zip(manual, yolo) if kelompok_kepadatan(m) == nama]
        if pasangan:
            hasil[nama] = hitung_metrik([p[0] for p in pasangan], [p[1] for p in pasangan])
    return hasil


def baca_label():
    with open(FOLDER / "label_manual.csv", newline="", encoding="utf-8") as f:
        return [
            (FOLDER_GAMBAR / r["nama_file"].strip(), int(r["jumlah_manual"]))
            for r in csv.DictReader(f)
        ]


def jalankan(model, ukuran, conf):
    """Kembalikan baris (nama_file, manual, yolo, ms). Inferensi pertama dibuang sebagai pemanasan."""
    data = [(p, m) for p, m in baca_label() if p.exists()]
    if not data:
        raise SystemExit("Belum ada foto yang cocok dengan label_manual.csv")
    vision.hitung_orang(str(data[0][0]), nama_model=model, conf=conf, ukuran=ukuran)  # warm-up
    baris = []
    for jalur, manual in data:
        h = vision.hitung_orang(str(jalur), nama_model=model, conf=conf, ukuran=ukuran)
        baris.append((jalur.name, manual, h.jumlah, h.waktu_ms))
    return baris


def ringkas(baris):
    manual, yolo = [b[1] for b in baris], [b[2] for b in baris]
    return {**hitung_metrik(manual, yolo), "ms": sum(b[3] for b in baris) / len(baris)}


def cetak_detail(baris):
    print(f"{'file':28} {'manual':>7} {'yolo':>5} {'selisih':>8} {'ms':>7}")
    for nama, m, y, ms in baris:
        print(f"{nama:28} {m:7d} {y:5d} {y - m:+8d} {ms:7.0f}")
    for nama, mt in metrik_per_kelompok([b[1] for b in baris], [b[2] for b in baris]).items():
        print(f"  {nama:16} n={mt['n']:3d}  MAE={mt['mae']:.2f}  bias={mt['bias']:+.2f}")


def analisis_csv(ukuran):
    """Analisis hasil CSV yang sudah ada tanpa menjalankan YOLO lagi."""
    print(f"\nANALISIS BERDASARKAN KEPADATAN — imgsz={ukuran}")

    for model in MODEL_BANDING:
        jalur_csv = FOLDER / f"hasil_{Path(model).stem}_{ukuran}.csv"

        if not jalur_csv.exists():
            print(f"\n[{model}] File tidak ditemukan: {jalur_csv.name}")
            continue

        with open(jalur_csv, newline="", encoding="utf-8") as f:
            pembaca = csv.DictReader(f)
            baris = [
                (
                    r["nama_file"],
                    int(r["jumlah_manual"]),
                    int(r["jumlah_yolo"]),
                    float(r["ms"]),
                )
                for r in pembaca
            ]

        if not baris:
            print(f"\n[{model}] Tidak ada data.")
            continue

        print(f"\n{model} — {len(baris)} foto")

        kelompok = metrik_per_kelompok(
            [b[1] for b in baris],
            [b[2] for b in baris],
        )

        for nama, metrik in kelompok.items():
            print(
                f"  {nama:16} "
                f"n={metrik['n']:2d} "
                f"MAE={metrik['mae']:.2f} "
                f"bias={metrik['bias']:+.2f} "
                f"<=2 org={metrik['dalam2']:.0f}%"
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=vision.MODEL_DEFAULT)
    ap.add_argument("--imgsz", type=int, default=vision.UKURAN_DEFAULT)
    ap.add_argument("--conf", type=float, default=vision.CONF_DEFAULT)
    ap.add_argument("--bandingkan", action="store_true", help="bandingkan nano, small, dan medium")
    ap.add_argument(
        "--analisis-csv",
        action="store_true",
        help="analisis hasil CSV yang sudah ada tanpa menjalankan YOLO",
    )
    a = ap.parse_args()

    if a.analisis_csv:
        analisis_csv(a.imgsz)
        return

    daftar = MODEL_BANDING if a.bandingkan else [a.model]
    ringkasan = []
    for model in daftar:
        try:
            baris = jalankan(model, a.imgsz, a.conf)
        except Exception as galat:  # mis. gagal mengunduh bobot (tidak ada internet)
            print(f"[{model}] dilewati: {galat}")
            continue
        if not a.bandingkan:
            cetak_detail(baris)
        ringkasan.append((model, ringkas(baris)))
        with open(FOLDER / f"hasil_{Path(model).stem}_{a.imgsz}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["nama_file", "jumlah_manual", "jumlah_yolo", "selisih", "ms"])
            w.writerows([(n, m, y, y - m, round(ms)) for n, m, y, ms in baris])

    print(f"\n{'model':12} {'imgsz':>6} {'foto':>5} {'MAE':>6} {'bias':>7} {'<=2 org':>8} {'ms/foto':>8}")
    for model, r in ringkasan:
        print(f"{model:12} {a.imgsz:6d} {r['n']:5d} {r['mae']:6.2f} {r['bias']:+7.2f} {r['dalam2']:7.0f}% {r['ms']:8.0f}")


if __name__ == "__main__":
    main()
