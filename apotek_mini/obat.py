"""obat.py - Seluruh fungsi CRUD data obat.

CRUD = Create (tambah), Read (tampil dan cari), Update (ubah), Delete (hapus).
Data obat berbentuk list berisi dictionary:
    {"kode": "OBT001", "nama": "Paracetamol", "harga": 5000, "stok": 100, "exp": "2027-12-31"}

File ini dibagi dua: fungsi logika (tanpa input/print, mudah diuji) dan
fungsi tampilan/interaktif yang memanggil fungsi logika tersebut.
"""

from datetime import timedelta

import data_manager
import validator


# ---------------------------------------------------------------------------
# Logika (tanpa input/print)
# ---------------------------------------------------------------------------
def cari_by_kode(data_obat, kode):
    """Mencari satu obat berdasarkan kode (tidak membedakan huruf besar/kecil).

    Mengembalikan dictionary obat, atau None jika tidak ditemukan.
    """
    kode = kode.strip().upper()
    for obat in data_obat:
        if obat["kode"].upper() == kode:
            return obat
    return None


def cari_by_kata(data_obat, kata):
    """Mencari obat yang kode ATAU namanya mengandung kata tertentu.

    Mengembalikan list obat yang cocok (bisa kosong).
    """
    kata = kata.strip().lower()
    hasil = []
    for obat in data_obat:
        if kata in obat["kode"].lower() or kata in obat["nama"].lower():
            hasil.append(obat)
    return hasil


def buat_obat(kode, nama, harga, stok, exp):
    """Menyusun satu dictionary obat dari lima atribut."""
    return {"kode": kode, "nama": nama, "harga": harga, "stok": stok, "exp": exp}


def buat_data_contoh(tanggal=None):
    """Menyusun 8 obat contoh. Tanggal EXP dihitung dari hari ini agar
    peringatan stok tipis, segera expired, dan expired bisa langsung dicoba.
    """
    if tanggal is None:
        tanggal = validator.hari_ini()

    def exp_dalam(jumlah_hari):
        """Tanggal EXP = hari ini + jumlah_hari (boleh negatif), format YYYY-MM-DD."""
        return (tanggal + timedelta(days=jumlah_hari)).strftime(validator.FORMAT_TANGGAL)

    return [
        buat_obat("OBT001", "Paracetamol 500mg", 5000, 100, exp_dalam(500)),
        buat_obat("OBT002", "Amoxicillin 500mg", 12000, 4, exp_dalam(300)),
        buat_obat("OBT003", "Vitamin C 1000mg", 3500, 80, exp_dalam(20)),
        buat_obat("OBT004", "Antasida Doen", 6000, 50, exp_dalam(400)),
        buat_obat("OBT005", "Ibuprofen 400mg", 8000, 5, exp_dalam(200)),
        buat_obat("OBT006", "Obat Batuk OBH", 15000, 30, exp_dalam(-10)),
        buat_obat("OBT007", "Betadine 15ml", 11000, 25, exp_dalam(10)),
        buat_obat("OBT008", "Cetirizine 10mg", 9000, 40, exp_dalam(365)),
    ]


def isi_data_contoh():
    """Menyimpan 8 obat contoh ke obat.csv. Mengembalikan True jika berhasil."""
    return data_manager.simpan_obat(buat_data_contoh())


# ---------------------------------------------------------------------------
# Tampilan tabel
# ---------------------------------------------------------------------------
def tampilkan_tabel_obat(daftar, judul=None):
    """Mencetak daftar obat sebagai tabel dengan kolom sejajar (f-string)."""
    if judul:
        print(f"\n  {judul}")
    if not daftar:
        print("  (Tidak ada data)")
        return
    garis = "-" * 75
    print(garis)
    print(f"{'No':<4}{'Kode':<10}{'Nama':<26}{'Harga':>14}{'Stok':>7}  {'EXP':<12}")
    print(garis)
    for no, obat in enumerate(daftar, start=1):
        harga = validator.format_rupiah(obat["harga"])
        print(
            f"{no:<4}{obat['kode'][:9]:<10}{obat['nama'][:24]:<26}"
            f"{harga:>14}{obat['stok']:>7}  {obat['exp'][:11]:<12}"
        )
    print(garis)
    print(f"  Total: {len(daftar)} jenis obat")


# ---------------------------------------------------------------------------
# Operasi CRUD (interaktif)
# ---------------------------------------------------------------------------
def tambah_obat(data_obat):
    """CREATE: menambah obat baru. Kode harus unik, harga > 0, stok >= 0, EXP valid."""
    validator.cetak_judul("TAMBAH OBAT")
    while True:
        kode = validator.input_tidak_kosong("  Kode obat        : ").upper()
        if cari_by_kode(data_obat, kode) is None:
            break
        print(f"  Kode {kode} sudah dipakai, gunakan kode lain.")
    nama = validator.input_tidak_kosong("  Nama obat        : ")
    harga = validator.input_angka("  Harga (Rp)       : ", minimal=1)
    stok = validator.input_angka("  Jumlah stok      : ", minimal=0)
    exp = validator.input_tanggal("  EXP (YYYY-MM-DD) : ")
    if validator.cek_expired(exp):
        print("  Peringatan: tanggal EXP sudah lewat, obat ini tidak akan bisa dijual.")

    data_obat.append(buat_obat(kode, nama, harga, stok, exp))
    if data_manager.simpan_obat(data_obat):
        print(f"\n  Obat {kode} berhasil ditambahkan.")
    else:
        data_obat.pop()  # batalkan karena gagal disimpan
        print("\n  Obat TIDAK tersimpan.")


def tampilkan_obat(data_obat):
    """READ: menampilkan seluruh data obat dalam bentuk tabel."""
    validator.cetak_judul("DAFTAR SEMUA OBAT")
    tampilkan_tabel_obat(data_obat)


def cari_obat(data_obat):
    """READ: mencari obat berdasarkan kode atau nama."""
    validator.cetak_judul("CARI OBAT")
    kata = validator.input_tidak_kosong("  Masukkan kode atau nama obat: ")
    hasil = cari_by_kata(data_obat, kata)
    if hasil:
        tampilkan_tabel_obat(hasil, f"Hasil pencarian '{kata}'")
    else:
        print(f"\n  Obat dengan kata '{kata}' tidak ditemukan.")


def ubah_obat(data_obat):
    """UPDATE: mengubah nama, harga, stok, atau EXP obat. Enter = tidak diubah."""
    validator.cetak_judul("UBAH DATA OBAT")
    kode = validator.input_tidak_kosong("  Kode obat yang diubah: ")
    obat = cari_by_kode(data_obat, kode)
    if obat is None:
        print(f"\n  Obat dengan kode {kode.upper()} tidak ditemukan.")
        return
    tampilkan_tabel_obat([obat], "Data saat ini")
    print("\n  Tekan Enter tanpa mengetik jika tidak ingin mengubah bagian itu.")
    print("  (Kode obat tidak dapat diubah.)\n")

    salinan_lama = dict(obat)
    nama_baru = input(f"  Nama [{obat['nama']}]: ").strip()
    harga_baru = validator.input_angka_opsional(f"  Harga [{obat['harga']}]: ", minimal=1)
    stok_baru = validator.input_angka_opsional(f"  Stok [{obat['stok']}]: ", minimal=0)
    exp_baru = validator.input_tanggal_opsional(f"  EXP [{obat['exp']}]: ")

    if nama_baru != "":
        obat["nama"] = nama_baru
    if harga_baru is not None:
        obat["harga"] = harga_baru
    if stok_baru is not None:
        obat["stok"] = stok_baru
    if exp_baru is not None:
        obat["exp"] = exp_baru

    if data_manager.simpan_obat(data_obat):
        print("\n  Data obat berhasil diubah.")
        tampilkan_tabel_obat([obat], "Data sekarang")
    else:
        obat.update(salinan_lama)  # kembalikan data lama
        print("\n  Perubahan TIDAK tersimpan.")


def hapus_obat(data_obat):
    """DELETE: menghapus obat setelah pengguna mengonfirmasi."""
    validator.cetak_judul("HAPUS OBAT")
    kode = validator.input_tidak_kosong("  Kode obat yang dihapus: ")
    obat = cari_by_kode(data_obat, kode)
    if obat is None:
        print(f"\n  Obat dengan kode {kode.upper()} tidak ditemukan.")
        return
    tampilkan_tabel_obat([obat], "Obat yang akan dihapus")
    if not validator.input_ya_tidak("\n  Yakin ingin menghapus obat ini?"):
        print("  Penghapusan dibatalkan.")
        return
    posisi = data_obat.index(obat)
    data_obat.remove(obat)
    if data_manager.simpan_obat(data_obat):
        print(f"\n  Obat {obat['kode']} berhasil dihapus.")
    else:
        data_obat.insert(posisi, obat)  # kembalikan karena gagal disimpan
        print("\n  Obat TIDAK terhapus.")


def menu_obat():
    """Submenu Manajemen Data Obat. Berulang (while) sampai memilih 0."""
    data_obat = data_manager.baca_obat()
    while True:
        validator.cetak_judul("MANAJEMEN DATA OBAT")
        print("  1. Tambah obat")
        print("  2. Tampilkan semua obat")
        print("  3. Cari obat (kode / nama)")
        print("  4. Ubah data obat")
        print("  5. Hapus obat")
        print("  0. Kembali ke menu utama")
        pilihan = validator.input_pilihan("\n  Pilih menu: ", ["0", "1", "2", "3", "4", "5"])
        if pilihan == "0":
            break
        elif pilihan == "1":
            tambah_obat(data_obat)
        elif pilihan == "2":
            tampilkan_obat(data_obat)
        elif pilihan == "3":
            cari_obat(data_obat)
        elif pilihan == "4":
            ubah_obat(data_obat)
        elif pilihan == "5":
            hapus_obat(data_obat)
        validator.tekan_enter()
