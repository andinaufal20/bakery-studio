# Inventaris backend STUDIO-02

Inventaris berasal dari source frontend branch `development/studio-02`, riwayat kandidat dan baseline, serta nama file di workspace yang diizinkan. Source Worker, renderer publik, konfigurasi Wrangler, staging dan metadata Supabase aktif tidak ditemukan. Pemeriksaan layanan berhenti pada kode dan mock lokal. Checkpoint ini tidak mengirim request publikasi, AI, Auto-Ping, atau OAuth ke production.

## Endpoint dan konsumen

| Layanan dan endpoint | Pemakaian frontend | Bukti dan ketergantungan |
| --- | --- | --- |
| Worker `apibakestudio.amndigitalsolution.my.id` · POST `/catalog/publish` | Mengirim slug, identitas perangkat dan payload publik berisi data usaha terpilih, tata letak, ongkir, kategori dan produk. Endpoint yang sama menangani pembaruan. | Mock mencakup sukses, pembaruan, konflik 409 dan batas 413/429. Kepemilikan slug, autentikasi pemilik, isolasi, serta validasi server belum terbukti. [publishCatalogOnline](index.html) |
| Katalog publik `katalog.amndigitalsolution.my.id/{slug}` · GET | Tautan HTTPS dari respons Worker. Frontend memeriksa origin, pola slug, dan kecocokan URL dengan slug request. | Renderer mock bisa dibuka dari profil terpisah. Source renderer, kebijakan resource, cara pencabutan, dan rendering keranjang/WhatsApp production belum diketahui. [publishedCatalogUrl](index.html) |
| Worker · POST `/ai/claim-license` | Klaim lisensi lama dengan identitas perangkat browser. Key lisensi disimpan pada perangkat dan tidak ditampilkan. | Mock memeriksa alur klaim. Entitlement pembelian, deduplikasi, rate limit, masa berlaku dan keamanan kode perlu bukti server. [klaimKuotaAI](index.html) |
| Worker · POST `/ai/generate` | Mengirim kode lisensi lama dan prompt terbatas. UI membaca kredit tersisa dari respons. | Mock memeriksa alur kredit. Provider model, pengurangan atomik, batas token, timeout server, log dan biaya belum tersedia. [callAI](index.html) |
| Worker · GET `/auth/supabase` | Memulai OAuth. Frontend menerima konfigurasi publik dari fragment, memerlukan sesi lokal yang baru memulai koneksi dan meminta konfirmasi proyek. | Frontend diuji dengan fragment sintetis. Validasi state/nonce OAuth, redirect di Worker, scope provider, tanda tangan, dan pengikatan akun ke proyek harus diverifikasi dari backend. [loginSupabaseOAuth](index.html) |
| Worker · POST `/register-ping` | Mengirim URL proyek standar Supabase dan anon public key yang formatnya diperiksa oleh UI. | Respons mock 200 dan 503 menguji pesan pendaftaran. Jadwal ping, retensi konfigurasi, validasi tujuan, dan biaya Auto-Ping belum dibuktikan. [saveSupabaseManual](index.html) |
| Gemini langsung · POST Google Generative Language `/v1beta/models/gemini-2.5-flash:generateContent` | Mode key pribadi opsional, dikirim melalui header ke provider. AI proposal hanya menerima jenis penawaran. | Hanya mock. Tarif, penggunaan, dan ketentuan provider bergantung pada akun pengguna. Groq tidak dipanggil oleh frontend ini. [callAI](index.html) |

## Katalog, pemilik dan renderer

- Identitas perangkat dibuat dan disimpan oleh browser. Bukti frontend hanya cukup untuk menggambarkan protokol. Klaim bahwa server mengikat kepemilikan ke akun memerlukan source atau staging.
- Verifikasi di staging dengan dua akun sintetis yang diotorisasi. Catat keberhasilan pemilik membuat dan memperbarui katalog, penolakan perubahan dari akun lain, benturan slug, aturan payload, harga produk, batas ukuran/frekuensi, dan akses publik baca saja.
- Periksa escaping dan URL di renderer publik secara defensif. Pastikan foto dan profil yang memang publik tidak mengikutsertakan data backup, proposal privat atau konfigurasi akses.
- Frontend tidak memiliki endpoint tarik publikasi atau pemulihan kepemilikan setelah perangkat berganti. Hapus katalog mengubah state lokal. Produk baru, keranjang, dan WhatsApp tetap tersedia pada jalur yang sudah ada. Pemilik perlu menetapkan aturan perubahan slug, pencabutan tautan, masa simpan, serta pemulihan akun sebelum pemasaran layanan online.
- Potensi biaya berasal dari penyimpanan foto, ukuran payload, trafik katalog, retensi, dan jumlah publikasi. Tarif serta volume production tidak tersedia.

## Supabase

| Area | Yang teramati | Yang masih perlu pemilik |
| --- | --- | --- |
| Grants | Skrip lama membuat tabel `brand_profile`, `products`, `catalogs`, `proposals` tanpa deklarasi grants. | Ringkasan grants dan default privileges efektif. Jangan simpulkan akses tabel dari skrip saja. |
| RLS | Skrip lama tidak mendeklarasikan pengaktifan RLS atau policy kepemilikan. Kandidat tidak menyediakan lagi tombol salin SQL. | Status RLS, policy baca/tulis dan pembuktian isolasi di staging. Riwayat eksekusi skrip lama belum tersedia. |
| Storage | Skrip lama mengusulkan bucket `bakery-assets` publik. Status dan aturan storage efektif belum tersedia. | Ringkasan bucket, policy `storage.objects`, hak tulis dan cakupan konten publik. Pisahkan foto katalog publik dari backup dan proposal privat. |
| OAuth | Frontend hanya mengelola intent browser, format konfigurasi, dan konfirmasi proyek. | Audit pengikatan OAuth state, tujuan redirect, scope, validasi issuer/tanda tangan dan kepemilikan proyek. |
| Auto-Ping | UI hanya mendaftarkan permintaan. Tidak ditemukan jalur sinkronisasi profil, produk, katalog atau proposal dalam frontend. | Bukti jadwal, retensi, pembatasan pendaftaran, penghapusan konfigurasi, serta anggaran operasional. |

[SQL baseline di index.html:2609](https://github.com/andinaufal20/bakery-studio/blob/48de0705ae0efc1f994c019207f3e5d5672474ae/index.html#L2609)

## Cara mendapatkan akses yang aman

Minta pemilik memberikan repo Worker dan renderer berikut SHA melalui akses baca. Untuk Supabase, minta ringkasan metadata yang disanitasi dari dashboard pemilik. Bila uji layanan diperlukan, minta staging terisolasi dengan identitas uji dan anggaran terbatas. Masukkan rahasia hanya melalui pengaturan resmi lingkungan. Pemeriksaan production berjalan melalui persetujuan dan checkpoint tersendiri.
