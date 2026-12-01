# Panduan deployment kandidat Bakery Studio

## 1. Verifikasi paket

Gunakan branch `release/studio-02` dan cocokkan commit serta SHA-256 dengan `RELEASE_MANIFEST.txt` dan `SHA256SUMS`. Jalankan `sha256sum -c SHA256SUMS` dari folder artefak. Arsip baseline `CBP_Bakery_Studio_Production_Backup_48de070.zip` adalah source dari commit `48de0705ae0efc1f994c019207f3e5d5672474ae`. Backup source tidak memuat data lokal pengguna.

Paket standar berisi `index.html`, `manifest.json`, `sw.js`, dua ikon PNG, PDF panduan dan dokumen handoff. Arsip kandidat mengecualikan `CNAME`, harness pengujian, profil browser, backup pengguna, dan log. Jika suatu saat pemilik menyetujui publish dari Git, pertahankan `CNAME` dan konfigurasi origin resmi yang sudah ada.

## 2. Mode review lokal

Ekstrak ZIP ke folder yang khusus untuk review. Jalankan `python3 -m http.server 4173 --bind 127.0.0.1`, buka `http://127.0.0.1:4173/` dengan profil browser baru dan gunakan data sintetis. Publikasi, klaim AI, AI generasi, OAuth dan Auto-Ping tampil sebagai dijeda. Katalog lokal, draf WhatsApp, proposal, ekspor dan PDF tetap tersedia. Coba offline setelah service worker selesai memasang aset.

## 3. Staging setelah disetujui

Buat salinan deployment yang terpisah dengan akses terbatas, origin terisolasi, profil browser baru dan data sintetis. Host aplikasi, Worker, renderer dan relay opsional harus HTTPS dengan segmen DNS bernama `staging`. Untuk mock lokal, app origin boleh HTTP loopback dengan port yang tepat. Masukkan origin kanonis tanpa slash, path, query, userinfo, atau nomor port nonstandar. Ganti isi elemen `studio-online-config` dalam salinan staging. Contoh di bawah menggunakan domain nonaktif.

```json
{
  "mode": "staging",
  "appOrigin": "https://studio.staging.example.invalid",
  "workerOrigin": "https://worker.staging.example.invalid",
  "catalogOrigin": "https://catalog.staging.example.invalid"
}
```

- Tambahkan `geminiOrigin` hanya untuk relay HTTPS staging yang disetujui. Jangan memasukkan URL Google production. Relay harus menerima kontrak mock yang diuji atau kontrak backend yang nanti disetujui. Gunakan key sintetis tanpa akses provider.
- Tambahkan `supabaseProjectOrigin` hanya untuk origin persis proyek Supabase uji milik tim. Tanpa pengaturan ini, konfigurasi manual tetap tersimpan lokal dan OAuth/Auto-Ping tetap dijeda. Worker tahap berikutnya perlu memverifikasi state OAuth, tujuan redirect dan hubungan proyek dengan pengguna.
- Worker dan relay perlu mengizinkan origin staging yang dimaksud. POST pada kandidat tidak mengirim cookie lintas origin dan menolak redirect. Pemilik harus menyediakan akses staging yang sesuai dengan kontrak ini. Pastikan OAuth staging dan renderer tidak mengalihkan pengguna atau data ke production.
- Setelah mengubah build staging, tutup semua tab versi lama. Buka dengan koneksi untuk mendapatkan dokumen dan service worker yang benar. Jangan gunakan build staging atau profil yang sama untuk data production. Arsip dan branch kandidat mempertahankan `{"mode":"disabled"}`.

Sebelum mengaktifkan atau mempromosikan layanan, peroleh bukti kepemilikan slug, pemisahan akun, batas dan keamanan payload, pencabutan publikasi serta pemulihan akun. Untuk AI, peroleh bukti entitlement pembelian tanpa Cloud Pro, kuota, batas biaya, dan penanganan kegagalan. Untuk Supabase, peroleh grants, RLS, storage, OAuth serta bukti scheduler Auto-Ping dari pemilik.

## 4. Perangkat dan publikasi

Uji Chrome Android dan Safari iPhone dari ikon setelah memasang ke layar utama. Periksa address bar, buka ulang offline, simpan produk, unduh/pulihkan backup, unggah foto, dan cetak PDF. Catat SHA, model, versi OS serta browser. Untuk desktop gunakan browser yang mengizinkan pemasangan native. Pada lingkungan pengujian ini Chromium memblokir instalasi melalui kebijakan terkelola.

Dorong cabang untuk review; persetujuan merge dan deployment tetap terpisah. Bila push otomatis tidak tersedia, pemilik dapat mengambil commit lokal melalui akses workspace, membuat branch `release/studio-02` dan menjalankan `git push origin release/studio-02`. Jangan memaksa push atau menimpa ref yang sudah ada. Kaitan production mengikuti alur publikasi yang sudah disetujui pemilik. Publikasikan hanya aset frontend serta `CNAME` yang sudah berlaku bagi situs tersebut.

## 5. Rollback tanpa menghapus data

1. Unduh JSON dari browser yang menyimpan data. Pertahankan salinan cadangan pemulihan jika ada harga warisan. Catat SHA yang sedang dilayani sebelum mengganti file statis.
2. Tutup seluruh tab dan jendela PWA Studio agar dua versi tidak menyimpan bersamaan. Ganti aset melalui jalur review dengan versi yang telah disetujui, pada origin yang sama. Jangan menghapus data situs, database revisi atau `STORAGE_KEY`. Jika versi lama tidak memiliki pagar staging, hentikan egress backend pada lingkungan rollback atau pakai build rollback dengan mode standar.
3. Buka lagi ketika online dan pastikan service worker yang sesuai mengambil kontrol. Periksa jumlah produk, foto, katalog, proposal dan kategori. Jalur v7→kandidat v6 dan kembali ke v7 diuji secara lokal, termasuk edit lokal di v6. v6 tidak bisa mengekspor harga negatif tertentu; simpan JSON pemulihan v7 sebelum rollback.
4. Jika browser menolak penyimpanan, pertahankan data dan ekspor dulu bila masih dapat dibaca. Penanda IndexedDB menyimpan revisi saja. Bila penyimpanan gagal terus atau browser terhenti di tengah penulisan, hentikan perubahan dan minta pemeriksaan pemulihan. Restore hanya dari file valid dan sesudah pengguna membuat cadangan dari data yang saat itu tersedia.
