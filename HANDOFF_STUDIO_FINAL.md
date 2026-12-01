# Handoff Bakery Studio — STUDIO-03

**Branch kandidat** `release/studio-02`. **Commit implementasi yang diuji** `3c08ac4bd8974d494918ff2e90046332f66267e9`. Commit HEAD kandidat, SHA baseline dan kedua SHA-256 dicatat dalam `RELEASE_MANIFEST.txt` yang menyertai ZIP. Kandidat berasal dari `development/studio-02` pada `ca99e976ae643e6c24d8eaa543b40e65952dd3cd`.

**Keputusan.** GO untuk review frontend dan persiapan staging yang diotorisasi. NO-GO untuk mengaktifkan atau mempromosikan katalog online, AI atau Supabase production hingga kontrol backend terbukti. Pemasangan PWA pada perangkat fisik juga menjadi gerbang dukungan perangkat.

**Fitur lulus.** Profil dan foto, produk/kategori, pemulihan harga warisan, katalog lokal, draf WhatsApp, keranjang, ongkir, proposal manual, cetak PDF, backup/restore, konflik tab, respons AI mock, layout, dan PWA offline. [Bukti STUDIO-03](TEST_RESULTS_STUDIO_03.md) · [Hasil STUDIO-02](TEST_RESULTS_STUDIO_02.md)

## Status A01–A13

| ID | Status akhir checkpoint |
| --- | --- |
| A01 | Ekspor kandidat mengecualikan kredensial dan penanda internal. Arsip pelanggan dari baseline lama tetap sensitif. |
| A02 | Restore perlu skema valid, cadangan dan konfirmasi. Jika revisi berubah, pemulihan ditolak tanpa mengganti data. |
| A03 | Frontend dan mock lulus. Publikasi dijeda di build standar. Kepemilikan, isolasi, renderer dan tarik publikasi belum diverifikasi. |
| A04 | Klaim dan AI lama dipertahankan sebagai jalur staging. Kuota, entitlement paket, pembatasan biaya dan backend belum diverifikasi. |
| A05 | SQL Supabase historis diinventaris. Grants, RLS, storage policies dan riwayat eksekusi masih menunggu bukti pemilik. |
| A06 | Harga warisan tetap tersimpan dan dapat dicadangkan; checkout dan publikasi memerlukan koreksi. |
| A07 | Peringatan kuota, perlindungan revisi dan restore lintas tab diuji. Data usaha tetap di localStorage; IndexedDB hanya menyimpan penanda. Batas nyata bervariasi. |
| A08 | Worker v7 memakai cache khusus Studio, mempertahankan cache lain dan tidak mengganti aset hilang dengan HTML. |
| A09 | Validasi nomor, hostname, escaping dan schema diuji pada frontend. Renderer publik belum diuji. |
| A10 | AI proposal meminimalkan data. OAuth membutuhkan intent, konfirmasi dan proyek staging yang cocok. Backend OAuth dan penyimpanan kunci perangkat masih memerlukan verifikasi. |
| A11 | Respons AI tertunda menjadi pratinjau dan editor manual tidak tertimpa tanpa tindakan pengguna. |
| A12 | Panduan responsif dan navigasi offline ber-query lulus. |
| A13 | Kelayakan pemasangan Chromium lulus. Kebijakan lingkungan memblokir instalasi native. Android/iPhone dan mode standalone aktual tetap terbuka. |

## Ketergantungan dan biaya

Pemilik perlu menemukan repo Worker yang melayani `apibakestudio.amndigitalsolution.my.id`, source renderer `katalog.amndigitalsolution.my.id`, serta proyek Supabase dan konfigurasi OAuth/Auto-Ping. Sediakan repo read-only, SHA dan metadata yang disanitasi melalui pengaturan akses resmi. Staging perlu sumber daya dan identitas uji terisolasi. Tidak ada penyiapan Gateway, Groq atau Member Area dalam kandidat. [Inventaris endpoint dan blocker](BACKEND_INVENTORY_STUDIO_02.md)

Tetapkan kuota pembeli dan batas biaya sebelum AI dirilis. Hitung biaya dari token dan retry, trafik foto/katalog, storage publik, durasi retensi, panggilan Worker serta Auto-Ping. Belum tersedia angka production yang dapat diverifikasi.

## Konfigurasi pemilik dan rollback

Paket standar tetap dijeda untuk backend. Untuk staging yang disetujui, tentukan origin, Worker, renderer, relay opsional dan proyek Supabase uji dalam salinan deployment terpisah. Untuk Android dan iPhone, uji dari ikon layar utama dengan profil baru dan periksa mode standalone, persistensi, offline, PDF dan format foto.

Prosedur verifikasi paket, konfigurasi, review, deployment setelah persetujuan, dan rollback yang mempertahankan data dijelaskan di panduan. Cadangkan JSON, pertahankan origin serta `STORAGE_KEY`, dan tutup tab versi lama sebelum berganti build. [Panduan deployment](PANDUAN_DEPLOYMENT_STUDIO.md) · [Panduan pemilik STUDIO-02](PANDUAN_PEMILIK_STUDIO_02.md)
