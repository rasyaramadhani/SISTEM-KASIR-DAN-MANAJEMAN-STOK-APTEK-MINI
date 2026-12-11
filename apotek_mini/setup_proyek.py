"""setup_proyek.py - Tahap 1: membuat struktur folder dan file awal Apotek Mini.

Cara pakai: letakkan file ini di dalam folder proyek, lalu jalankan:
    python setup_proyek.py

Aman dijalankan berulang kali: file yang sudah ada tidak akan ditimpa.
"""

import csv
import os

# Folder tempat file ini berada dianggap sebagai folder proyek.
FOLDER_PROYEK = os.path.dirname(os.path.abspath(__file__))
FOLDER_DATA = os.path.join(FOLDER_PROYEK, "data")

# Daftar file Python: nama file -> deskripsi singkat (menjadi docstring file).
FILE_PYTHON = {
    "main.py": "Program utama dan navigasi menu.",
    "auth.py": "Sistem login dan logout (Tahap 2).",
    "data_manager.py": "Membaca dan menyimpan data CSV (Tahap 4).",
    "obat.py": "Fungsi CRUD data obat (Tahap 3).",
    "kasir.py": "Transaksi, keranjang, pembayaran, dan struk (Tahap 5-6).",
    "statistik.py": "Perhitungan omzet dan laporan (Tahap 7).",
    "validator.py": "Validasi input dan tanggal (Tahap 8).",
}

# Daftar file CSV: nama file -> daftar kolom (baris pertama / header).
FILE_CSV = {
    "obat.csv": ["kode", "nama", "harga", "stok", "exp"],
    "admin.csv": ["username", "password_hash", "role"],
    "transaksi.csv": [
        "id_transaksi", "tanggal", "waktu", "kasir", "total", "bayar", "kembalian"
    ],
    "detail_transaksi.csv": [
        "id_transaksi", "kode", "nama", "harga", "jumlah", "subtotal"
    ],
}

# Isi awal main.py: kerangka program dengan entry point.
ISI_MAIN = '''"""main.py - Program utama dan navigasi menu Apotek Mini."""


def main():
    """Fungsi utama program (entry point)."""
    print("=" * 40)
    print("  APOTEK MINI - Kasir & Manajemen Stok")
    print("=" * 40)
    print("Struktur proyek siap. Tahap berikutnya: sistem login.")


if __name__ == "__main__":
    main()
'''


def buat_isi_python(nama_file, deskripsi):
    """Menyusun isi awal sebuah file Python.

    main.py mendapat kerangka lengkap, file lain cukup berisi docstring.
    """
    if nama_file == "main.py":
        return ISI_MAIN
    return f'"""{nama_file} - {deskripsi}"""\n'


def buat_file_python(nama_file, isi):
    """Membuat file Python baru di folder proyek.

    Mengembalikan True jika file berhasil dibuat,
    False jika file sudah ada (tidak ditimpa).
    """
    lokasi = os.path.join(FOLDER_PROYEK, nama_file)
    if os.path.exists(lokasi):
        return False
    with open(lokasi, "w", encoding="utf-8") as berkas:
        berkas.write(isi)
    return True


def buat_file_csv(nama_file, kolom):
    """Membuat file CSV di folder data/ yang hanya berisi baris header.

    Mengembalikan True jika dibuat, False jika sudah ada (tidak ditimpa).
    """
    lokasi = os.path.join(FOLDER_DATA, nama_file)
    if os.path.exists(lokasi):
        return False
    with open(lokasi, "w", newline="", encoding="utf-8") as berkas:
        penulis = csv.writer(berkas)
        penulis.writerow(kolom)
    return True


def cek_struktur():
    """Memeriksa apakah semua file dan folder yang dibutuhkan sudah ada.

    Mengembalikan list nama file yang masih hilang (kosong jika lengkap).
    """
    hilang = []
    if not os.path.isdir(FOLDER_DATA):
        hilang.append("data/")
    for nama_file in FILE_PYTHON:
        if not os.path.exists(os.path.join(FOLDER_PROYEK, nama_file)):
            hilang.append(nama_file)
    for nama_file in FILE_CSV:
        if not os.path.exists(os.path.join(FOLDER_DATA, nama_file)):
            hilang.append(f"data/{nama_file}")
    return hilang


def tampilkan_hasil(nama, dibuat):
    """Mencetak satu baris status untuk sebuah file."""
    status = "DIBUAT " if dibuat else "SUDAH ADA"
    print(f"  [{status:<9}] {nama}")


def main():
    """Membuat seluruh struktur proyek lalu memeriksanya."""
    print("Menyiapkan proyek Apotek Mini...")
    print(f"Lokasi proyek: {FOLDER_PROYEK}\n")

    try:
        os.makedirs(FOLDER_DATA, exist_ok=True)

        print("File Python:")
        for nama_file, deskripsi in FILE_PYTHON.items():
            isi = buat_isi_python(nama_file, deskripsi)
            tampilkan_hasil(nama_file, buat_file_python(nama_file, isi))

        print("\nFile CSV (folder data/):")
        for nama_file, kolom in FILE_CSV.items():
            tampilkan_hasil(f"data/{nama_file}", buat_file_csv(nama_file, kolom))
    except OSError as error:
        print(f"\nGagal membuat file: {error}")
        return

    hilang = cek_struktur()
    if hilang:
        print(f"\nPERIKSA: masih ada yang hilang -> {', '.join(hilang)}")
    else:
        print("\nSelesai! Struktur proyek lengkap.")
        print("Uji dengan menjalankan: python main.py")


if __name__ == "__main__":
    main()
