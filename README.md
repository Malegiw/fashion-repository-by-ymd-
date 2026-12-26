# Fashion Repository by YMD

Lemari pakaian dari foto dengan ruang ganti 3D. Foto baju, celana, rok, dress, sepatu atau aksesori, simpan ke lemari, lalu ganti pakaian model langsung di layar. Ada model pria dan wanita, dan modelnya bisa memakai wajah serta ukuran tubuh sendiri.

## Fitur

- **Lemari dari foto**: latar foto dihapus otomatis di perangkat, sablon dan warnanya dipasang ke pakaian 3D. Satu pakaian bisa punya foto depan dan belakang.
- **Kategori**: kaos, polo, kemeja, batik, sweater, hoodie, tank top, blus, jaket, blazer, kardigan, jeans, chino, jogger, kulot, rok, dress, gamis, sepatu, topi, hijab, kacamata dan tas. Ada 46 pakaian contoh untuk mulai.
- **Ruang ganti 3D**: putar, perbesar, balik ke belakang, dan ganti tiap bagian pakaian satu per satu.
- **Enam model** dengan kulit, rambut dan wajah dari tekstur foto, tiga pria dan tiga wanita.
- **Avatar sendiri**: satu swafoto dari depan menjadi wajah model, warna kulit mengikuti foto, dan bentuk tubuh mengikuti tinggi, berat dan ukuran yang diisi. Fotonya diolah di perangkat.
- **Outfit tersimpan**: simpan kombinasi, pakai lagi dengan satu tap.
- **Foto studio**: gambar resolusi tinggi dari model dengan pakaian yang sedang dipakai.
- **Penyimpanan**: di akun Claude saat dibuka di Claude, atau di browser saat dibuka dari tempat lain.

## Cara pakai

| Tempat | Alamat |
| --- | --- |
| Artifact di Claude (penyimpanan di akun, isi data otomatis dari foto) | https://claude.ai/artifact/FLH7fsEoKc7fR5wWRD2XjB |
| Lokal | `python3 -m http.server 8080`, lalu buka http://localhost:8080 |
| GitHub Pages | belum aktif, lihat di bawah |

App memakai modul JavaScript, jadi `index.html` harus dibuka lewat server seperti di atas, bukan klik dua kali dari folder. Tidak ada proses build dan tidak ada unduhan dari luar: semua pustaka dan model sudah ada di repo.

Di luar Claude, tombol isi otomatis nama dan kategori dari foto tidak muncul, dan lemari tersimpan di browser yang dipakai saja.

### Mengaktifkan GitHub Pages

Buka Settings, Pages, lalu pilih Source: GitHub Actions. Setelah itu setiap push ke `main` ikut di-deploy. Untuk akun GitHub gratis, Pages hanya tersedia kalau repo ini publik.

## Struktur

```
index.html        halaman dan gaya
js/               app: panggung 3D, bahan, foto, avatar, penyimpanan
lib/              three.js, TensorFlow.js, huruf Archivo
m/                badan, pakaian, sepatu, aksesori dan helai rambut
h/                kepala, rambut, tekstur wajah dan medan bentuk tubuh
t/                gambar kecil pakaian contoh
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

Wajah dan rambut model berasal dari Microsoft Rocketbox (MIT), badan dari MakeHuman (CC0), render memakai three.js (MIT). Daftar lengkapnya di [THIRD_PARTY.md](THIRD_PARTY.md).
