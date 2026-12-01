# Hasil pengujian STUDIO-03

**1 Desember 2026 · Chromium 156, Playwright Python, server loopback dan data sintetis.** Tidak ada request AI ke provider production. Mock Worker, relay, dan renderer menggunakan hostname `.invalid` yang dicegat oleh Playwright. Staging eksternal dan production tidak diuji.

## Suite yang dijalankan

`python3 tests/studio02_browser.py` menjalankan sepuluh tes Playwright. Suite memerlukan Python, Playwright, Pillow, Chromium dan dua ref Git historis. Pemeriksaan alur utama sebelumnya juga dijalankan ulang terhadap salinan staging lokal.

| Area | Bukti aktual |
| --- | --- |
| Pagar mode standar | Klik publikasi, kedua editor AI, klaim lisensi, OAuth dan Auto-Ping. Tidak ada permintaan eksternal atau identitas perangkat yang dibuat. Template manual dan tautan draf WhatsApp tetap tersedia. |
| Konfigurasi stage | Menolak mode production, origin aplikasi yang tidak cocok, endpoint production, URL dengan path, dan proyek Supabase yang tidak valid. POST 307 tidak diteruskan. Respons katalog dari origin lain tidak disimpan. |
| Input dan backup | Nomor Indonesia dan internasional, HTTPS platform resmi, tanda kutip, URL mirip domain resmi, struktur state dan backup, pengaturan tujuan, serta penolakan restore tanpa cadangan. Harga warisan tetap ada di cadangan tanpa key; produk yang salah harga tidak dapat dipesan atau dipublikasikan sampai dikoreksi. |
| Konflik dua tab | Uji ulang awal menemukan restore bisa menimpa perubahan saat Chromium membaca snapshot lokal tertinggal. Setelah perbaikan, tes memaksa pembacaan tertinggal pada tab restore dan memastikan penulisan ditolak saat penanda revisi menandai perubahan yang lebih baru. Snapshot terbaru bertahan setelah reload. |
| Migrasi dan rollback | v5→v7 mempertahankan state dan cache aplikasi lain. v7→v6 mempertahankan harga yang dikoreksi dan foto. Edit lokal pada v6 tetap terbaca dan bisa diedit setelah kembali ke v7. |
| Profil, produk dan foto | Regresi profil usaha, logo dan warna, tambah/edit/hapus, kategori, filter dan watermark lulus. JPEG, PNG dan WebP sintetis lulus. Probe HEIC Chromium melaporkan tidak didukung. Sampel bertekstur tinggi mencapai kuota pada sekitar 15 foto, dan penolakan kuota atau izin tidak menimpa snapshot. |
| Katalog, ongkir, WhatsApp | Dua katalog independen, paket snack box, jumlah dan total, minimum dan tarif motor/mobil, serta draf WhatsApp yang dicegat lulus. Mock publikasi menguji pembaruan, minimisasi payload dan HTTP 409, 413, 429. Mock renderer dapat dibuka dari profil bersih. |
| Proposal dan AI | Proposal manual, template, penerima, tambah/ubah/buka ulang bab lulus. Hasil AI mock tertunda menjadi pratinjau, input manual bertahan, dan prompt proposal tidak memuat penerima atau judul. Mock timeout, JSON rusak, hasil kosong, error jaringan dan pembatalan lulus. |
| Supabase | Mock Auto-Ping 200/503 dan validasi key publik lulus. Callback sintetis tanpa intent atau dari proyek yang berbeda ditolak. Callback cocok memerlukan konfirmasi. |
| PWA dan layout | Manifest standalone/scope `./`, service worker v7, navigasi offline ber-query, aset hilang tanpa fallback HTML, serta viewport 320–1280 px diuji. Chromium CDP menyatakan layak dipasang, tetapi tes instalasi native diblokir dengan `kWebAppDisabled`. |
| PDF | Katalog tiga halaman, proposal satu halaman dan panduan lima halaman berukuran A4. Panduan dicetak ulang dari tampilan kandidat, memuat status publikasi staging dan jeda AI production. |
| Pemeriksaan artefak | JavaScript dan manifest diperiksa. ZIP diuji integritasnya, isinya dicocokkan dengan file commit, dan mode standar diperiksa kembali. Pemindaian tanda tangan rahasia umum pada source, ZIP dan teks PDF tidak menemukan kecocokan. ZIP mengecualikan profil, log dan fixture pengujian. |

Versi baseline dan kandidat sebelumnya digunakan secara lokal untuk pengujian data. Keamanan, biaya, kuota server dan kepemilikan belum dapat disimpulkan dari mock. Instalasi standalone tanpa address bar, browser Safari/Firefox dan perangkat Android/iPhone fisik masih perlu diverifikasi. [Hasil STUDIO-02](TEST_RESULTS_STUDIO_02.md)
