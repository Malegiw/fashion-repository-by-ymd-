# Pembuat pakaian 3D

Folder ini hanya perlu kalau ingin mengubah atau menambah potongan pakaian. App tidak membutuhkannya untuk jalan.

## Yang dibutuhkan

- Linux, `gcc`, Python 3.13 (dipakai dengan `bpy` 5.3), Node 22, Chrome
- `pip install bpy numpy scipy opencv-python libigl`
- `npm install` di akar repo
- Sumber badan jahit di folder `.ref` (atau tunjuk folder lain lewat `FR_REF`):

```bash
git clone https://github.com/makehumancommunity/makehuman .ref/mh
```

## Menjalankan

```bash
tools/build.sh pakaian              # m/ dan w/
node tools/web/gambar-pakaian.mjs   # gambar untuk roda: t/, sekitar 13 detik per gambar
```

`tools/build.sh lib` lalu `python3 tools/pipe/clothes.py male tee` cukup untuk satu potong saja.

## Isi

- `pola/`: badan jahit pria dan wanita, seperti manekin di ruang potong. Dipakai untuk mengepas kain saat simulasi dan tidak pernah dimuat app
- `pipe/`: pola dan simulasi kain (`clothes.py`, `kit.py`, `geo.py`, `cloth.c`), ukuran badan rata-rata Indonesia (`body.py`, `proporsi.py`), kerutan (`wrinkle.py`, `wr.c`)
- `web/gambar-pakaian.mjs`: gambar tiap pakaian contoh dengan latar transparan, plus `t/ukuran.json`

Kotak di `t/ukuran.json` memakai satuan model (1 satuan = 91,1 cm), jadi baju dan celana pas saat bertumpuk di roda.
