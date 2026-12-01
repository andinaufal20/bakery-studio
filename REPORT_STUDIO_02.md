# Laporan STUDIO-02 — Implementasi dan stabilisasi

**Tanggal 1 Desember 2026. Keputusan: GO untuk review frontend dan pengujian staging yang diotorisasi. NO-GO untuk publikasi paket lengkap.** Worker dan renderer publik belum tersedia untuk verifikasi otorisasi, kepemilikan slug dan kuota AI. Instalasi standalone pada Android/iPhone juga belum diverifikasi.

Branch lokal `development/studio-02` dibuat dari kandidat `406c5b3fcdaf3424f547d4b1abbc0726bc4e127f` setelah SHA serta worktree bersih diverifikasi. Baseline pembanding `48de0705ae0efc1f994c019207f3e5d5672474ae`. Implementasi mengikuti temuan STUDIO-01. Branch `main`, branch `release/studio-01`, production, provider, domain dan `STORAGE_KEY` tidak diubah.

## Status temuan

| ID | Status pada STUDIO-02 | Hasil atau pekerjaan tersisa |
| --- | --- | --- |
| A01 · kebocoran backup | **Perbaikan kandidat dipertahankan.** | Ekspor biasa dan pemulihan menggunakan daftar kolom data usaha. Key, lisensi, konfigurasi akses dan identitas perangkat tidak ikut. URL dengan userinfo atau parameter akses yang dikenali disaring. File historis yang pernah diekspor dari baseline tetap sensitif. |
| A02 · restore | **Perbaikan kandidat dipertahankan dan diuji.** | Memeriksa schema, tipe, ID ganda, enum, produk, katalog, kategori, proposal dan ukuran file. Tombol pemulihan membutuhkan unduhan cadangan, kondisi state yang masih sama dan konfirmasi. Data akses hanya berasal dari perangkat tujuan. |
| A03 · katalog dan slug | **Terbatas pada frontend dan mock.** | Publikasi tetap tersedia. Frontend menyaring URL/produk yang aktif dan memblokir harga bermasalah. Autentikasi pemilik, kepemilikan slug, isolasi, renderer, pemulihan dan pencabutan menunggu source atau staging. |
| A04 · penyalahgunaan kuota AI | **Backend terbuka.** | Provider dan lisensi lama tetap memakai kontrak sebelumnya. Entitlement pembelian, perubahan kuota, pengukuran biaya, dan Gateway Groq belum diaktifkan. |
| A05 · SQL/RLS Supabase lama | **Backend terbuka.** | Inventaris source dan DDL historis selesai. Grants, RLS, bucket, storage policies dan apakah DDL lama pernah dipasang masih perlu bukti pemilik. |
| A06 · harga negatif warisan | **Selesai di frontend.** | Nilai asli bertahan di state dan file pemulihan. Pengguna melihat penanda dan nilai lama di editor. Checkout dan publikasi diblokir sebelum harga rupiah utuh diperbaiki. Backup lama dan backup baru berhasil dipulihkan, termasuk profil, foto, produk, katalog, proposal, dan kategori. |
| A07 · kapasitas dan konflik tab | **Stabilisasi lulus pada Chromium.** | Peringatan berdasarkan perkiraan ukuran JSON tersimpan. Foto baru dikompresi adaptif. Kuota nyata, penolakan penyimpanan dan snapshot restore lintas tab diuji. Batas berbeda per browser. Penyimpanan tetap di localStorage. |
| A08 · cache | **Perbaikan kandidat dipertahankan.** | Cache v7 menghapus cache Studio lama. Cache aplikasi lain bertahan ketika upgrade. Aset yang hilang tidak menerima HTML. |
| A09 · input, URL dan rendering | **Selesai untuk jalur frontend yang diuji.** | Normalisasi nomor Indonesia/internasional, hostname HTTPS yang sesuai, escaping dan validasi state sebelum renderer. Nilai media lama yang tidak aman dapat tetap dikoreksi tanpa dimuat. Keamanan renderer publik masih menunggu akses. |
| A10 · privasi AI dan OAuth | **Frontend ditindaklanjuti.** | Proposal AI hanya mengirim jenis penawaran. Deskripsi produk meminta persetujuan sebelum mengirim nama dan kategori. Pesan UI tidak menampilkan detail error provider. Callback Supabase memerlukan intent lokal dan konfirmasi proyek. Validasi OAuth server serta perlindungan key lokal masih merupakan ketergantungan backend/browser. |
| A11 · respons AI terlambat | **Selesai di frontend.** | Respons menjadi pratinjau. Pilihan terapkan atau abaikan menjaga suntingan manual. Request lama dibatalkan ketika editor ditutup atau request baru dimulai. Respons kosong, JSON rusak, jaringan gagal dan timeout ditangani. |
| A12 · Panduan dan query offline | **Selesai di frontend.** | Panduan, menu, modal dan formulir diuji pada 320, 360, 390, 430, 768 dan 1280 px. Navigasi ber-query pada dokumen utama lulus offline. |
| A13 · instalasi PWA | **Sebagian terverifikasi.** | Manifest standalone dan scope, kelayakan Chromium, offline serta instruksi Android/iPhone telah diperiksa. Pemasangan native dibatasi kebijakan lingkungan. Perangkat fisik dan tampilan tanpa address bar masih perlu verifikasi. |

## Risiko data dan biaya

- Data usaha melekat pada origin dan profil browser. Penghapusan data situs, pindah perangkat, dan penyimpanan browser yang diblokir dapat memutus akses. Simpan cadangan pemulihan saat aplikasi masih bisa membaca state. State yang strukturnya rusak ditahan tanpa ditimpa dan memerlukan pemulihan dari cadangan yang valid.
- Koreksi harga menyimpan perubahan hanya setelah pengguna menyimpan produk. Referensi katalog, foto, proposal dan kategori tetap ada. Mock menunjukkan publikasi kembali setelah koreksi. Tautan yang sudah beredar bergantung pada backend dan pencabutan belum tersedia dari frontend.
- Ketika rollback ke kandidat v6, data yang tersimpan tetap terbaca. v6 masih memiliki keterbatasan ekspor harga negatif. Simpan backup STUDIO-02 sebelum rollback dan tutup tab yang menjalankan skrip versi lama.
- Perkiraan ruang dan kompresi bukan jaminan kapasitas. Foto detail dapat melebihi target ukuran, sementara kuota, format kamera dan kebijakan browser berbeda.
- Belum ada tarif tervalidasi bagi AI Gateway, storage, trafik katalog atau Auto-Ping. Beban dipengaruhi volume pembeli, token, foto dan retry. Kebijakan AI reguler untuk pembeli Rp149.000 tanpa Cloud Pro sudah menjadi tujuan produk. Kuota, anggaran, provider efektif dan entitlement server menunggu checkpoint terpisah.

## Pekerjaan berikutnya

1. Pemilik menyediakan lokasi Worker, renderer publik dan staging, serta ringkasan Supabase yang disanitasi. Codex dapat memverifikasi otorisasi dan isolasi, siklus katalog, batas payload dan kuota di staging yang disetujui.
2. Pemilik menetapkan hak AI pembeli, transisi lisensi, kuota dan batas biaya. Codex menyiapkan pekerjaan Gateway serta Member Area sebagai checkpoint tersendiri.
3. QA atau pemilik memverifikasi mode standalone di Android, iPhone dan desktop yang mengizinkan instalasi. Putuskan apakah HEIC mendapat dukungan resmi setelah pengujian perangkat target.
4. Setelah kriteria untuk fitur yang akan dijual terpenuhi, pemilik meninjau branch dan memberi persetujuan untuk setiap tindakan produksi.

[Perubahan per file](CHANGELOG_STUDIO_02.md) · [Hasil pengujian](TEST_RESULTS_STUDIO_02.md) · [Panduan pemilik](PANDUAN_PEMILIK_STUDIO_02.md) · [Inventaris backend](BACKEND_INVENTORY_STUDIO_02.md)
