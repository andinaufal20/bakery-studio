# Hasil pengujian Studio 01

Pengujian dilakukan pada kandidat frontend berbasis `main` commit `48de0705ae0efc1f994c019207f3e5d5672474ae`. Playwright menjalankan Chromium 156 melalui server HTTP lokal, dengan profil terisolasi, data sintetis, dan jaringan tiruan untuk integrasi. Nomor dan pesan WhatsApp tetap di dalam pengujian.

| Bagian | Hasil | Bukti |
| --- | --- | --- |
| Profil dan bank produk | Lulus | Nama, alamat, kontak, warna dan logo tersimpan setelah reload. Tambah, ubah, hapus produk dan kategori berhasil, termasuk nama kategori dengan tanda petik. Foto WebP 800 × 800 tersimpan setelah reload. Harga negatif ditolak. |
| Katalog lokal di HP | Lulus | Dua katalog memiliki pilihan produk berbeda dan edit salah satunya tidak mengubah katalog lain. Pilihan snack box ditampilkan sebagai produk terpisah dengan isi paket di deskripsi. Pratinjau grid dan list diuji, dengan cek luapan pada lebar 320, 360 dan 390 piksel. |
| Keranjang, ongkir dan WhatsApp | Lulus | Dua jenis produk menghasilkan 3 unit dan subtotal Rp 105.000. Motor 12 km menghasilkan Rp 36.000 dan ongkir minimum motor Rp 10.000. Mobil 4,5 km menghasilkan Rp 31.500 dan ongkir minimum mobil Rp 25.000. Draf WhatsApp memuat rincian, total Rp 136.500, nama, dan catatan pembeli. Pengiriman tanpa jarak dicegah. |
| Proposal tanpa AI | Lulus | Template snack box dapat diisi, calon klien bisa ditentukan, bab dapat ditambah dan diedit, dan proposal lama terbuka sesudah reload. |
| Cetak PDF | Lulus | PDF A4 katalog dua produk terdiri dari 3 halaman. PDF 7 produk dengan pilihan 6 produk per halaman terdiri dari 4 halaman dan seluruh produk muncul. Proposal pendek dicetak dalam 1 halaman dan proposal panjang dalam 4 halaman dengan bab serta tanda tangan. Tata letak katalog dan proposal pendek diperiksa visual. Panduan baru 5 halaman dapat diunduh. |
| Backup dan restore | Lulus | Ekspor mengecualikan kredensial, konfigurasi akses dan ID perangkat. Struktur rusak ditolak. Cadangan harus diunduh sebelum tombol pulihkan aktif. Backup lama dan baru dapat dipulihkan. Kredensial lama di file diabaikan dan kredensial yang sudah tersimpan di browser tujuan tetap tersedia. |
| Kuota, dua tab dan penyimpanan offline | Lulus | Penyimpanan tab lama ditolak, tab memuat keadaan terbaru, lalu simpan ulang berhasil. Simulasi `QuotaExceededError` menampilkan pesan dan mempertahankan data lama. Setelah Chromium ditutup dan dibuka offline, perubahan produk dan proposal tetap tersedia. |
| PWA | Lulus untuk kelayakan dan offline, instalasi OS belum selesai diuji | Chromium melaporkan tanpa masalah kelayakan pemasangan. Penangan tombol pemasangan diuji dengan event sintetis. Migrasi dari service worker v5 ke v6 menghasilkan aplikasi baru yang terbuka offline dan mempertahankan data lama. Kebijakan Chromium di lingkungan pengujian menetapkan `WebAppInstallByUserEnabled=false` sehingga pemasangan native terblokir. Android dan iOS fisik belum diuji. |
| Publikasi katalog | Lulus di mock | Publikasi, akses dari profil tanpa login, publikasi ulang, payload terbatas, slug lokal ganda, dan respons HTTP 409, 413 serta 429 diuji. Penolakan lintas pemilik merupakan perilaku mock. |
| AI lama dan Supabase | Lulus di mock untuk alur frontend | Klaim lisensi, pemakaian kredit Worker, dan Gemini dengan key pribadi dipalsukan di jaringan pengujian. Supabase menolak jenis key administratif pada UI, menyimpan konfigurasi dengan anon public key, dan membedakan respons Auto-Ping 200 dan 503. OAuth production, jadwal ping, dan pemanggilan Gemini nyata belum diuji. |

## Batas verifikasi production

- Repositori `main` dapat dibaca dan source sebelumnya sudah diarsipkan. Permintaan HTTPS baca ke website production ditolak proxy lingkungan dengan 403, sehingga kesamaan file production dengan checkout belum dikonfirmasi.
- Source Worker dan renderer katalog publik tidak ada di repositori. Kepemilikan katalog, pencegahan pengambilalihan slug, keaslian identitas perangkat, validasi server atas payload, batas penggunaan, dan akses publik nyata belum terverifikasi.
- Otorisasi serta kuota AI untuk pembeli melalui Member Area belum tersedia dalam source frontend ini. Otorisasi kode lisensi lama dan pembatasan permintaan bergantung pada Worker. Tidak ada API key Gemini pengembang tertanam pada source yang dirilis.
- Frontend tidak melakukan sinkronisasi produk, katalog, atau proposal ke Supabase. Pengaturan database, RLS, DNS, OAuth dan Worker production tidak diubah.

Frontend lokal lulus pengujian untuk review rilis. Verifikasi backend masih diperlukan sebelum menjamin keamanan publikasi online atau menjual AI dengan hak akses berbasis pembeli.
