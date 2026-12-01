# Bakery Studio Release 02 — kandidat frontend

Kandidat STUDIO-03 meneruskan hasil STUDIO-01 dan STUDIO-02 pada branch `release/studio-02`. Manifest standalone, scope dan service worker v7 dipertahankan.

- **Mode standar.** Publikasi, klaim dan pemanggilan AI, OAuth, serta Auto-Ping dijeda. Profil, produk, foto, katalog lokal, draf WhatsApp, proposal manual, backup, PDF dan offline tetap tersedia. Data konfigurasi dan tautan katalog lama tetap tersimpan.
- **Mode staging.** Build staging terpisah memerlukan origin aplikasi yang cocok serta endpoint HTTPS staging eksplisit. Respons katalog dari origin berbeda ditolak, POST tidak mengikuti redirect, dan Auto-Ping/OAuth hanya menerima proyek uji yang dipilih. Jalur Worker dan relay Gemini masih tersedia untuk integrasi staging. Kandidat tidak mempunyai konfigurasi production aktif.
- **Konflik restore.** Uji ulang menemukan bahwa tab Chromium dapat membaca nilai `localStorage` yang tertinggal saat mengambil Web Lock. Kandidat memeriksa penanda revisi bersama sebelum menyimpan. IndexedDB menyimpan satu penanda revisi, sementara data usaha tetap pada `STORAGE_KEY` yang sama. Backup tetap mengecualikan kredensial dan penanda internal.
- **Panduan.** PDF A4 dicetak ulang dari panduan aplikasi dan menjelaskan batas kandidat, AI serta staging. Restore dan perbaikan harga lama tetap terdokumentasi.

Keputusan rilis adalah **GO untuk review frontend dan persiapan staging**. Publikasi komersial menunggu verifikasi kepemilikan katalog, keamanan renderer, kuota dan biaya AI, konfigurasi Supabase, serta pemasangan pada perangkat target. [Panduan deployment](PANDUAN_DEPLOYMENT_STUDIO.md)
