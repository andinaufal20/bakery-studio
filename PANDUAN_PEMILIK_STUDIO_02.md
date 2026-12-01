# Panduan pemilik STUDIO-02

Checkpoint ini menstabilkan frontend. Review branch dapat dilanjutkan. Publikasi paket lengkap menunggu bukti kepemilikan katalog, kuota AI berbasis pembelian, serta pengujian pemasangan pada perangkat target. [Laporan checkpoint](REPORT_STUDIO_02.md)

## Pulihkan data lama tanpa mengubah harga historis

1. Pertahankan domain dan profil browser yang menyimpan data. Simpan salinan file backup lama secara privat. Versi baseline dapat menyertakan konfigurasi akses. Jika file lama diketahui pernah dibagikan, tinjau rotasi atau pencabutan akses dari dashboard resmi.
2. Di Studio, buka **Cloud & AI → Backup & Pindah Perangkat → Export Backup JSON**. Nama file dengan **pemulihan** berarti terdapat harga yang perlu dikoreksi. Produk, harga asli, foto, profil, katalog, kategori dan proposal tetap ada di file. Kunci akses di pengaturan serta parameter akses yang dikenali pada URL publik tidak ikut terbit di cadangan baru.
3. Untuk impor, pilih file JSON, klik **Unduh Cadangan Sebelum Pulihkan**, pastikan file tersimpan, kemudian **Pulihkan Data** dan konfirmasi. File sumber tidak menyalin key atau lisensi. Konfigurasi akses yang sudah ada di perangkat tujuan tetap dipakai.
4. Buka **Bank Produk → Edit** pada produk bertanda **Harga perlu diperbaiki**. Nilai lama terlihat di formulir. Masukkan nominal rupiah utuh minimal Rp1 dan simpan. Produk bertanda tidak dapat dipesan atau dipublikasikan ulang sampai harga dibetulkan. Tautan versi yang sudah diterbitkan berada di bawah kendali server.
5. Jika browser menolak penyimpanan, buka profil/browser yang sebelumnya dipakai dan periksa izin penyimpanan. Bila mendekati batas, ekspor backup sebelum menambah foto dan gunakan foto sumber yang lebih kecil. Peringatan kapasitas adalah perkiraan. Hindari menghapus data situs untuk mengatasi kuota.

## Validasi sebelum berbagi katalog

Gunakan nomor WhatsApp Indonesia dalam bentuk `08…` atau `+62…`, atau nomor internasional dengan kode negara. Gunakan HTTPS dari platform yang sesuai untuk GoFood, GrabFood, ShopeeFood, dan sosial media. Isian publik hanya memuat kontak dan alamat usaha yang memang boleh dilihat pelanggan. Jika link resmi baru ditolak, berikan contoh link publik tanpa parameter rahasia agar hostname dapat diverifikasi sebelum daftar diperbarui.

## Panduan pemasangan untuk QA atau pemilik

- **Android · Chrome.** Buka build staging saat online. Pilih menu Chrome **Instal aplikasi** atau **Tambahkan ke layar utama**, lalu luncurkan dari ikon. Catat apakah address bar tidak muncul. Aktifkan mode pesawat setelah aset tersedia dan buka kembali profil, produk, katalog lokal dan proposal.
- **iPhone · Safari.** Buka staging saat online, ketuk **Bagikan → Tambahkan ke Layar Utama**, dan luncurkan dari ikon. Verifikasi mode standalone, offline, backup, serta cetak PDF. Coba unggah foto kamera. Jika HEIC tidak bisa dibuka, konversi ke JPEG, PNG atau WebP sebelum unggah.
- **Desktop.** Gunakan browser yang mengizinkan pemasangan PWA. Pasang dan buka lewat ikon, periksa mode standalone lalu muat ulang halaman saat offline. Di lingkungan Chromium uji, kebijakan administrasi memblokir pemasangan native.
- Simpan hasil per perangkat dengan versi OS/browser dan SHA. Viewport 320–1280 px sudah diuji dalam Chromium. Perangkat fisik memerlukan verifikasi tersendiri.

## Persetujuan yang dibutuhkan berikutnya

1. Sediakan akses baca Worker/renderer dan staging terpisah. Putuskan pemulihan pemilik, perubahan slug, pencabutan tautan, dan penyimpanan foto publik. Minta bukti otorisasi dan pembatasan server. [Inventaris backend](BACKEND_INVENTORY_STUDIO_02.md)
2. Tetapkan hak AI reguler bagi pembeli Rp149.000 tanpa Cloud Pro. Finalkan jumlah kredit, periode kuota, perlakuan request gagal, transisi lisensi, batas per akun, dan anggaran bulanan. API Gateway Cloudflare Worker, Groq, dan Member Area masih rencana. Minta estimasi biaya berdasarkan volume prompt/token, penggunaan serentak, retry, trafik dan penyimpanan. Provider dan kuota baru menunggu persetujuan.
3. Konfirmasi apakah SQL lama pernah dijalankan. Sediakan ringkasan read-only grants, RLS, storage, OAuth dan Auto-Ping tanpa nilai rahasia. Pisahkan foto publik dari backup dan proposal privat. Materi penjualan hanya boleh menyebut penyimpanan lokal dan backup sampai sinkronisasi benar-benar tersedia.
4. Setujui cakupan perangkat dan checklist publikasi sebelum melakukan merge atau deployment. Untuk rollback, gunakan review yang sama dan kembalikan frontend pada origin yang sama. Simpan backup pemulihan terlebih dahulu. Kandidat v6 dapat membaca nilai lama, tetapi ekspor v6 masih gagal pada harga negatif. Pertahankan backup STUDIO-02 agar data tetap dapat dipulihkan. Jangan menghapus data browser.
