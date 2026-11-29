# Cake & Bakery Preneur Studio 01

Rilis ini menyiapkan alur lokal untuk mengelola profil toko, bank produk, beberapa katalog, dan proposal bisnis. Semua alur lokal bisa dipakai tanpa akun atau API key. File panduan pengguna diperbarui dalam aplikasi dan versi PDF.

## Perubahan

- **Profil dan produk.** Nama toko, logo, warna, kontak, dan foto produk tersimpan di browser. Harga nol atau negatif ditolak. Filter juga bekerja untuk nama kategori yang memakai tanda petik.
- **Katalog.** Pratinjau menampilkan identitas toko dan produk pilihan. Nama serta catatan pembeli tetap terisi saat jumlah produk atau metode kirim berubah. Ongkir motor dan mobil diperbarui saat jarak diketik. Pesanan WhatsApp mencantumkan jumlah, ongkir, total, serta kontak dan catatan pembeli.
- **Publikasi katalog.** Konfirmasi memberi tahu data yang akan dipublikasikan. Permintaan hanya berisi kolom publik dan produk terpilih, dengan tautan sosial dan layanan antar mengikuti pilihan tampilan. Aplikasi menolak penggunaan ulang slug oleh katalog lokal lain, memvalidasi URL hasil publikasi, dan menampilkan pesan khusus untuk HTTP 413 dan 429.
- **PDF.** Cetak menunggu gambar siap. Foto produk katalog ditampilkan utuh. Template dan lampiran daftar harga proposal tetap tersedia.
- **Penyimpanan.** Tab yang menyimpan data lama mendapat pemberitahuan dan dimuat ulang dari data terbaru. Jika kuota browser penuh, penulisan gagal dengan pesan yang jelas dan data lama tetap tersimpan.
- **Backup JSON.** Ekspor berisi data usaha, katalog, proposal, foto, dan kategori. Kunci Gemini, kode lisensi, konfigurasi Supabase, dan ID perangkat dikecualikan. Restore memvalidasi isi file, meminta unduhan cadangan, dan mempertahankan pengaturan akses di browser tujuan. Backup versi sebelumnya tetap dapat dipulihkan jika struktur data usahanya valid.
- **PWA.** Cache diperbarui agar aplikasi dan panduan dapat dibuka offline setelah aset tersedia. Browser mengutamakan versi terbaru saat koneksi tersedia.

## Layanan yang bergantung pada server

- **Katalog online** tetap menggunakan Worker yang sama. Publikasi, baca dari profil lain, pembaruan, dan penolakan konflik diuji terhadap mock. Source Worker tidak ada di repo. Aturan kepemilikan, validasi ukuran, dan batas penggunaan production belum dapat diverifikasi.
- **AI lama** tetap tersedia lewat kuota bonus dari Worker dan Gemini API key pribadi opsional. Sisa kredit berasal dari respons server. Hak pembeli paket dan kuota berbasis Member Area menunggu integrasi backend. Cloud Pro tetap terpisah dari rencana akses AI paket utama.
- **Supabase** menyimpan konfigurasi lokal dan dapat meminta Auto-Ping. Kode frontend tidak membaca atau menulis data usaha ke Supabase. Gunakan Backup JSON untuk memindahkan perangkat.

Format publikasi Worker, domain, logo, dan kunci penyimpanan pelanggan tetap kompatibel dengan rilis sebelumnya. Rilis mengikuti review ke `main` melalui pull request.
