# Third-party notices

Full licence texts are in `licenses/`.

| Component | Where | Licence |
| --- | --- | --- |
| three.js r180, Copyright 2010-2025 Three.js Authors | `lib/three.*.js` | MIT, `three-MIT.txt` |
| TensorFlow.js, Copyright 2024 Google LLC | `lib/tf.min.js` | Apache-2.0, `Apache-2.0.txt` |
| Archivo, Copyright 2020 The Archivo Project Authors | `lib/archivo.woff2` | SIL OFL 1.1, `archivo-OFL-1.1.txt` |
| MakeHuman base mesh and targets | sewing forms in `tools/pola/`; the garments in `m/` were cut from and fitted to these forms | CC0 1.0, `makehuman-CC0-1.0.txt` |
| U²-Net (small version, U²-Net-P) by Xuebin Qin et al. | `seg.json` | Apache-2.0, `Apache-2.0.txt` |

## Changes made

- MakeHuman: the two forms were posed and given average Indonesian proportions. They are used only by the tools and are not loaded by the app.
- U²-Net-P: weights were converted to a compact JSON form. They were not retrained.

## Data

- Average height and weight behind the sewing forms: a survey of 286 male and 210 female Indonesian students, see README. How girths grow with weight follows the 2012 Anthropometric Survey of U.S. Army Personnel (ANSUR II), Natick technical report TR-15/007, public release. Only summary means are used.
- Garment sizes: ready-to-wear tables published by Indonesian shops and magazines, listed in README. Only the numbers are used.

## Ideas and design rules read from

No source code from these is included.

- The idea of a closet on two wheels, with hold, laundry and a wear map, comes from a public Claude artifact named "Hunting tooth closet" that the owner pointed to. This app's code, drawings and wheels are its own.
- Hallmark (nutlope/hallmark, MIT)
- unslop (heydamir/unslop, CC BY 4.0, credit Damir Sokolovsky)
- Astryx (meta/astryx, MIT), Hairline (lucasmarkes/hairline, MIT), 21st.dev
- Arc (uiarc.dev), beUI (beui.dev), Bencho (bencho.dev)
