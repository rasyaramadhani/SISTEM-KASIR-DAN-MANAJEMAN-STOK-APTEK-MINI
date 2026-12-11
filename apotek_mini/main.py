"""main.py - Program utama dan navigasi menu Apotek Mini.

Cara menjalankan (dari dalam folder apotek_mini):
    python main.py

File ini hanya mengatur alur: login -> menu utama -> memanggil modul lain.
Seluruh logika ada di auth.py, obat.py, kasir.py, statistik.py,
data_manager.py, dan validator.py.
"""

import auth
import data_manager
import kasir
import obat
import statistik
import validator

# Nomor menu -> nama menu. Tiap peran hanya melihat menu yang boleh diaksesnya.
NAMA_MENU = {
    "1": "Manajemen Data Obat",
    "2": "Transaksi Kasir",
    "3": "Informasi Stok Obat",
    "4": "Informasi Kedaluwarsa",
    "5": "Statistik dan Laporan",
    "6": "Logout dan Keluar",
}


def siapkan_awal():
    """Menyiapkan folder/file data dan, pada pemakaian pertama, akun serta obat contoh.

    Mengembalikan True jika program siap dijalankan, False jika gagal.
    """
    if not data_manager.siapkan_file_data():
        return False
    if auth.siapkan_akun_awal():
        print("\n  Pemakaian pertama: akun awal telah dibuat.")
        print("    Admin : username 'admin' / password 'admin123'")
        print("    Kasir : username 'kasir' / password 'kasir123'")
        if not data_manager.baca_obat():  # obat contoh hanya jika obat.csv masih kosong
            obat.isi_data_contoh()
            print("  8 obat contoh juga ditambahkan agar fitur bisa langsung dicoba.")
    return True


def tampilkan_menu(akun):
    """Mencetak menu utama sesuai peran akun yang sedang login."""
    validator.cetak_judul("APOTEK MINI - MENU UTAMA")
    print(f"  Pengguna: {akun['username']}  |  Peran: {akun['role']}")
    statistik.tampilkan_peringatan_singkat()
    print()
    for nomor, nama in NAMA_MENU.items():
        if auth.punya_akses(akun["role"], nomor):
            print(f"  {nomor}. {nama}")


def menu_logout_keluar():
    """Menu 6: memilih logout (ganti akun), keluar program, atau batal.

    Mengembalikan 'logout', 'keluar', atau 'lanjut'.
    """
    print("\n  1. Logout (kembali ke halaman login)")
    print("  2. Keluar dari program")
    print("  0. Batal")
    pilihan = validator.input_pilihan("  Pilih: ", ["0", "1", "2"])
    if pilihan == "1":
        return "logout"
    if pilihan == "2":
        return "keluar"
    return "lanjut"


def proses_menu(pilihan, akun):
    """Menjalankan menu yang dipilih setelah memeriksa hak akses.

    Mengembalikan 'lanjut' (tetap di menu utama), 'logout', atau 'keluar'.
    """
    if not auth.punya_akses(akun["role"], pilihan):
        print("  Pilihan tidak valid atau Anda tidak punya akses ke menu itu.")
        return "lanjut"
    if pilihan == "1":
        obat.menu_obat()
    elif pilihan == "2":
        kasir.menu_kasir(akun)
    elif pilihan == "3":
        statistik.menu_info_stok()
    elif pilihan == "4":
        statistik.menu_info_kedaluwarsa()
    elif pilihan == "5":
        statistik.menu_statistik()
    elif pilihan == "6":
        return menu_logout_keluar()
    return "lanjut"


def jalankan_sesi(akun):
    """Perulangan menu utama untuk satu akun. Mengembalikan 'logout' atau 'keluar'."""
    while True:
        tampilkan_menu(akun)
        pilihan = input("\n  Pilih menu: ").strip()
        try:
            hasil = proses_menu(pilihan, akun)
        except EOFError:
            raise  # input ditutup: biarkan main() mengakhiri program
        except Exception as error:  # jaring pengaman: jangan sampai program crash
            print(f"\n  Terjadi kesalahan tak terduga: {error}")
            print("  Program tetap berjalan, kembali ke menu utama.")
            hasil = "lanjut"
        if hasil in ("logout", "keluar"):
            return hasil


def main():
    """Fungsi utama (entry point): login -> menu utama, berulang sampai keluar."""
    try:
        if not siapkan_awal():
            print("  Program tidak bisa dimulai. Periksa izin akses folder.")
            return
        while True:
            akun = auth.login()
            if akun is None:  # pengguna mengetik 'keluar' pada login
                break
            hasil = jalankan_sesi(akun)
            if hasil == "logout":
                auth.logout(akun)
            else:
                break
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Program dihentikan.")
    print("\n  Terima kasih telah menggunakan Apotek Mini.\n")


if __name__ == "__main__":
    main()
