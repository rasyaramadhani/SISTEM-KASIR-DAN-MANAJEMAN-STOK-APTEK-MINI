"""statistik.py - Perhitungan omzet, peringatan stok/kedaluwarsa, dan laporan.

Dibagi dua bagian:
  1. Fungsi logika (obat_stok_tipis, hitung_omzet, omzet_harian, ...) ->
     hanya menghitung dan mengembalikan nilai, tanpa input/print.
  2. Fungsi tampilan (tampil_*, menu_*) -> mencetak hasil perhitungan.
"""

import data_manager
import obat
import validator

BATAS_STOK_TIPIS = 5     # stok 5 atau kurang = tipis
BATAS_HARI_EXP = 30      # kedaluwarsa dalam 30 hari = segera expired
BANYAK_RIWAYAT = 20      # jumlah transaksi terbaru yang ditampilkan


# ---------------------------------------------------------------------------
# Logika perhitungan (tanpa input/print)
# ---------------------------------------------------------------------------
def obat_stok_tipis(data_obat, batas=BATAS_STOK_TIPIS):
    """Mengembalikan list obat yang stoknya <= batas."""
    hasil = []
    for data in data_obat:
        if data["stok"] <= batas:
            hasil.append(data)
    return hasil


def obat_expired(data_obat, tanggal=None):
    """Mengembalikan list obat yang sudah kedaluwarsa."""
    hasil = []
    for data in data_obat:
        if validator.cek_expired(data["exp"], tanggal):
            hasil.append(data)
    return hasil


def obat_segera_expired(data_obat, tanggal=None, batas_hari=BATAS_HARI_EXP):
    """Mengembalikan list obat yang belum expired tetapi akan expired dalam batas_hari hari."""
    hasil = []
    for data in data_obat:
        if validator.cek_expired(data["exp"], tanggal):
            continue
        sisa = validator.hari_menuju_exp(data["exp"], tanggal)
        if sisa is not None and sisa <= batas_hari:
            hasil.append(data)
    return hasil


def ringkasan_peringatan(data_obat, tanggal=None):
    """Menghitung jumlah obat pada tiap jenis peringatan. Mengembalikan dictionary."""
    return {
        "stok_tipis": len(obat_stok_tipis(data_obat)),
        "expired": len(obat_expired(data_obat, tanggal)),
        "segera_expired": len(obat_segera_expired(data_obat, tanggal)),
    }


def keterangan_exp(exp, tanggal=None):
    """Teks singkat status kedaluwarsa, contoh 'lewat 10 hari' atau 'sisa 7 hari'."""
    sisa = validator.hari_menuju_exp(exp, tanggal)
    if sisa is None:
        return "tanggal rusak"
    if sisa < 0:
        return f"lewat {-sisa} hari"
    if sisa == 0:
        return "hari ini"
    return f"sisa {sisa} hari"


def hitung_omzet(data_transaksi):
    """Total omzet = jumlah kolom 'total' seluruh transaksi."""
    omzet = 0
    for transaksi in data_transaksi:
        omzet += transaksi["total"]
    return omzet


def hitung_jumlah_transaksi(data_transaksi):
    """Banyaknya transaksi yang berhasil."""
    return len(data_transaksi)


def hitung_total_terjual(data_detail):
    """Total seluruh unit obat yang terjual (jumlah semua baris detail)."""
    terjual = 0
    for baris in data_detail:
        terjual += baris["jumlah"]
    return terjual


def omzet_harian(data_transaksi):
    """Mengelompokkan transaksi per tanggal.

    Mengembalikan list dictionary {"tanggal", "jumlah_transaksi", "omzet"},
    diurutkan dari tanggal terbaru.
    """
    per_hari = {}
    for transaksi in data_transaksi:
        tanggal = transaksi["tanggal"]
        if tanggal not in per_hari:
            per_hari[tanggal] = {"tanggal": tanggal, "jumlah_transaksi": 0, "omzet": 0}
        per_hari[tanggal]["jumlah_transaksi"] += 1
        per_hari[tanggal]["omzet"] += transaksi["total"]
    hasil = []
    for tanggal in sorted(per_hari.keys(), reverse=True):
        hasil.append(per_hari[tanggal])
    return hasil


def riwayat_terbaru(data_transaksi):
    """Mengembalikan salinan daftar transaksi dengan urutan terbaru di atas."""
    daftar = list(data_transaksi)
    daftar.reverse()
    return daftar


def detail_dari_transaksi(data_detail, id_transaksi):
    """Mengambil semua baris detail milik satu transaksi."""
    hasil = []
    for baris in data_detail:
        if baris["id_transaksi"].upper() == id_transaksi.strip().upper():
            hasil.append(baris)
    return hasil


def ambil_stok(data):
    """Fungsi kecil untuk dipakai sebagai kunci pengurutan (berdasarkan stok)."""
    return data["stok"]


# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
def tampilkan_peringatan_singkat():
    """Mencetak ringkasan peringatan (jika ada) di atas menu utama."""
    ringkasan = ringkasan_peringatan(data_manager.baca_obat())
    if ringkasan["stok_tipis"]:
        print(f"  [!] {ringkasan['stok_tipis']} obat stok tipis (<= {BATAS_STOK_TIPIS})")
    if ringkasan["expired"]:
        print(f"  [!] {ringkasan['expired']} obat sudah KEDALUWARSA (tidak bisa dijual)")
    if ringkasan["segera_expired"]:
        print(f"  [!] {ringkasan['segera_expired']} obat akan kedaluwarsa <= {BATAS_HARI_EXP} hari")


def tampilkan_tabel_exp(daftar, judul):
    """Mencetak tabel obat beserta keterangan sisa/lewat hari kedaluwarsa."""
    print(f"\n  {judul}")
    if not daftar:
        print("  (Tidak ada)")
        return
    garis = "-" * 75
    print(garis)
    print(f"{'No':<4}{'Kode':<10}{'Nama':<26}{'Stok':>6}  {'EXP':<12}{'Keterangan':<15}")
    print(garis)
    for no, data in enumerate(daftar, start=1):
        print(
            f"{no:<4}{data['kode'][:9]:<10}{data['nama'][:24]:<26}"
            f"{data['stok']:>6}  {data['exp'][:11]:<12}{keterangan_exp(data['exp']):<15}"
        )
    print(garis)


def tampil_stok_tipis():
    """Menampilkan obat dengan stok 5 atau kurang."""
    validator.cetak_judul("PERINGATAN STOK TIPIS")
    daftar = obat_stok_tipis(data_manager.baca_obat())
    daftar = sorted(daftar, key=ambil_stok)
    if daftar:
        obat.tampilkan_tabel_obat(daftar, f"Obat dengan stok <= {BATAS_STOK_TIPIS}")
    else:
        print(f"\n  Tidak ada obat dengan stok <= {BATAS_STOK_TIPIS}. Stok aman.")


def tampil_expired():
    """Menampilkan obat yang sudah kedaluwarsa."""
    validator.cetak_judul("OBAT SUDAH KEDALUWARSA")
    daftar = obat_expired(data_manager.baca_obat())
    if daftar:
        tampilkan_tabel_exp(daftar, "Obat ini TIDAK BOLEH dijual:")
    else:
        print("\n  Tidak ada obat yang sudah kedaluwarsa.")


def tampil_segera_expired():
    """Menampilkan obat yang akan kedaluwarsa dalam 30 hari."""
    validator.cetak_judul("OBAT SEGERA KEDALUWARSA")
    daftar = obat_segera_expired(data_manager.baca_obat())
    if daftar:
        tampilkan_tabel_exp(daftar, f"Akan kedaluwarsa dalam {BATAS_HARI_EXP} hari:")
    else:
        print(f"\n  Tidak ada obat yang kedaluwarsa dalam {BATAS_HARI_EXP} hari ke depan.")


def tampil_ringkasan():
    """Menampilkan omzet, jumlah transaksi, dan total obat terjual."""
    validator.cetak_judul("RINGKASAN PENJUALAN")
    transaksi = data_manager.baca_transaksi()
    detail = data_manager.baca_detail()
    print(f"\n  Total omzet penjualan   : {validator.format_rupiah(hitung_omzet(transaksi))}")
    print(f"  Jumlah transaksi sukses : {hitung_jumlah_transaksi(transaksi)}")
    print(f"  Total obat terjual      : {hitung_total_terjual(detail)} unit")


def tampil_omzet_harian():
    """Menampilkan laporan omzet per hari."""
    validator.cetak_judul("LAPORAN OMZET HARIAN")
    laporan = omzet_harian(data_manager.baca_transaksi())
    if not laporan:
        print("\n  Belum ada transaksi.")
        return
    garis = "-" * 50
    print(garis)
    print(f"{'Tanggal':<14}{'Jml Transaksi':>16}{'Omzet':>20}")
    print(garis)
    for baris in laporan:
        omzet = validator.format_rupiah(baris["omzet"])
        print(f"{baris['tanggal']:<14}{baris['jumlah_transaksi']:>16}{omzet:>20}")
    print(garis)


def tampil_riwayat():
    """Menampilkan riwayat transaksi terbaru dan, jika diminta, detail satu transaksi."""
    validator.cetak_judul("RIWAYAT TRANSAKSI")
    semua = riwayat_terbaru(data_manager.baca_transaksi())
    if not semua:
        print("\n  Belum ada transaksi.")
        return
    daftar = semua[:BANYAK_RIWAYAT]
    garis = "-" * 76
    print(garis)
    print(f"{'No':<4}{'ID Transaksi':<18}{'Tanggal':<12}{'Waktu':<10}{'Kasir':<10}{'Total':>22}")
    print(garis)
    for no, trx in enumerate(daftar, start=1):
        total = validator.format_rupiah(trx["total"])
        print(
            f"{no:<4}{trx['id_transaksi']:<18}{trx['tanggal']:<12}"
            f"{trx['waktu']:<10}{trx['kasir'][:9]:<10}{total:>22}"
        )
    print(garis)
    print(f"  Menampilkan {len(daftar)} dari {len(semua)} transaksi (terbaru di atas).")

    id_trx = input("\n  Ketik ID transaksi untuk melihat detail (Enter = kembali): ").strip()
    if id_trx == "":
        return
    baris_detail = detail_dari_transaksi(data_manager.baca_detail(), id_trx)
    if not baris_detail:
        print(f"  Detail untuk transaksi '{id_trx}' tidak ditemukan.")
        return
    print(f"\n  Detail transaksi {id_trx.upper()}")
    print("-" * 66)
    print(f"{'Kode':<10}{'Nama':<26}{'Harga':>12}{'Jml':>6}{'Subtotal':>12}")
    print("-" * 66)
    for baris in baris_detail:
        harga = validator.format_rupiah(baris["harga"])
        subtotal = validator.format_rupiah(baris["subtotal"])
        print(
            f"{baris['kode'][:9]:<10}{baris['nama'][:24]:<26}"
            f"{harga:>12}{baris['jumlah']:>6}{subtotal:>12}"
        )
    print("-" * 66)


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------
def menu_info_stok():
    """Menu 3 - Informasi Stok Obat: semua stok (terkecil dulu) lalu peringatan stok tipis."""
    validator.cetak_judul("INFORMASI STOK OBAT")
    data_obat = data_manager.baca_obat()
    obat.tampilkan_tabel_obat(sorted(data_obat, key=ambil_stok), "Stok obat (terkecil di atas)")
    tipis = sorted(obat_stok_tipis(data_obat), key=ambil_stok)
    if tipis:
        print(f"\n  [!] PERINGATAN: {len(tipis)} obat stok tipis (<= {BATAS_STOK_TIPIS}), segera restok:")
        for data in tipis:
            print(f"      - {data['kode']} {data['nama']} (sisa {data['stok']})")
    else:
        print("\n  Semua stok aman.")
    validator.tekan_enter()


def menu_info_kedaluwarsa():
    """Menu 4 - Informasi Kedaluwarsa: obat yang sudah dan akan segera kedaluwarsa."""
    validator.cetak_judul("INFORMASI KEDALUWARSA")
    data_obat = data_manager.baca_obat()
    tampilkan_tabel_exp(obat_expired(data_obat), "SUDAH KEDALUWARSA (tidak bisa dijual):")
    tampilkan_tabel_exp(
        obat_segera_expired(data_obat),
        f"AKAN KEDALUWARSA dalam {BATAS_HARI_EXP} hari:",
    )
    validator.tekan_enter()


def menu_statistik():
    """Menu 5 - Statistik dan Laporan (submenu berulang sampai memilih 0)."""
    while True:
        validator.cetak_judul("STATISTIK DAN LAPORAN")
        print("  1. Stok tipis")
        print("  2. Obat expired")
        print("  3. Obat segera expired (<= 30 hari)")
        print("  4. Ringkasan (omzet, transaksi, obat terjual)")
        print("  5. Omzet harian")
        print("  6. Riwayat transaksi")
        print("  0. Kembali ke menu utama")
        pilihan = validator.input_pilihan("\n  Pilih menu: ", ["0", "1", "2", "3", "4", "5", "6"])
        if pilihan == "0":
            break
        elif pilihan == "1":
            tampil_stok_tipis()
        elif pilihan == "2":
            tampil_expired()
        elif pilihan == "3":
            tampil_segera_expired()
        elif pilihan == "4":
            tampil_ringkasan()
        elif pilihan == "5":
            tampil_omzet_harian()
        elif pilihan == "6":
            tampil_riwayat()
        validator.tekan_enter()
