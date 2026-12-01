# Hasil pengujian STUDIO-02

**1 Desember 2026.** Chromium 156 di Linux, Playwright Python, server HTTP loopback, profil terisolasi, data sintetis. Katalog, lisensi, AI, dan Auto-Ping eksternal memakai mock. Tidak ada akses akun pelanggan, pesan WhatsApp nyata, pengujian backend production, atau perubahan staging.

## Regresi otomatis yang bisa diulang

Jalankan `python3 tests/studio02_browser.py` dari root repo dengan Python, Playwright, Pillow, dan Chromium. Suite menyiapkan server lokal sendiri. Git harus memiliki commit baseline dan kandidat untuk pengujian upgrade/rollback.

| Tes | Hasil | Bukti |
| --- | --- | --- |
| `test_legacy_recovery_checkout_publish_and_rollback` | Lulus | State sintetis baseline mengandung harga −250, foto, profil, katalog, kategori, proposal dan pengaturan akses. Setelah upgrade v5→v7 pada origin yang sama, state lokal tidak berubah dan cache aplikasi lain tetap ada. Produk ditandai, tak bisa dipesan, dan memblokir publikasi tanpa request. Ekspor pemulihan mempertahankan harga/foto dan mengecualikan pengaturan akses. Restore file lama dan baru memerlukan unduhan dan mempertahankan key tujuan. Publikasi mock berhasil setelah koreksi menjadi Rp27.500. Rollback ke v6 membuka produk dan foto hasil koreksi tanpa mengubah snapshot. |
| `test_input_restore_and_public_links` | Lulus | Menolak nomor pendek, hostname palsu, FTP, port nonstandar dan parameter akses berlabel token. Normalisasi nomor lokal Indonesia serta nomor internasional, dan enam tautan sesuai platform tampil. Nama dengan kutip, ampersand dan tanda kurung sudut tampil sebagai teks. Foto luar yang tidak diizinkan tidak dimuat dan dapat dipulihkan sebagai nilai arsip. State dan backup dengan enum tidak valid ditolak tanpa menimpa nilai sebelumnya. |
| `test_ai_draft_privacy_editor_and_errors` | Lulus di mock | Nama penerima, judul, dan teks manual tidak ada pada prompt proposal. Respons tertunda menjaga suntingan manual, pengguna bisa abaikan/terapkan. Respons kosong, JSON rusak, error jaringan, batas waktu 15 detik, dan pembatalan saat tutup editor diperiksa. Template manual tetap bisa digunakan. |
| `test_oauth_callback_requires_local_intent` | Lulus untuk frontend | Callback sintetis tanpa intent tidak menyimpan konfigurasi. Intent yang masih baru dengan konfirmasi menyimpan konfigurasi publik. Fragment dibersihkan. OAuth Worker dan provider nyata tidak diuji. |
| `test_responsive_layout_and_offline_cache` | Lulus | Tujuh tab dan modal produk, katalog, proposal, serta pratinjau katalog diperiksa pada 320, 360, 390, 430, 768 dan 1280 px. Tidak ada luapan dokumen/modal yang diukur. Manifest mempertahankan standalone dan scope. URL root dan index ber-query bisa dibuka offline. Aset hilang gagal sebagai aset, dan cache aplikasi lain tetap ada. |
| `test_photo_formats_capacity_and_denied_storage` | Lulus pada Chromium | JPEG, PNG dan WebP sintetis dirender lalu tersimpan sebagai WebP 800 × 800. Format yang tidak bisa dibaca menampilkan pesan tanpa merusak foto sebelumnya. Probe `ImageDecoder` melaporkan `false` untuk `image/heic`. Upload HEIC nyata dan Safari fisik belum diuji. Pada sampel bertekstur tinggi sekitar 251 KiB per foto, Chromium menyimpan 15 foto sebelum `QuotaExceededError`. Peringatan muncul untuk state besar. Simulasi kuota dan penolakan izin menampilkan pesan dan mempertahankan snapshot lama. |
| `test_two_tabs_and_restore_snapshot` | Lulus | Tab tertinggal tidak menimpa pembaruan tab lain. Perubahan baru setelah pencadangan sebelum restore membuat restore ditolak. Data tersimpan sesuai perubahan terakhir yang sah. |

## Regresi alur utama dari STUDIO-01

Suite Playwright alur utama dari audit sebelumnya dijalankan ulang dengan langkah pilih **Terapkan hasil AI**. Profil usaha, logo dan warna, kategori berpetik, tambah/ubah/hapus produk, filter/watermark foto, dua katalog, paket snack box, keranjang, ongkir motor/mobil dan draf WhatsApp lulus. Proposal manual, template, penerima, tambah/ubah/buka ulang bab, backup, restore, dua tab, dan buka ulang profil Chromium saat offline juga lulus.

- Publikasi mock mencakup pembaruan, penyaringan payload, slug lokal ganda, HTTP 409, 413, 429, dan renderer tiruan yang dibuka lewat profil lain tanpa login. Respons ini menguji frontend terhadap mock.
- Lisensi lama, hitungan kredit Worker, Gemini pribadi, dan Auto-Ping 200/503 lulus di mock. HTTP 200 tidak membuktikan jadwal Auto-Ping.
- `pdfinfo` mengonfirmasi A4 untuk katalog (3 halaman), proposal (1 halaman), dan panduan (5 halaman). Ekstraksi teks menemukan judul katalog, item snack box, bab proposal, lampiran harga, dan panduan koreksi harga warisan.
- Pemeriksaan sintaks JavaScript inline dan service worker, parsing JSON manifest, serta `git diff --check` lulus.

## Cakupan yang belum diuji

- **Staging dan production.** Source Worker, renderer publik dan konfigurasi Supabase aktif tidak tersedia. Tidak ada klaim kepemilikan slug nyata, isolasi data, limit server, RLS, OAuth server, scheduler, atau biaya provider. [Inventaris backend](BACKEND_INVENTORY_STUDIO_02.md)
- **Pemasangan standalone.** Kelayakan Chromium dan penangan event pemasangan sintetis lulus. Lingkungan menetapkan `WebAppInstallByUserEnabled=false`. Android dan iPhone fisik, mode tanpa address bar, cetak native, dan Safari/Firefox belum diuji.
- **Kapasitas foto.** Angka 15 adalah hasil satu profil Chromium pada koleksi sintetis padat. Browser, kuota, format dan detail per gambar dapat mengubah kapasitas.
