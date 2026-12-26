# Pembuat model 3D

Folder ini hanya perlu kalau ingin mengubah bentuk badan, pakaian, rambut atau wajah bawaan. App tidak membutuhkannya untuk jalan.

## Yang dibutuhkan

- Linux, `gcc`, Python 3.13 (dipakai dengan `bpy` 5.3), Node 22, Chrome
- `pip install bpy numpy scipy opencv-python pillow libigl`
- `npm install` di akar repo
- Sumber model di folder `.ref` (atau tunjuk folder lain lewat `FR_REF`):

```bash
git clone https://github.com/makehumancommunity/makehuman .ref/mh
mkdir -p .ref/rb && git clone --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox.git .ref/rb/r
```

## Menjalankan

```bash
tools/build.sh pakaian   # badan, pakaian, rambut, kerutan: m/ dan w/
tools/build.sh kepala    # wajah, rambut, bentuk tubuh: h/ dan m/body_*.json
node tools/web/gambar-pakaian.mjs   # gambar kecil: t/
```

Hasil antara masuk ke `.work` (atau `FR_WORK`). Jalankan `pakaian` sebelum `kepala`, karena langkah kepala menambah peta tekstur wajah ke badan. Kalau badan dibuat ulang, hapus `.work/orig` dulu.

## Isi

- `pipe/`: badan (`body.py`), pola dan simulasi kain (`clothes.py`, `geo.py`, `cloth.c`), sepatu dan aksesori (`extras.py`), helai rambut (`strands.py`), kerutan (`wrinkle.py`, `wr.c`)
- `head/`: penyesuaian kepala ke badan (`warp.py`), tekstur (`bake.py`, `pack.py`), rambut (`hairpack.py`), patokan avatar (`facekit.py`), bentuk tubuh (`shape.py`)
- `web/`: langkah yang butuh browser

## Yang sudah dicek

Setelah dipindah ke repo, langkah `pack`, `hairpack`, `facekit` dan `reexp` dijalankan ulang dari hasil antara yang ada. Badan keluar sama persis, dan tekstur wajah beda rata-rata di bawah 0,5 dari 255. Rangkaian lengkap dari unduhan kosong belum pernah dijalankan sekali jalan.
