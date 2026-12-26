# Fashion Repository by YMD: aturan kerja untuk Claude

Pemilik repo: Yan, akun GitHub `Malegiw`. Laporan ke user singkat dan dalam bahasa Indonesia.

## Setiap kali app diubah

1. Sebelum mulai, samakan dengan versi live: artifact slug `7411010c-363f-43e3-a2f1-373cb2c9a9ee` (https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB).
2. Edit berkas di akar repo. Situs ini statis, tanpa build. Jangan menambah pemuatan dari CDN.
3. Jalankan `node scripts/check.mjs`. Untuk perubahan alur, jalankan juga `tests/lemari.mjs` dan `tests/avatar.mjs`.
4. Lihat hasilnya di desktop dan lebar 390px.
5. Commit ke `main` dengan pesan jelas dalam bahasa Indonesia, lalu push. GitHub Actions mengecek dan men-deploy ke https://malegiw.github.io/fashion-repository-by-ymd-/.
6. Perbarui artifact yang sama dengan berkas situs saja: `index.html`, `js`, `lib`, `h`, `m`, `t`, `w`, `face`, `seg.json`. Folder `tests`, `tools`, `scripts` dan berkas `.md` tidak ikut.

Kapabilitas artifact: `assets`, `db`, `downloads`, `sample` dengan gambar, `ui`, `user`. Jangan dihapus.

## Yang harus dijaga

- Data tersimpan harus tetap terbuka. Jangan ubah nama koleksi `items`, `outfits`, dokumen `prefs/main`, kunci `fr-ymd`, atau IndexedDB `fashion-repository-ymd` tanpa pemindahan data.
- Wajah dan ukuran tubuh user adalah data pribadi. Di artifact hanya disimpan di `data/users/<id>/`, dan swafotonya diolah di perangkat.
- Foto pribadi, wajah, atau isi lemari user tidak boleh masuk repo ini. Foto uji di `tests/foto` semuanya buatan atau render.
- `face` yang disimpan paling besar 138 KB karena batas dokumen database.
- Urutan segitiga badan di `m/body_*.json` tidak boleh berubah. Data penutup kulit di tiap pakaian bergantung padanya.
- `THIRD_PARTY.md` dan folder `licenses` tidak boleh hilang.
- Teks antarmuka: huruf kapital di awal kalimat saja, tanpa em dash dan tanpa emoji.
