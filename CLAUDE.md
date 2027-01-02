# Fashion Repository by YMD: aturan kerja untuk Claude

Pemilik repo: Yan, akun GitHub `Malegiw`. Laporan ke user singkat dan dalam bahasa Indonesia.

Sejak 2 Januari 2027 app ini lemari putar dengan dua roda, tanpa orang. Jangan menambah kembali model orang, wajah, atau ukuran tubuh kecuali diminta.

## Setiap kali app diubah

1. Sebelum mulai, samakan dengan versi live: artifact slug `7411010c-363f-43e3-a2f1-373cb2c9a9ee` (https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB).
2. Edit berkas di akar repo. Situs ini statis, tanpa build. Jangan menambah pemuatan dari CDN.
3. Jalankan `node scripts/check.mjs`. Untuk perubahan alur, jalankan juga `node tests/lemari.mjs` dan `node tests/lemari.mjs hp`.
4. Lihat hasilnya di desktop dan lebar 390px.
5. Commit ke `main` dengan pesan jelas dalam bahasa Indonesia, lalu push. GitHub Actions mengecek dan men-deploy ke https://malegiw.github.io/fashion-repository-by-ymd-/.
6. Perbarui artifact yang sama dengan berkas situs saja: `index.html`, `js`, `lib`, `m`, `t`, `w`, `seg.json`. Folder `tests`, `tools`, `scripts` dan berkas `.md` tidak ikut.

Kapabilitas artifact: `assets`, `db`, `downloads`, `sample` dengan gambar, `ui`, `user`. Jangan dihapus.

## Yang harus dijaga

- Data tersimpan harus tetap terbuka. Jangan ubah nama koleksi `items`, `outfits`, dokumen `prefs/main`, kunci `fr-ymd`, atau IndexedDB `fashion-repository-ymd` tanpa pemindahan data.
- Isi `prefs/main`: `log` (tanggal pakai per pakaian), `hari` (pasangan per tanggal), `kotor`, dan `fav` dari versi lama.
- Pakaian user dengan kategori lama (sepatu, dress, tas, dan lainnya) tidak ikut roda, tetapi harus tetap terlihat di Lemari. Daftarnya di `LAMA`, `js/data.js`.
- Foto pribadi atau isi lemari user tidak boleh masuk repo ini. Foto uji di `tests/foto` buatan.
- Gambar di `t/` dan `t/ukuran.json` memakai satuan model yang sama dengan `m/`. Kalau pakaian diubah, render ulang dengan `tools/web/gambar-pakaian.mjs`.
- `app.js` tidak boleh memuat three.js langsung. Modul 3D dan foto dimuat saat dibutuhkan supaya app cepat terbuka.
- `THIRD_PARTY.md` dan folder `licenses` tidak boleh hilang.
- Teks antarmuka: huruf kapital di awal kalimat saja, tanpa em dash dan tanpa emoji.
