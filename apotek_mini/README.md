# Apotek Mini - Sistem Kasir dan Manajemen Stok

Program terminal (CLI) berbahasa Python untuk mengelola obat, melayani penjualan,
dan membuat laporan sederhana di apotek kecil. Data disimpan di file CSV.

## 1. Kebutuhan

- Python 3.8 atau lebih baru (cek dengan `python --version`).
- Tidak perlu install apa pun (hanya memakai modul bawaan: `csv`, `os`, `hashlib`, `datetime`, `time`).

## 2. Struktur Folder

```text
apotek_mini/
├── main.py            program utama + menu (jalankan file ini)
├── auth.py            login, logout, hash password, hak akses
├── data_manager.py    baca dan simpan semua file CSV
├── obat.py            CRUD data obat
├── kasir.py           keranjang, pembayaran, stok, struk
├── statistik.py       omzet, peringatan stok/kedaluwarsa, laporan
├── validator.py       validasi input dan tanggal, format rupiah
├── setup_proyek.py    skrip bantu Tahap 1 (membuat kerangka, opsional)
└── data/
    ├── obat.csv
    ├── admin.csv
    ├── transaksi.csv
    └── detail_transaksi.csv
```

Hubungan antarfile: `main.py` memanggil `auth`, `obat`, `kasir`, `statistik`.
Semuanya memakai `data_manager` (data) dan `validator` (input).
`data_manager.py` dan `validator.py` tidak meng-import file proyek lain.

## 3. Cara Menjalankan

1. Buka terminal di dalam folder `apotek_mini` (di VS Code: Terminal > New Terminal).
2. Jalankan:

   ```text
   python main.py
   ```

   Di macOS/Linux bisa jadi perintahnya `python3 main.py`.
3. Jangan pindahkan `main.py` keluar dari folder ini, karena semua file `.py` dan folder `data/` harus berdampingan.

### Pemakaian pertama

Saat `admin.csv` masih kosong, program otomatis membuat dua akun dan 8 obat contoh
(sebagian sengaja stok tipis, hampir expired, dan sudah expired agar peringatannya bisa dicoba):

| Peran | Username | Password |
| --- | --- | --- |
| Admin | `admin` | `admin123` |
| Kasir | `kasir` | `kasir123` |

## 4. Panduan Penggunaan

### Login

- Masukkan username dan password (username tidak membedakan huruf besar/kecil).
- Salah 3 kali: login terkunci 30 detik dengan hitung mundur, lalu boleh mencoba lagi.
- Ketik `keluar` pada username untuk menutup program.

### Hak akses

| Menu | Admin | Kasir |
| --- | --- | --- |
| 1. Manajemen Data Obat | ya | tidak |
| 2. Transaksi Kasir | ya | ya |
| 3. Informasi Stok Obat | ya | ya |
| 4. Informasi Kedaluwarsa | ya | ya |
| 5. Statistik dan Laporan | ya | tidak |
| 6. Logout dan Keluar | ya | ya |

Di bagian atas menu utama selalu tampil peringatan singkat jika ada obat stok tipis,
expired, atau akan expired dalam 30 hari.

### Menu 1 - Manajemen Data Obat (admin)

| Pilihan | Fungsi | Catatan |
| --- | --- | --- |
| 1 | Tambah obat | Kode harus unik. Harga minimal 1, stok minimal 0, EXP format `YYYY-MM-DD` |
| 2 | Tampilkan semua obat | Tabel kode, nama, harga, stok, EXP |
| 3 | Cari obat | Ketik sebagian kode atau nama, misalnya `para` |
| 4 | Ubah data obat | Tekan Enter pada bagian yang tidak ingin diubah. Kode tidak bisa diubah |
| 5 | Hapus obat | Ada konfirmasi y/n |
| 0 | Kembali | |

### Menu 2 - Transaksi Kasir

1. Program menampilkan daftar obat.
2. Ketik **kode obat**, lalu **jumlah beli** (ketik `0` untuk membatalkan obat itu).
3. Program menolak obat yang tidak ada, **sudah expired**, stok habis, atau jumlah melebihi stok
   (stok yang sudah ada di keranjang ikut dihitung).
4. Pilih `y` untuk menambah obat lain, `n` untuk lanjut ke pembayaran.
   (Kosongkan kode lalu Enter juga berarti selesai belanja; jika keranjang masih kosong, transaksi dibatalkan.)
5. Masukkan **uang bayar**. Jika kurang, diminta ulang. Ketik `batal` untuk membatalkan tanpa mengubah stok.
6. Setelah bayar: stok berkurang otomatis, transaksi tersimpan, dan **struk** tampil di layar.

Contoh struk:

```text
============================================
                APOTEK MINI
              STRUK PEMBELIAN
============================================
No Transaksi : TRX20261201-001
Tanggal      : 2026-12-01 10:49:17
Kasir        : admin
--------------------------------------------
Amoxicillin 500mg
  2 x Rp 12.000                    Rp 24.000
Paracetamol 500mg
  3 x Rp 5.000                     Rp 15.000
--------------------------------------------
TOTAL                              Rp 39.000
BAYAR                              Rp 50.000
KEMBALIAN                          Rp 11.000
============================================
```

### Menu 3 - Informasi Stok Obat

Semua obat diurutkan dari stok terkecil, disertai daftar peringatan stok tipis (stok 5 atau kurang).

### Menu 4 - Informasi Kedaluwarsa

Dua tabel: obat yang sudah expired (tidak bisa dijual) dan obat yang akan expired dalam 30 hari.
Obat dengan EXP hari ini masih dianggap belum expired.

### Menu 5 - Statistik dan Laporan (admin)

| Pilihan | Isi |
| --- | --- |
| 1 | Stok tipis |
| 2 | Obat expired |
| 3 | Obat segera expired (30 hari) |
| 4 | Ringkasan: total omzet, jumlah transaksi sukses, total obat terjual |
| 5 | Omzet harian |
| 6 | Riwayat transaksi (20 terbaru). Ketik ID transaksi untuk melihat rinciannya |

### Menu 6 - Logout dan Keluar

Pilih `1` untuk logout (kembali ke login, bisa ganti akun) atau `2` untuk menutup program.
Menekan `Ctrl+C` kapan saja juga menutup program dengan rapi.

## 5. Format File CSV (folder `data/`)

| File | Kolom |
| --- | --- |
| obat.csv | kode, nama, harga, stok, exp |
| admin.csv | username, password_hash, role |
| transaksi.csv | id_transaksi, tanggal, waktu, kasir, total, bayar, kembalian |
| detail_transaksi.csv | id_transaksi, kode, nama, harga, jumlah, subtotal |

Password di `admin.csv` disimpan sebagai hash SHA-256, bukan teks biasa.
Detail transaksi menyimpan nama dan harga saat transaksi terjadi, jadi riwayat tidak
berubah walaupun harga obat diedit kemudian.

## 6. Tips Perawatan Data

**Menambah akun baru.** Buat hash password, lalu tambahkan satu baris ke `data/admin.csv`:

```text
python -c "import auth; print(auth.hash_password('passwordbaru'))"
```

```text
budi,<hash_hasil_perintah_di_atas>,kasir
```

Role harus `admin` atau `kasir`.

**Mengulang dari awal.** Hapus isi `data/*.csv` sampai tinggal baris header
(atau hapus keempat file CSV; program membuat ulang yang hilang).
Jika `admin.csv` kosong, akun awal dibuat lagi, dan obat contoh ditambahkan bila `obat.csv` juga kosong.

## 7. Jika Ada Masalah

| Masalah | Penyebab dan solusi |
| --- | --- |
| `python` tidak dikenali | Coba `python3 main.py` atau `py main.py` (Windows) |
| `ModuleNotFoundError: No module named 'auth'` | Jalankan dari dalam folder `apotek_mini`, dan pastikan semua file `.py` ada |
| "Gagal menyimpan ... CSV" | File sedang dibuka di Excel. Tutup dulu, lalu ulangi |
| "Satu baris ... dilewati karena datanya rusak" | Ada baris CSV yang harga/stok-nya bukan angka atau kolomnya kurang. Perbaiki barisnya |
| Tanggal EXP ditolak | Gunakan format `YYYY-MM-DD` dengan tanggal yang ada, contoh `2027-12-31` |
| Password terlihat saat diketik | Disengaja: `input()` dipakai agar jalan di semua terminal dan IDE |

## 8. Uji Cepat (checklist)

- [ ] Login salah 3 kali: muncul hitung mundur 30 detik, lalu bisa login lagi.
- [ ] Login `kasir`: menu 1 dan 5 tidak tampil dan ditolak jika diketik.
- [ ] Tambah obat dengan kode yang sudah ada: ditolak.
- [ ] Harga `-5`, kosong, atau `abc`: ditolak dan diminta ulang.
- [ ] Jual obat expired (`OBT006` pada data contoh): ditolak.
- [ ] Beli melebihi stok: ditolak.
- [ ] Bayar kurang dari total: diminta ulang. Bayar lebih: kembalian benar.
- [ ] Setelah bayar, stok di menu 3 berkurang, dan transaksi muncul di menu 5 > 6.
- [ ] Tutup program lalu buka lagi: data tetap ada.
