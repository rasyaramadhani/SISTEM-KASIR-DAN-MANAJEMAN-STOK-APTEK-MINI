"""data_manager.py - Membaca dan menyimpan data CSV.

Semua proses baca/tulis file ada di sini. Modul lain tidak perlu tahu
cara kerja file CSV; cukup memanggil fungsi seperti baca_obat() dan
simpan_obat(). File ini tidak meng-import modul proyek lain.

Data di memori berbentuk list berisi dictionary. Contoh:
    [{"kode": "OBT001", "nama": "Paracetamol", "harga": 5000,
      "stok": 100, "exp": "2027-12-31"}]
"""

import csv
import os

# Folder data/ berada di sebelah file ini, jadi program bisa dijalankan dari mana saja.
FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Nama file CSV -> urutan kolomnya (baris pertama / header).
KOLOM = {
    "obat.csv": ["kode", "nama", "harga", "stok", "exp"],
    "admin.csv": ["username", "password_hash", "role"],
    "transaksi.csv": [
        "id_transaksi", "tanggal", "waktu", "kasir", "total", "bayar", "kembalian"
    ],
    "detail_transaksi.csv": [
        "id_transaksi", "kode", "nama", "harga", "jumlah", "subtotal"
    ],
}


def lokasi_file(nama_file):
    """Mengembalikan alamat lengkap sebuah file di dalam folder data/."""
    return os.path.join(FOLDER_DATA, nama_file)


def siapkan_file_data():
    """Memastikan folder data/ dan keempat file CSV ada.

    File yang hilang dibuat baru berisi baris header saja.
    Mengembalikan True jika berhasil, False jika gagal (misalnya tidak ada izin tulis).
    """
    try:
        os.makedirs(FOLDER_DATA, exist_ok=True)
        for nama_file, kolom in KOLOM.items():
            lokasi = lokasi_file(nama_file)
            if not os.path.exists(lokasi):
                with open(lokasi, "w", newline="", encoding="utf-8") as berkas:
                    csv.writer(berkas).writerow(kolom)
        return True
    except OSError as error:
        print(f"  [Error] Gagal menyiapkan folder data: {error}")
        return False


def baca_csv(nama_file):
    """Membaca sebuah file CSV menjadi list berisi dictionary (semua nilai masih teks).

    Jika file belum ada, file dibuat otomatis dan hasilnya list kosong.
    Jika file gagal dibaca, pesan error ditampilkan dan hasilnya list kosong.
    """
    try:
        # utf-8-sig membuang karakter BOM jika file pernah disimpan dari Excel.
        with open(lokasi_file(nama_file), "r", newline="", encoding="utf-8-sig") as berkas:
            return list(csv.DictReader(berkas))
    except FileNotFoundError:
        siapkan_file_data()
        return []
    except (OSError, csv.Error) as error:
        print(f"  [Error] Gagal membaca {nama_file}: {error}")
        return []


def baca_bertipe(nama_file, kolom_teks, kolom_angka):
    """Membaca CSV lalu mengubah kolom_angka menjadi int dan merapikan kolom_teks.

    Baris yang datanya rusak (kolom hilang atau angka tidak valid)
    dilewati dengan peringatan, sehingga program tidak crash.
    """
    hasil = []
    for baris in baca_csv(nama_file):
        try:
            item = {}
            for kolom in kolom_teks:
                item[kolom] = baris[kolom].strip()
            for kolom in kolom_angka:
                item[kolom] = int(baris[kolom])
            hasil.append(item)
        except (KeyError, ValueError, TypeError, AttributeError):
            print(f"  [Peringatan] Satu baris di {nama_file} dilewati karena datanya rusak.")
    return hasil


def tulis_csv(nama_file, data):
    """Menimpa isi file CSV dengan data (list of dictionary). Mengembalikan True/False."""
    try:
        with open(lokasi_file(nama_file), "w", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=KOLOM[nama_file], extrasaction="ignore")
            penulis.writeheader()
            penulis.writerows(data)
        return True
    except OSError as error:
        print(f"  [Error] Gagal menyimpan {nama_file}: {error}")
        print("          Pastikan file tidak sedang dibuka di program lain (misalnya Excel).")
        return False


def tambah_baris_csv(nama_file, daftar_baris):
    """Menambahkan baris baru di akhir file CSV tanpa menghapus isi lama."""
    lokasi = lokasi_file(nama_file)
    try:
        perlu_header = (not os.path.exists(lokasi)) or os.path.getsize(lokasi) == 0
        with open(lokasi, "a", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=KOLOM[nama_file], extrasaction="ignore")
            if perlu_header:
                penulis.writeheader()
            penulis.writerows(daftar_baris)
        return True
    except OSError as error:
        print(f"  [Error] Gagal menambah data ke {nama_file}: {error}")
        print("          Pastikan file tidak sedang dibuka di program lain (misalnya Excel).")
        return False


# --- Fungsi khusus tiap file --------------------------------------------------
def baca_obat():
    """Membaca obat.csv. Harga dan stok diubah menjadi int."""
    return baca_bertipe("obat.csv", ["kode", "nama", "exp"], ["harga", "stok"])


def simpan_obat(data_obat):
    """Menyimpan seluruh data obat ke obat.csv."""
    return tulis_csv("obat.csv", data_obat)


def baca_admin():
    """Membaca admin.csv (username, password_hash, role). Role dijadikan huruf kecil."""
    data_admin = baca_bertipe("admin.csv", ["username", "password_hash", "role"], [])
    for akun in data_admin:
        akun["role"] = akun["role"].lower()
    return data_admin


def simpan_admin(data_admin):
    """Menyimpan seluruh akun ke admin.csv."""
    return tulis_csv("admin.csv", data_admin)


def baca_transaksi():
    """Membaca transaksi.csv. Total, bayar, dan kembalian diubah menjadi int."""
    return baca_bertipe(
        "transaksi.csv",
        ["id_transaksi", "tanggal", "waktu", "kasir"],
        ["total", "bayar", "kembalian"],
    )


def baca_detail():
    """Membaca detail_transaksi.csv. Harga, jumlah, dan subtotal diubah menjadi int."""
    return baca_bertipe(
        "detail_transaksi.csv",
        ["id_transaksi", "kode", "nama"],
        ["harga", "jumlah", "subtotal"],
    )


def simpan_transaksi(transaksi, daftar_detail):
    """Menambahkan satu transaksi ke transaksi.csv dan rinciannya ke detail_transaksi.csv.

    Mengembalikan True hanya jika kedua file berhasil ditulis.
    """
    if not tambah_baris_csv("transaksi.csv", [transaksi]):
        return False
    return tambah_baris_csv("detail_transaksi.csv", daftar_detail)
