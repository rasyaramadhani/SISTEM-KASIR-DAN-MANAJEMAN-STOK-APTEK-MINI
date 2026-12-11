"""auth.py - Sistem login dan logout.

Aturan login:
  - Banyak akun, tiap akun punya username, password (disimpan sebagai hash
    SHA-256, bukan teks biasa), dan role: "admin" atau "kasir".
  - Salah memasukkan username/password 3 kali -> terkunci 30 detik,
    lalu hitungan percobaan diulang dari 0.
  - Mengetik "keluar" pada username menutup program.
"""

import hashlib
import sys
import time

import data_manager
import validator

MAKS_PERCOBAAN = 3
JEDA_DETIK = 30

# Nomor menu yang boleh dibuka oleh tiap peran.
HAK_AKSES = {
    "admin": ["1", "2", "3", "4", "5", "6"],
    "kasir": ["2", "3", "4", "6"],
}

# Akun yang dibuat otomatis saat program dijalankan pertama kali.
AKUN_AWAL = [
    ("admin", "admin123", "admin"),
    ("kasir", "kasir123", "kasir"),
]


# ---------------------------------------------------------------------------
# Logika (tanpa input/print)
# ---------------------------------------------------------------------------
def hash_password(password):
    """Mengubah password menjadi hash SHA-256 (teks heksadesimal 64 karakter)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def cari_akun(data_admin, username, password):
    """Mencari akun yang username dan hash password-nya cocok.

    Username tidak membedakan huruf besar/kecil. Mengembalikan dictionary
    akun jika cocok, atau None jika tidak ada yang cocok.
    """
    hash_input = hash_password(password)
    for akun in data_admin:
        if akun["username"].lower() == username.strip().lower():
            if akun["password_hash"] == hash_input:
                return akun
    return None


def punya_akses(role, nomor_menu):
    """Memeriksa apakah sebuah peran boleh membuka menu bernomor tertentu."""
    return nomor_menu in HAK_AKSES.get(role, [])


def siapkan_akun_awal():
    """Membuat akun awal (admin dan kasir) jika admin.csv masih kosong.

    Mengembalikan True jika akun baru dibuat, False jika sudah ada akun.
    """
    if data_manager.baca_admin():
        return False
    data_admin = []
    for username, password, role in AKUN_AWAL:
        data_admin.append({
            "username": username,
            "password_hash": hash_password(password),
            "role": role,
        })
    return data_manager.simpan_admin(data_admin)


# ---------------------------------------------------------------------------
# Tampilan / interaksi
# ---------------------------------------------------------------------------
def bersihkan_ketikan():
    """Membuang ketikan yang masuk selama jeda, supaya input benar-benar diblokir."""
    try:
        import msvcrt  # hanya ada di Windows
        while msvcrt.kbhit():
            msvcrt.getch()
    except ImportError:
        try:
            import termios  # macOS / Linux
            termios.tcflush(sys.stdin, termios.TCIFLUSH)
        except Exception:
            pass  # bukan terminal sungguhan (misalnya IDE): abaikan saja


def jalankan_jeda(detik=None):
    """Menampilkan hitung mundur dan menahan program selama 'detik' detik."""
    if detik is None:
        detik = JEDA_DETIK
    print(f"\n  Terlalu banyak percobaan salah. Login terkunci {detik} detik.")
    for sisa in range(detik, 0, -1):
        print(f"\r  Coba lagi dalam {sisa:>2} detik...", end="", flush=True)
        time.sleep(1)
    print("\r" + " " * 40 + "\r", end="")
    bersihkan_ketikan()


def login():
    """Proses login sesuai flowchart.

    Meminta username dan password sampai benar. Setiap salah menambah hitungan;
    pada kesalahan ke-3 program menunggu 30 detik lalu hitungan diulang.
    Mengembalikan dictionary akun jika berhasil, atau None jika pengguna
    mengetik 'keluar' pada username.
    """
    data_admin = data_manager.baca_admin()
    percobaan = 0
    validator.cetak_judul("LOGIN APOTEK MINI")
    print("  (ketik 'keluar' pada username untuk menutup program)\n")
    while True:
        username = validator.input_tidak_kosong("  Username : ")
        if username.lower() == "keluar":
            return None
        password = validator.input_tidak_kosong("  Password : ")
        akun = cari_akun(data_admin, username, password)
        if akun is not None:
            print(f"\n  Login berhasil. Selamat datang, {akun['username']} ({akun['role']}).")
            return akun
        percobaan += 1
        print(f"  Username atau password salah. (percobaan {percobaan} dari {MAKS_PERCOBAAN})")
        if percobaan >= MAKS_PERCOBAAN:
            jalankan_jeda()
            percobaan = 0


def logout(akun):
    """Mencetak pesan logout untuk akun yang sedang aktif."""
    print(f"\n  {akun['username']} telah logout. Sampai jumpa!")
