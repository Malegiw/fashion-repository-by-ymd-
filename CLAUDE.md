# Fashion Repository by YMD: aturan kerja untuk Claude

Pemilik repo: Yan, akun GitHub `Malegiw`. Laporan ke user singkat dan dalam bahasa Indonesia.

## Setiap kali app diubah

1. Sebelum mulai, samakan dengan versi live: artifact slug `7411010c-363f-43e3-a2f1-373cb2c9a9ee` (https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB).
2. Edit berkas di akar repo. Situs ini statis, tanpa build. Jangan menambah pemuatan dari CDN.
3. Jalankan `node scripts/check.mjs`. Untuk perubahan alur, jalankan juga `tests/lemari.mjs`, `tests/avatar.mjs`, dan `tests/suasana.mjs`.
4. Lihat hasilnya di desktop dan lebar 390px.
5. Commit ke `main` dengan pesan jelas dalam bahasa Indonesia, lalu push. GitHub Actions mengecek dan men-deploy ke https://malegiw.github.io/fashion-repository-by-ymd-/.
6. Perbarui artifact yang sama dengan berkas situs saja: `index.html`, `js`, `lib`, `h`, `m`, `s`, `t`, `w`, `face`, `seg.json`. Folder `tests`, `tools`, `scripts` dan berkas `.md` tidak ikut.

Kapabilitas artifact: `assets`, `db`, `downloads`, `sample` dengan gambar, `ui`, `user`. Jangan dihapus.

## Yang harus dijaga

- Data tersimpan harus tetap terbuka. Jangan ubah nama koleksi `items`, `outfits`, dokumen `prefs/main`, kunci `fr-ymd`, atau IndexedDB `fashion-repository-ymd` tanpa pemindahan data.
- Wajah dan ukuran tubuh user adalah data pribadi. Di artifact hanya disimpan di `data/users/<id>/`, dan swafotonya diolah di perangkat.
- Foto pribadi, wajah, atau isi lemari user tidak boleh masuk repo ini. Foto uji di `tests/foto` semuanya buatan atau render.
- `face` yang disimpan paling besar 138 KB karena batas dokumen database.
- Badan dasar berukuran rata-rata Indonesia. Pakaian dijahit pada ukuran M pasaran (`tools/pipe/clothes.py`, ukuran jadi tercetak saat dibuat). Ukuran lain dihitung di `js/ukuran.js` dan `sizeM` di `js/stage.js`. Angka di README dan `js/ukuran.js` harus sama.
- Urutan segitiga badan di `m/body_*.json` tidak boleh berubah. Data penutup kulit di tiap pakaian bergantung padanya.
- `THIRD_PARTY.md` dan folder `licenses` tidak boleh hilang.
- Nama medan ukuran `h`, `kg`, `bahu`, `dada`, `perut`, `pinggul`, `kaki`, `otot`, dan `cm` di `shape` sudah tersimpan di akun user. Ubah hanya dengan pemindahan data.
- Suasana digambar terpisah dari model: `js/env.js` menggambar latar, mengaburkannya, lalu `js/stage.js` menggambar model di atasnya. Kanal alfa bahan suasana berisi jarak ke kamera untuk depth of field, bukan tembus pandang.
- `h/gnm.json` dan `m/gerak.json` dibuat oleh `tools/head/gnm.py` dan `tools/pipe/gerak.py`. Kepala dasar baru di `h/` perlu ikut dihitung di `gnm.py`.
- Teks antarmuka: huruf kapital di awal kalimat saja, tanpa em dash dan tanpa emoji.
