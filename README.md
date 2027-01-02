# Fashion Repository by YMD

Lemari pakaian yang diputar, bukan digulir. Atasan berjejer di satu roda, bawahan di roda lain. Putar keduanya untuk setelan acak, tahan salah satu, atau geser sendiri.

## Fitur

- **Dua roda**: digambar sebagai meteran jahit yang bertemu di garis pinggang. Putar acak, geser, tekan panah, atau tekan pakaian di sampingnya.
- **Tahan**: kunci satu roda dan putar yang lain.
- **Kotor dan cucian**: pakaian kotor tidak ikut terpilih sampai Cucian selesai ditekan.
- **Pakai hari ini**: satu setelan per hari, dengan catatan tujuh hari terakhir dan jumlah pakai tiap pakaian.
- **Peta padanan**: semua atasan terhadap semua bawahan, lengkap dengan warnanya dan tanda yang sudah pernah dipakai.
- **3D tanpa orang**: setelan tampil utuh seperti foto katalog, bisa diputar dan diperbesar.
- **Tambah dari foto**: latar dipotong otomatis di perangkat, bisa dirapikan dengan usapan, dan boleh ditambah foto belakang untuk 3D.
- **Pria dan wanita**: 33 pakaian contoh untuk mulai. Koleksi contoh bisa disembunyikan.
- **Penyimpanan**: di akun Claude saat dibuka di Claude, atau di browser saat dibuka dari tempat lain. Ada cadangan yang bisa diunduh dan dipulihkan.

## Cara pakai

| Tempat | Alamat |
| --- | --- |
| Artifact di Claude (penyimpanan di akun, isi nama otomatis dari foto) | https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB |
| Lokal | `python3 -m http.server 8080`, lalu buka http://localhost:8080 |
| GitHub Pages | https://malegiw.github.io/fashion-repository-by-ymd-/ |

App memakai modul JavaScript, jadi `index.html` harus dibuka lewat server seperti di atas, bukan klik dua kali dari folder. Tidak ada proses build dan tidak ada unduhan dari luar.

Setiap push ke `main` dicek lalu di-deploy ke GitHub Pages oleh GitHub Actions. Lemari di Pages terpisah dari lemari di artifact Claude.

| Tombol | Gunanya |
| --- | --- |
| Spasi | Putar |
| Panah kiri dan kanan | Geser atasan |
| Shift dan panah | Geser bawahan |

## Ukuran Indonesia

Pakaian contoh dijahit pada ukuran M pasaran Indonesia, untuk badan rata-rata pria 170 cm dan wanita 157 cm ([survei 286 mahasiswa dan 210 mahasiswi](https://media.neliti.com/media/publications/318036-studi-antropometri-mahasiswa-indonesia-b-072cac50.pdf)). Angkanya dirangkum dari tabel [Orami](https://www.orami.co.id/magazine/jenis-ukuran-baju), [Mamikos](https://mamikos.com/info/jenis-ukuran-baju-di-indonesia-gnr/?halaman=2), dan [Popmama](https://www.popmama.com/life/fashion-and-beauty/tips-pilih-kemeja-untuk-papa-lewat-online-00-m8kcd-5b1tjr). Ini ukuran pasaran, bukan dokumen SNI.

## Struktur

```
index.html        halaman dan gaya
js/app.js         layar utama, catatan, peta, lemari
js/roda.js        dua roda meteran: gambar, putaran, geseran
js/tiga.js        tampilan 3D pakaian
js/tambah.js      tambah dan ubah pakaian dari foto
js/               sisanya: bahan kain, pemotong latar, penyimpanan
lib/              three.js, TensorFlow.js, huruf Archivo
m/  w/            pakaian 3D dan peta kerutannya
t/                gambar pakaian contoh untuk roda
seg.json          penghapus latar foto
licenses/         teks lisensi pihak ketiga
scripts/check.mjs cek sebelum deploy
tests/            uji alur di browser
tools/            pembuat pakaian 3D, lihat tools/README.md
```

## Cek manual

```bash
node scripts/check.mjs        # sintaks, kelengkapan berkas, lisensi
npm install && npm test       # ditambah uji alur di Chrome, ukuran laptop dan ponsel
```

## Versi sebelumnya

Ruang ganti dengan model orang, wajah dari foto, ukuran tubuh, dan suasana 3D ada sampai commit `ef8227a`.

## Kredit

Render memakai three.js (MIT), pemotong latar U²-Net (Apache-2.0), dan pola pakaian dikepas di badan jahit MakeHuman (CC0). Daftar lengkapnya di [THIRD_PARTY.md](THIRD_PARTY.md).
