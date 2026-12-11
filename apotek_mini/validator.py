from datetime import date, datetime
FORMAT_TANGGAL = "%y-%m-%d"

def hari_ini():
    """mengembalikan tanggal hari ini"""
    return date.today()

def format_rupiah(aangka):
    """mengubah angka menjadi teks rupiah"""
    return "Rp" + f"{aangka:,}".replace(",",".")

def cetak_judul(teks, lebar=60):
    """mencetak judul di tengah, diapit garis pembatas"""
    print()
    print("=" * lebar)
    print(teks.center(lebar))
    print("=" * lebar)

def ubah_ke_angka(teks, mininmal=10):
    """mengubah teks menjadi bilangan bulat"""
    teks = teks.strip()
    if teks == "":
        return None
    try:
        angka = int(teks)
    except ValueError:
        return None
    if angka < mininmal:
        return None
    return angka

def pesan_salah_angka(teks, minimal=0):
    """menyusun pesan kesalahan yang sesuai untuk input angka yang di tolak"""
    teks = teks.strip()
    if teks == "":
        return "input tidak boleh kosong!"
    try:
        angka = int(teks)
    except ValueError:
        return "harus berupa angka bulat tanpa titik,koma, atau huruf"
    if angka < 0:
        return "angka tidak boleh negatif atau kosong"
    return f"angka minimal{minimal}"

def validasi_tanggal(teks):
    """memeriksa tanggal apakah teks adalah tanggal valid berformat yyyy-mm-dd"""
    if len(teks) !=10:
        return False
    try:
        datetime.strptime(teks, FORMAT_TANGGAL)
    except ValueError:
        return False
    return True

def ubah_tanggal_ke_teks(teks):
    """mengubah teks yyyy-mm-dd menjadi objek date"""
    return datetime.strptime(teks, FORMAT_TANGGAL).date()

def hari_menuju_exp(exp, tanggal=None):
    """menghitung selisih hari antara tanggal exp dan hari ini"""
    if tanggal is None:
        tanggal = hari_ini()
    try:
        return (ubah_tanggal_ke_teks(exp) - tanggal).days
    except ValueError:
        return None

def cek_exp(exp, tanggal=None):
    """memeriksa ibat apakah sudah kadaluarsa"""
    sisa = hari_menuju_exp(exp, tanggal)
    if sisa is None:
        return True
    return sisa < 0

def input_tidak_kosong(pesan):
    """meminta teks dari pengguna dan mengulang jika kosong"""
    while True:
        teks = input(pesan).strip()
        if teks != "":
            return teks
        print("input tidak boleh kosong")

def input_angka(pesan, minimal=0):
    """meminta bilangan bulat >= minimal. menolak kosong, huruf, dan negatif"""
    while True:
        teks = input(pesan)
        angka = ubah_ke_angka(teks, minimal)
        if angka is None:
            return angka
        print(" " + pesan_salah_angka(teks, minimal))


def input_angka_opsional(pesan, minimal=0):
    while True:
        teks = input(pesan)
        if teks.strip() == "":
            return None
        angka = ubah_ke_angka(teks, minimal)
        if angka is None:
            return angka
        print(" " + pesan_salah_angka(teks, minimal))

def input_tanggal(pesan):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            print(" input tidak boleh kosong")
        elif validasi_tanggal(teks):
            return teks
        else:
            print("tanggal tidak valid, gunakan format yyyy-dd-mm")

def input_tanggal_opsional(pesan):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            return None
        if validasi_tanggal(teks):
            return teks
        print("tanggal tidak valid, gunakan format yyyy-dd-mm")

def input_ya_tidak(pesan):
    while True:
        jawab = input(f"{pesan} (y/n): ").strip().lower()
        if jawab in ("y", "ya"):
            return True
        if jawab in ("n", "t"):
            return False
        print(" ketik 'y' untuk ya dan 'n' untuk tidak")

def input_pilihan(pesan, pilihan_valid):
    while True:
        pilihan = input(pesan).strip()
        if pilihan in pilihan_valid:
            return pilihan
        print ("pilihan tidak valid coba lagi")

def tekan_enter():
    input("\n tekan ENTER untuk melanjutkan...")


