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

Setelah `body.py` atau proporsi berubah, pindahkan badan yang ada tanpa mengubah urutan titik: simpan badan lama sebagai `.work/body_m_lama.json` dan `body_f_lama.json`, lalu `python3 tools/pipe/badan.py`. `python3 tools/pipe/proporsi.py` menghitung campuran target untuk ukuran rata-rata Indonesia.

Bentuk kepala dari foto dan rekaman gerak:

```bash
git clone https://github.com/google/GNM .ref/gnm/r
git -C .ref/gnm/r show fdfa4f1:gnm/shape/data/versions/v3_0/gnm_head.npz > .ref/gnm/gnm_head_v3.npz
python3 tools/head/gnm.py        # h/gnm.json
# salin berkas .fbx dari Assets/Animations di repo Rocketbox ke .work/mo, daftarnya di gerak.py
python3 tools/pipe/gerak.py      # m/gerak.json
```

Hasil antara masuk ke `.work` (atau `FR_WORK`). Jalankan `pakaian` sebelum `kepala`, karena langkah kepala menambah peta tekstur wajah ke badan. Kalau badan dibuat ulang, hapus `.work/orig` dulu.

## Suasana

```bash
cd tools/scene
python3 tex.py            # tekstur berulang, daun, sprite kilat dan daun gugur
python3 kamar.py 64       # kamar pas: geometri + peta cahaya
python3 catwalk.py 120    # aula catwalk
python3 saring.py kamar 2 .05 && python3 saring.py catwalk 3 .09   # buang derau
python3 toko.py           # ruang pajang di balik jendela
python3 kota.py && python3 kota.py gambar   # bentuk butik, lalu gambar proyeksinya
cd ../.. && node tools/web/penonton.mjs && node tools/web/gambar-tempat.mjs
```

`python3 kamar.py lihat` membuat pratinjau cepat di `.work`. Dengan dua inti prosesor, seluruh langkah butuh sekitar 45 menit.

## Isi

- `pipe/`: badan (`body.py`, `proporsi.py`, `badan.py`), gerakan (`gerak.py`), pola dan simulasi kain (`clothes.py`, `geo.py`, `cloth.c`), sepatu dan aksesori (`extras.py`), helai rambut (`strands.py`), kerutan (`wrinkle.py`, `wr.c`)
- `head/`: penyesuaian kepala ke badan (`warp.py`), tekstur (`bake.py`, `pack.py`), rambut (`hairpack.py`), patokan avatar (`facekit.py`), bentuk kepala GNM (`gnm.py`), bentuk tubuh (`shape.py`)
- `scene/`: tekstur, kamar pas, catwalk, dan butik untuk suasana
- `web/`: langkah yang butuh browser

## Yang sudah dicek

Setelah dipindah ke repo, langkah `pack`, `hairpack`, `facekit` dan `reexp` dijalankan ulang dari hasil antara yang ada. Badan keluar sama persis, dan tekstur wajah beda rata-rata di bawah 0,5 dari 255. Rangkaian lengkap dari unduhan kosong belum pernah dijalankan sekali jalan.
