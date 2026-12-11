"""kasir.py - Transaksi kasir: keranjang, pembayaran, stok, dan struk.

Dibagi dua bagian:
  1. Fungsi logika (hitung_total, cek_stok, kurangi_stok, ...) -> hanya
     menghitung dan mengembalikan nilai (return), tanpa input/print.
  2. Fungsi tampilan (tampilkan_keranjang, cetak_struk, menu_kasir) -> yang
     berinteraksi dengan pengguna.

Keranjang = list berisi dictionary:
    {"kode": "OBT001", "nama": "Paracetamol", "harga": 5000, "jumlah": 3, "subtotal": 15000}
"""

from datetime import datetime

import data_manager
import obat
import validator

LEBAR_STRUK = 44


# ---------------------------------------------------------------------------
# Logika perhitungan (tanpa input/print)
# ---------------------------------------------------------------------------
def hitung_subtotal(harga, jumlah):
    """Subtotal = harga satuan x jumlah beli."""
    return harga * jumlah


def hitung_total(keranjang):
    """Menjumlahkan semua subtotal di keranjang."""
    total = 0
    for item in keranjang:
        total += item["subtotal"]
    return total


def hitung_kembalian(total, bayar):
    """Kembalian = uang bayar - total belanja."""
    return bayar - total


def jumlah_di_keranjang(keranjang, kode):
    """Mengembalikan jumlah obat berkode tertentu yang sudah ada di keranjang."""
    for item in keranjang:
        if item["kode"] == kode:
            return item["jumlah"]
    return 0


def cek_obat_bisa_dijual(data, tanggal=None):
    """Memeriksa apakah obat boleh dijual (belum expired dan stok > 0).

    Mengembalikan pasangan (bisa, alasan). 'alasan' kosong jika bisa dijual.
    """
    if validator.cek_expired(data["exp"], tanggal):
        return False, f"Obat sudah kedaluwarsa ({data['exp']}), TIDAK boleh dijual."
    if data["stok"] <= 0:
        return False, "Stok obat habis."
    return True, ""


def cek_jumlah_valid(data, jumlah, sudah_di_keranjang):
    """Memeriksa apakah jumlah yang diminta masih tersedia di stok.

    Stok yang tersedia = stok obat - jumlah yang sudah ada di keranjang.
    Mengembalikan pasangan (valid, pesan).
    """
    tersedia = data["stok"] - sudah_di_keranjang
    if jumlah > tersedia:
        return False, f"Stok tidak cukup. Yang tersedia: {tersedia}."
    return True, ""


def tambah_ke_keranjang(keranjang, data, jumlah):
    """Menambahkan obat ke keranjang. Jika obat sudah ada, jumlahnya ditambah."""
    for item in keranjang:
        if item["kode"] == data["kode"]:
            item["jumlah"] += jumlah
            item["subtotal"] = hitung_subtotal(item["harga"], item["jumlah"])
            return
    keranjang.append({
        "kode": data["kode"],
        "nama": data["nama"],
        "harga": data["harga"],
        "jumlah": jumlah,
        "subtotal": hitung_subtotal(data["harga"], jumlah),
    })


def kurangi_stok(data_obat, keranjang):
    """Mengurangi stok setiap obat di data_obat sesuai isi keranjang."""
    for item in keranjang:
        data = obat.cari_by_kode(data_obat, item["kode"])
        if data is not None:
            data["stok"] -= item["jumlah"]


def buat_id_transaksi(data_transaksi, tanggal):
    """Membuat ID unik per hari, contoh: TRX20261201-001, TRX20261201-002, ..."""
    awalan = "TRX" + tanggal.strftime("%Y%m%d")
    urutan = 1
    for transaksi in data_transaksi:
        if transaksi["id_transaksi"].startswith(awalan):
            urutan += 1
    return f"{awalan}-{urutan:03d}"


def buat_data_transaksi(id_transaksi, waktu, kasir, total, bayar, kembalian):
    """Menyusun dictionary satu transaksi (satu baris transaksi.csv)."""
    return {
        "id_transaksi": id_transaksi,
        "tanggal": waktu.strftime("%Y-%m-%d"),
        "waktu": waktu.strftime("%H:%M:%S"),
        "kasir": kasir,
        "total": total,
        "bayar": bayar,
        "kembalian": kembalian,
    }


def buat_detail_transaksi(id_transaksi, keranjang):
    """Mengubah isi keranjang menjadi baris-baris detail_transaksi.csv."""
    daftar = []
    for item in keranjang:
        daftar.append({
            "id_transaksi": id_transaksi,
            "kode": item["kode"],
            "nama": item["nama"],
            "harga": item["harga"],
            "jumlah": item["jumlah"],
            "subtotal": item["subtotal"],
        })
    return daftar


def buat_teks_struk(transaksi, keranjang):
    """Menyusun teks struk lengkap dan mengembalikannya sebagai satu string."""
    garis_tebal = "=" * LEBAR_STRUK
    garis_tipis = "-" * LEBAR_STRUK
    baris = [
        garis_tebal,
        "APOTEK MINI".center(LEBAR_STRUK),
        "STRUK PEMBELIAN".center(LEBAR_STRUK),
        garis_tebal,
        f"No Transaksi : {transaksi['id_transaksi']}",
        f"Tanggal      : {transaksi['tanggal']} {transaksi['waktu']}",
        f"Kasir        : {transaksi['kasir']}",
        garis_tipis,
    ]
    for item in keranjang:
        baris.append(item["nama"][:LEBAR_STRUK])
        rincian = f"{item['jumlah']} x {validator.format_rupiah(item['harga'])}"
        subtotal = validator.format_rupiah(item["subtotal"])
        baris.append(f"  {rincian:<24}{subtotal:>18}")
    baris.append(garis_tipis)
    baris.append(f"{'TOTAL':<24}{validator.format_rupiah(transaksi['total']):>20}")
    baris.append(f"{'BAYAR':<24}{validator.format_rupiah(transaksi['bayar']):>20}")
    baris.append(f"{'KEMBALIAN':<24}{validator.format_rupiah(transaksi['kembalian']):>20}")
    baris.append(garis_tebal)
    baris.append("Terima kasih, semoga lekas sembuh!".center(LEBAR_STRUK))
    baris.append(garis_tebal)
    return "\n".join(baris)


# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
def tampilkan_keranjang(keranjang):
    """Mencetak isi keranjang belanja sebagai tabel beserta totalnya."""
    garis = "-" * 72
    print("\n  KERANJANG BELANJA")
    print(garis)
    print(f"{'No':<4}{'Kode':<10}{'Nama':<24}{'Harga':>12}{'Jml':>6}{'Subtotal':>16}")
    print(garis)
    for no, item in enumerate(keranjang, start=1):
        harga = validator.format_rupiah(item["harga"])
        subtotal = validator.format_rupiah(item["subtotal"])
        print(
            f"{no:<4}{item['kode'][:9]:<10}{item['nama'][:22]:<24}"
            f"{harga:>12}{item['jumlah']:>6}{subtotal:>16}"
        )
    print(garis)
    print(f"{'TOTAL':<56}{validator.format_rupiah(hitung_total(keranjang)):>16}")


def cetak_struk(transaksi, keranjang):
    """Menampilkan struk transaksi di layar."""
    print()
    print(buat_teks_struk(transaksi, keranjang))


# ---------------------------------------------------------------------------
# Alur transaksi
# ---------------------------------------------------------------------------
def isi_keranjang(data_obat):
    """Tahap 1: kasir memasukkan obat ke keranjang sampai selesai.

    Mengembalikan keranjang (list). Keranjang kosong berarti dibatalkan.
    """
    keranjang = []
    print("\n  Ketik kode obat untuk memasukkan ke keranjang.")
    print("  Kosongkan kode (Enter) untuk selesai / membatalkan.")
    while True:
        kode = input("\n  Kode obat: ").strip()
        if kode == "":
            break
        data = obat.cari_by_kode(data_obat, kode)
        if data is None:
            print(f"  Kode {kode.upper()} tidak ditemukan.")
            continue
        bisa, alasan = cek_obat_bisa_dijual(data)
        if not bisa:
            print("  " + alasan)
            continue
        sudah = jumlah_di_keranjang(keranjang, data["kode"])
        tersedia = data["stok"] - sudah
        if tersedia <= 0:
            print("  Seluruh stok obat ini sudah ada di keranjang.")
            continue
        harga = validator.format_rupiah(data["harga"])
        print(f"  {data['nama']} - {harga} - stok tersedia: {tersedia}")

        while True:
            jumlah = validator.input_angka("  Jumlah beli (0 = batal): ", minimal=0)
            if jumlah == 0:
                break
            valid, pesan = cek_jumlah_valid(data, jumlah, sudah)
            if valid:
                break
            print("  " + pesan)
        if jumlah == 0:
            print("  Obat tidak ditambahkan.")
            continue

        tambah_ke_keranjang(keranjang, data, jumlah)
        print(f"  {data['nama']} x{jumlah} masuk keranjang.")
        tampilkan_keranjang(keranjang)
        if not validator.input_ya_tidak("\n  Tambah obat lain?"):
            break
    return keranjang


def minta_pembayaran(total):
    """Tahap 2: meminta uang bayar sampai cukup.

    Mengembalikan jumlah uang bayar, atau None jika kasir mengetik 'batal'.
    """
    while True:
        teks = input("  Uang bayar (ketik 'batal' untuk membatalkan): ").strip()
        if teks.lower() == "batal":
            return None
        bayar = validator.ubah_ke_angka(teks, minimal=1)
        if bayar is None:
            print("  " + validator.pesan_salah_angka(teks, minimal=1))
        elif bayar < total:
            kurang = validator.format_rupiah(total - bayar)
            print(f"  Uang kurang {kurang}. Masukkan uang yang cukup.")
        else:
            return bayar


def menu_kasir(akun):
    """Menu Transaksi Kasir: keranjang -> total -> bayar -> kembalian -> simpan -> struk."""
    validator.cetak_judul("TRANSAKSI KASIR")
    data_obat = data_manager.baca_obat()
    if not data_obat:
        print("\n  Belum ada data obat. Minta admin menambahkan obat terlebih dahulu.")
        validator.tekan_enter()
        return
    obat.tampilkan_tabel_obat(data_obat, "Daftar obat")

    keranjang = isi_keranjang(data_obat)
    if not keranjang:
        print("\n  Keranjang kosong, transaksi dibatalkan.")
        validator.tekan_enter()
        return

    tampilkan_keranjang(keranjang)
    total = hitung_total(keranjang)
    print(f"\n  Total yang harus dibayar: {validator.format_rupiah(total)}")
    bayar = minta_pembayaran(total)
    if bayar is None:
        print("\n  Transaksi dibatalkan. Stok tidak berubah.")
        validator.tekan_enter()
        return
    kembalian = hitung_kembalian(total, bayar)

    sekarang = datetime.now()
    id_transaksi = buat_id_transaksi(data_manager.baca_transaksi(), sekarang.date())
    transaksi = buat_data_transaksi(
        id_transaksi, sekarang, akun["username"], total, bayar, kembalian
    )
    detail = buat_detail_transaksi(id_transaksi, keranjang)

    if not data_manager.simpan_transaksi(transaksi, detail):
        print("\n  Transaksi GAGAL disimpan. Stok tidak diubah, silakan ulangi.")
        validator.tekan_enter()
        return

    kurangi_stok(data_obat, keranjang)
    if not data_manager.simpan_obat(data_obat):
        print("\n  Peringatan: stok baru gagal disimpan ke obat.csv. Periksa stok secara manual.")

    print("\n  Pembayaran berhasil!")
    cetak_struk(transaksi, keranjang)
    validator.tekan_enter()
