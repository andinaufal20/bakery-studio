# Changelog STUDIO-02

Branch development berbasis kandidat `406c5b3fcdaf3424f547d4b1abbc0726bc4e127f`.

| File | Perubahan dan alasan |
| --- | --- |
| `index.html` | Validasi schema sebelum rendering dan restore. Harga historis finite tetap disimpan dan bisa diekspor tanpa konfigurasi akses, diberi penanda koreksi, dan dibatasi dari pemesanan/publikasi. Perketat nomor WhatsApp dan tautan berdasarkan platform. Draf AI dipisahkan dari input manual, dengan pembatalan, batas waktu, dan pilihan abaikan/terapkan. Proposal hanya mengirim jenis penawaran. Tambahkan konfirmasi asal proyek Supabase, peringatan ruang lokal, kompresi WebP adaptif, dan perbaikan layout Panduan. |
| `sw.js` | Cache Studio v7 mendukung navigasi offline ber-query pada URL dokumen yang dikenal. Request aset diproses sesuai daftar aset dan tidak digantikan HTML. |
| `Panduan Penggunaan Cake & Bakery Preneur Studio.pdf` | Cetak ulang dari panduan aplikasi agar petunjuk backup, koreksi harga dan privasi AI dapat dibaca di versi PDF. |
| `tests/studio02_browser.py` | Regresi Playwright untuk usia dan kompatibilitas data, rollback, validasi input, backup, AI, OAuth frontend, kapasitas foto, storage, cache dan layout. |
| `REPORT_STUDIO_02.md`, `TEST_RESULTS_STUDIO_02.md`, `PANDUAN_PEMILIK_STUDIO_02.md`, `BACKEND_INVENTORY_STUDIO_02.md`, `CHANGELOG_STUDIO_02.md` | Catat keputusan checkpoint, hasil aktual, pekerjaan pemilik dan inventaris layanan yang belum terverifikasi. |

Manifest mempertahankan mode standalone dan scope lokal yang sama. Infrastruktur entitlement Member Area, Cloudflare Worker dan Groq berada di checkpoint terpisah.
