# Panduan deployment pemilik

## Sebelum menyetujui publikasi

1. Tinjau perubahan branch `release/studio-01` menuju `main`. Simpan ZIP rilis dan `CBP_Bakery_Studio_Production_Backup_48de070.zip`. Backup source itu berasal dari `main` pada commit `48de0705ae0efc1f994c019207f3e5d5672474ae`.
2. Untuk menjual fitur **katalog online** sebagai layanan yang terjamin, periksa source Worker atau staging yang sesuai dengan production. Pastikan identitas pemilik diperiksa server pada setiap pembaruan, slug bentrok tidak dapat berpindah pemilik, dan aturan ukuran serta batas penggunaan benar-benar diberlakukan server. Uji baca publik dan pembaruan dari perangkat terpisah memakai katalog staging.
3. Untuk memasukkan **AI paket utama** dalam penawaran, siapkan Member Area dan verifikasi hak akses serta kuota di backend. Kode lisensi lama perlu jalur migrasi sebelum pensiun. Cloud Pro dapat dikelola terpisah. Hindari menawarkan sinkronisasi Supabase karena frontend saat ini hanya menyimpan konfigurasi dan dapat meminta Auto-Ping.

## Publikasi setelah review

- Gunakan alur publikasi yang saat ini mengarah ke `main` untuk `bakestudio.amndigitalsolution.my.id`. Jika GitHub Pages dipilih dari `main`, folder publikasi berisi `index.html`, `manifest.json`, `sw.js`, kedua ikon, PDF panduan, dan `CNAME`. Pertahankan domain dan pengaturan Pages yang saat ini bekerja.
- Persetujuan dan merge dilakukan oleh pemilik. Setelah host selesai memublikasikan, buka situs dengan browser baru dan periksa versi aplikasi, unduhan panduan, dan pemuatan offline. Untuk profil pengguna yang sudah terbuka dari versi lama, tutup semua tab Studio lalu buka kembali agar service worker dan kode terbaru aktif.
- Rilis ini tidak membutuhkan migrasi database. Membuka rilis di origin produksi yang sama mempertahankan data browser. Untuk backup yang dibuat dengan versi lama, perlakukan file sebagai data pribadi karena dapat memuat kunci akses.

## Bila pull request belum tersedia

Jika branch rilis sudah dipush, buka compare GitHub, pilih `main` sebagai base dan `release/studio-01` sebagai compare, lalu buat pull request. [Buka perbandingan branch](https://github.com/andinaufal20/bakery-studio/compare/main...release%2Fstudio-01?expand=1)

Jika branch belum tersedia dan harus memakai ZIP, buka checkout bersih untuk repositori yang sama. Ambil `origin/main`, buat branch `release/studio-01`, ekstrak isi ZIP rilis di root checkout, periksa `git diff` dan `git status`, lalu commit dan push branch tersebut. Buat pull request dengan base `main`.

## Pemulihan versi sebelumnya

Jika perlu rollback frontend setelah publikasi, buat PR revert perubahan rilis melalui alur publikasi yang sama. Backup source berisi file sebelum perubahan. Jangan menghapus penyimpanan browser pengguna. Data usaha dan source aplikasi memiliki cadangan yang berbeda.
