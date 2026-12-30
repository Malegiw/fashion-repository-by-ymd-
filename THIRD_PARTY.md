# Third-party notices

Full licence texts are in `licenses/`.

| Component | Where | Licence |
| --- | --- | --- |
| three.js r180, Copyright 2010-2025 Three.js Authors | `lib/three.*.js` | MIT, `three-MIT.txt` |
| TensorFlow.js, Copyright 2024 Google LLC | `lib/tf.min.js` | Apache-2.0, `Apache-2.0.txt` |
| Archivo, Copyright 2020 The Archivo Project Authors | `lib/archivo.woff2` | SIL OFL 1.1, `archivo-OFL-1.1.txt` |
| Microsoft Rocketbox avatars, Copyright 2020 Microsoft | faces, hair and lashes in `h/`, renders in `tests/foto/swafoto-*.jpg` | MIT, `microsoft-rocketbox-MIT.txt` |
| Microsoft Rocketbox animations, Copyright 2020 Microsoft | `m/gerak.json` | MIT, `microsoft-rocketbox-MIT.txt` |
| GNM Head v3.0, Copyright 2026 Google LLC, https://github.com/google/GNM | `h/gnm.json` | Apache-2.0, `Apache-2.0.txt` |
| MakeHuman base mesh and targets | bodies in `m/body_*.json`, body shape grids `h/body_*.json`; garments are cut from and fitted to these bodies | CC0 1.0, `makehuman-CC0-1.0.txt` |
| BlazeFace and Face Mesh, MediaPipe (Google) | `face/` | Apache-2.0, `Apache-2.0.txt` |
| Human by Vladimir Mandic, the packaging the two face models were taken from | `face/` | MIT, `human-MIT.txt` |
| U²-Net (small version, U²-Net-P) by Xuebin Qin et al. | `seg.json` | Apache-2.0, `Apache-2.0.txt` |

## Changes made

- Rocketbox: heads were reshaped to join the MakeHuman neck, textures were rebaked to a new layout and evened in tone, and hair was rebuilt into a thicker shell with strand cards.
- Rocketbox animations: six clips were retargeted to the app's 19 bones, resampled, and closed into loops.
- GNM: only 618 surface points were kept, with 50 identity and 36 expression components, stored as 8-bit numbers. The fitting code in `js/gnm.js` is original.
- MakeHuman: the two bodies were posed, given average Indonesian proportions, reduced to the parts the app draws, and given new texture coordinates.
- The scenes in `s/` (fitting room, runway, boutique street) are original work, modelled and lit with Blender Cycles. Their textures are computed, not photographed. The audience and mannequins are renders of the app's own models, which use Rocketbox heads and MakeHuman bodies.
- U²-Net-P, BlazeFace and Face Mesh: weights were converted to a compact JSON form. They were not retrained.

## Data

- Average height and weight: a survey of 286 male and 210 female Indonesian students, see README. How girths grow with weight follows the 2012 Anthropometric Survey of U.S. Army Personnel (ANSUR II), Natick technical report TR-15/007, public release. Only summary means are used.
- Garment sizes: ready-to-wear tables published by Indonesian shops and magazines, listed in README. Only the numbers are used.

## Design rules read from

No source code from these is included.

- Hallmark (nutlope/hallmark, MIT)
- unslop (heydamir/unslop, CC BY 4.0, credit Damir Sokolovsky)
- Astryx (meta/astryx, MIT), Hairline (lucasmarkes/hairline, MIT), 21st.dev
- Arc (uiarc.dev), beUI (beui.dev), Bencho (bencho.dev)
