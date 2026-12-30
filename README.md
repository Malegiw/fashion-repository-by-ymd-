# Fashion Repository by YMD

Lemari pakaian dari foto dengan ruang ganti 3D. Foto baju, celana, rok, dress, sepatu atau aksesori, simpan ke lemari, lalu ganti pakaian model langsung di layar. Ada model pria dan wanita, dan modelnya bisa memakai wajah serta ukuran tubuh sendiri.

## Fitur

- **Lemari dari foto**: latar foto dihapus otomatis di perangkat, sablon dan warnanya dipasang ke pakaian 3D. Satu pakaian bisa punya foto depan dan belakang.
- **Kategori**: kaos, polo, kemeja, batik, sweater, hoodie, tank top, blus, jaket, blazer, kardigan, jeans, chino, jogger, kulot, rok, dress, gamis, sepatu, topi, hijab, kacamata dan tas. Ada 52 pakaian contoh untuk mulai.
- **Ruang ganti 3D**: putar, perbesar, balik ke belakang, dan ganti tiap bagian pakaian satu per satu.
- **Suasana**: studio polos, kamar pas dengan cermin yang memperlihatkan punggung, catwalk dengan penonton, butik kota, atau foto tempat Anda sendiri.
- **Ukuran Indonesia**: pakaian dijahit pada ukuran M pasaran Indonesia dan bisa diganti S sampai XXL (celana pria 28 sampai 40). App menyarankan ukuran yang pas untuk badan Anda.
- **Gerakan**: berdiri, melihat sekitar, dan berjalan dari rekaman gerak orang asli, ditambah pose santai, bergaya, tangan di pinggang, dan melangkah.
- **Enam model** dengan kulit, rambut dan wajah dari tekstur foto, tiga pria dan tiga wanita.
- **Buat model saya**: isi tinggi dan berat, tambah satu foto muka. Bentuk kepala dihitung dengan model statistik kepala manusia (GNM) dan bisa dibuat lebih tepat dengan beberapa foto tambahan. Bentuk badan, lingkar dada, pinggang, pinggul, dan panjang kaki mengikuti ukuran itu, dan bisa disetel lagi dalam cm. Fotonya diolah di perangkat.
- **Outfit tersimpan**: simpan kombinasi, pakai lagi dengan satu tap.
- **Foto studio**: gambar resolusi tinggi dari model dengan pakaian yang sedang dipakai.
- **Penyimpanan**: di akun Claude saat dibuka di Claude, atau di browser saat dibuka dari tempat lain.

## Cara pakai

| Tempat | Alamat |
| --- | --- |
| Artifact di Claude (penyimpanan di akun, isi data otomatis dari foto) | https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB |
| Lokal | `python3 -m http.server 8080`, lalu buka http://localhost:8080 |
| GitHub Pages | https://malegiw.github.io/fashion-repository-by-ymd-/ |

App memakai modul JavaScript, jadi `index.html` harus dibuka lewat server seperti di atas, bukan klik dua kali dari folder. Tidak ada proses build dan tidak ada unduhan dari luar: semua pustaka dan model sudah ada di repo.

Di luar Claude, tombol isi otomatis nama dan kategori dari foto tidak muncul, dan lemari tersimpan di browser yang dipakai saja.

Setiap push ke `main` dicek lalu di-deploy ke GitHub Pages oleh GitHub Actions. Lemari di Pages terpisah dari lemari di artifact Claude.

## Efek 3D

Semuanya bisa dinyalakan atau dimatikan di Suasana, Efek 3D.

| Teknik | Dipakai untuk |
| --- | --- |
| Skeleton animation | 19 tulang menggerakkan badan dan pakaian; rok dan ujung baju ikut terdorong kaki |
| Texture mapping | kain, kulit, kayu, karpet, batu |
| Normal mapping | tenunan, kerutan, pori, serat kayu |
| Camera projection | hasil render butik dan foto tempat dilempar kembali ke bentuk 3D |
| Parallax | latar bergeser menurut jarak, karpet dan batu berelief, ruang di balik jendela butik |
| Alpha cutout | daun, rambut, manekin, penonton |
| Sprite animation | penonton bertepuk tangan, kilat kamera, daun gugur |
| Light baking | cahaya kamar pas dan catwalk dihitung dengan path tracing |
| Shadow mapping | bayangan model yang melembut menurut jarak |
| Planar reflections | cermin kamar pas dan lantai catwalk |
| Depth of field | latar kabur menurut bukaan lensa dan jarak, bisa diatur |

## Ukuran Indonesia

Badan dasar mengikuti rata-rata orang Indonesia: pria 170 cm dan sekitar 63 kg, wanita 157 cm dan sekitar 50 kg ([survei 286 mahasiswa dan 210 mahasiswi](https://media.neliti.com/media/publications/318036-studi-antropometri-mahasiswa-indonesia-b-072cac50.pdf)). Lingkar dada, pinggang, dan pinggul diturunkan dari tinggi dan berat itu dengan pola survei ANSUR II, jadi angka awalnya perkiraan. Isi ukuran sendiri dengan pita ukur supaya tepat.

Ukuran jadi pakaian, dalam cm:

| Pakaian | S | M | L | XL | XXL |
| --- | --- | --- | --- | --- | --- |
| Kaos pria, lebar dada x panjang | 47 x 65 | 50 x 67 | 53 x 70 | 56 x 72 | 59 x 76 |
| Kemeja pria, lebar dada x panjang | 51 x 70 | 53 x 72 | 55 x 72 | 57 x 74 | 59,5 x 76 |
| Kaos wanita, lebar dada x panjang | 39 x 55 | 42 x 58 | 45 x 61 | 48 x 64 | 51 x 67 |
| Kemeja wanita, lingkar dada | 90 | 94 | 98 | 102 | 107 |

Angkanya dirangkum dari tabel yang dipakai penjual dan media di Indonesia: [Orami](https://www.orami.co.id/magazine/jenis-ukuran-baju), [Mamikos](https://mamikos.com/info/jenis-ukuran-baju-di-indonesia-gnr/?halaman=2), [Popmama](https://www.popmama.com/life/fashion-and-beauty/tips-pilih-kemeja-untuk-papa-lewat-online-00-m8kcd-5b1tjr), dan tabel jeans 28 sampai 44 di [Lazada](https://www.lazada.co.id/products/pdp-i4981944959-s12573732752.html). Ini ukuran pasaran, bukan dokumen SNI. Tiap merek bisa berbeda 1 sampai 3 cm. Tabelnya ada di `js/ukuran.js`.

## Struktur

```
index.html        halaman dan gaya
js/               app: panggung 3D, bahan, foto, avatar, penyimpanan
lib/              three.js, TensorFlow.js, huruf Archivo
m/                badan, pakaian, sepatu, aksesori dan helai rambut
h/                kepala, rambut, tekstur wajah dan medan bentuk tubuh
t/                gambar kecil pakaian contoh
s/                suasana: geometri, peta cahaya, tekstur, lembar sprite
w/                peta kerutan kain
face/             pencari wajah dan 468 titik wajah
seg.json          penghapus latar foto
licenses/         teks lisensi pihak ketiga
scripts/check.mjs cek sebelum deploy
tests/            uji alur di browser
tools/            pembuat model 3D, lihat tools/README.md
```

## Cek manual

```bash
node scripts/check.mjs        # sintaks, kelengkapan berkas, lisensi
npm install && npm test       # ditambah uji alur di Chrome (beberapa menit)
```

## Kredit

Wajah, rambut, dan rekaman gerak berasal dari Microsoft Rocketbox (MIT), badan dari MakeHuman (CC0), bentuk kepala dari foto memakai Google GNM (Apache-2.0), render memakai three.js (MIT). Daftar lengkapnya di [THIRD_PARTY.md](THIRD_PARTY.md).
