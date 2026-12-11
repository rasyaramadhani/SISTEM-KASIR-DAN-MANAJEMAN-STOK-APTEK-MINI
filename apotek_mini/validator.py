"""validator.py - Validasi input, tanggal, dan format tampilan.

File ini hanya memakai modul bawaan Python dan tidak meng-import file
proyek lain, sehingga aman dipakai oleh semua modul.

Isi file:
  - Fungsi "murni" (tanpa input/print): ubah_ke_angka, validasi_tanggal,
    cek_expired, hari_menuju_exp, format_rupiah.
  - Fungsi interaktif (memakai input): input_tidak_kosong, input_angka,
    input_tanggal, input_ya_tidak, input_pilihan, dst. Semuanya mengulang
    pertanyaan sampai jawabannya benar, jadi program tidak crash.
"""

from datetime import date, datetime

FORMAT_TANGGAL = "%Y-%m-%d"


# ---------------------------------------------------------------------------
# Format tampilan
# ---------------------------------------------------------------------------
def hari_ini():
    """Mengembalikan tanggal hari ini (objek date)."""
    return date.today()


def format_rupiah(angka):
    """Mengubah angka menjadi teks rupiah. Contoh: 15000 -> 'Rp 15.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


def cetak_judul(teks, lebar=60):
    """Mencetak judul di tengah, diapit garis pembatas."""
    print()
    print("=" * lebar)
    print(teks.center(lebar))
    print("=" * lebar)


# ---------------------------------------------------------------------------
# Validasi angka
# ---------------------------------------------------------------------------
def ubah_ke_angka(teks, minimal=0):
    """Mengubah teks menjadi bilangan bulat.

    Mengembalikan None jika teks kosong, bukan angka bulat,
    atau lebih kecil dari nilai minimal (misalnya angka negatif).
    """
    teks = teks.strip()
    if teks == "":
        return None
    try:
        angka = int(teks)
    except ValueError:
        return None
    if angka < minimal:
        return None
    return angka


def pesan_salah_angka(teks, minimal=0):
    """Menyusun pesan kesalahan yang sesuai untuk input angka yang ditolak."""
    teks = teks.strip()
    if teks == "":
        return "Input tidak boleh kosong."
    try:
        angka = int(teks)
    except ValueError:
        return "Harus berupa angka bulat (tanpa titik, koma, atau huruf)."
    if angka < 0:
        return "Angka tidak boleh negatif."
    return f"Angka minimal {minimal}."


# ---------------------------------------------------------------------------
# Validasi tanggal
# ---------------------------------------------------------------------------
def validasi_tanggal(teks):
    """Memeriksa apakah teks adalah tanggal valid berformat YYYY-MM-DD.

    Mengembalikan True jika valid, False jika tidak.
    """
    if len(teks) != 10:
        return False
    try:
        datetime.strptime(teks, FORMAT_TANGGAL)
    except ValueError:
        return False
    return True


def ubah_ke_tanggal(teks):
    """Mengubah teks 'YYYY-MM-DD' menjadi objek date.

    Memunculkan ValueError jika teks bukan tanggal yang valid.
    """
    return datetime.strptime(teks, FORMAT_TANGGAL).date()


def hari_menuju_exp(exp, tanggal=None):
    """Menghitung selisih hari antara tanggal EXP dan hari ini.

    Hasil positif = masih berapa hari lagi, 0 = kedaluwarsa hari ini,
    negatif = sudah lewat. Mengembalikan None jika format EXP rusak.
    """
    if tanggal is None:
        tanggal = hari_ini()
    try:
        return (ubah_ke_tanggal(exp) - tanggal).days
    except ValueError:
        return None


def cek_expired(exp, tanggal=None):
    """Memeriksa apakah obat sudah kedaluwarsa.

    Obat dianggap expired jika tanggal EXP sudah lewat (sebelum hari ini).
    Tanggal EXP yang rusak dianggap expired supaya obat tidak terjual.
    """
    sisa = hari_menuju_exp(exp, tanggal)
    if sisa is None:
        return True
    return sisa < 0


# ---------------------------------------------------------------------------
# Input interaktif (mengulang sampai benar)
# ---------------------------------------------------------------------------
def input_tidak_kosong(pesan):
    """Meminta teks dari pengguna dan mengulang jika kosong."""
    while True:
        teks = input(pesan).strip()
        if teks != "":
            return teks
        print("  Input tidak boleh kosong.")


def input_angka(pesan, minimal=0):
    """Meminta bilangan bulat >= minimal. Menolak kosong, huruf, dan negatif."""
    while True:
        teks = input(pesan)
        angka = ubah_ke_angka(teks, minimal)
        if angka is not None:
            return angka
        print("  " + pesan_salah_angka(teks, minimal))


def input_angka_opsional(pesan, minimal=0):
    """Seperti input_angka, tetapi Enter (kosong) diperbolehkan.

    Mengembalikan None jika dikosongkan (artinya: jangan diubah).
    """
    while True:
        teks = input(pesan)
        if teks.strip() == "":
            return None
        angka = ubah_ke_angka(teks, minimal)
        if angka is not None:
            return angka
        print("  " + pesan_salah_angka(teks, minimal))


def input_tanggal(pesan):
    """Meminta tanggal berformat YYYY-MM-DD dan mengulang jika salah."""
    while True:
        teks = input(pesan).strip()
        if teks == "":
            print("  Input tidak boleh kosong.")
        elif validasi_tanggal(teks):
            return teks
        else:
            print("  Tanggal tidak valid. Gunakan format YYYY-MM-DD, contoh 2027-12-31.")


def input_tanggal_opsional(pesan):
    """Seperti input_tanggal, tetapi Enter (kosong) diperbolehkan (None)."""
    while True:
        teks = input(pesan).strip()
        if teks == "":
            return None
        if validasi_tanggal(teks):
            return teks
        print("  Tanggal tidak valid. Gunakan format YYYY-MM-DD, contoh 2027-12-31.")


def input_ya_tidak(pesan):
    """Mengajukan pertanyaan ya/tidak. Mengembalikan True untuk 'y', False untuk 'n'."""
    while True:
        jawab = input(f"{pesan} (y/n): ").strip().lower()
        if jawab in ("y", "ya"):
            return True
        if jawab in ("n", "t", "tidak"):
            return False
        print("  Ketik y untuk ya atau n untuk tidak.")


def input_pilihan(pesan, pilihan_valid):
    """Meminta pilihan menu yang harus ada di daftar pilihan_valid."""
    while True:
        pilihan = input(pesan).strip()
        if pilihan in pilihan_valid:
            return pilihan
        print("  Pilihan tidak valid, coba lagi.")


def tekan_enter():
    """Menjeda layar sampai pengguna menekan Enter."""
    input("\n  Tekan Enter untuk melanjutkan...")
