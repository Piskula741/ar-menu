# AR Menu: scan a QR code, see the dish on your table

Scan a QR code with a phone camera and a web page opens. Tap **View on your table** and a 3D model appears on the table through the camera, at real size. Nothing to install: it uses Google's `<model-viewer>`, which opens Scene Viewer / WebXR on Android and AR Quick Look on iPhone.

## What's in the folder

| File | What it is |
|---|---|
| `index.html` | The AR page. `index.html?item=rubiks-cube` shows one item; `index.html` lists them all. |
| `menu.json` | The list of items (name, description, price, model files). Edit this to add dishes. |
| `models/rubiks-cube.glb` | The test model, a 5.7 cm Rubik's cube. |
| `qr.html` | Makes a printable QR code for every item in `menu.json`. |
| `vendor/` | model-viewer 4.0.0 and a QR library, bundled so the page works without outside CDNs. |
| `tools/make_rubiks_cube.py` | The script that made the cube model (only needs numpy). |

## 1. Put it online (HTTPS is required for the camera)

Pick one:

- **Netlify Drop (2 minutes, no account needed to try):** open https://app.netlify.com/drop and drag the whole `ar-menu` folder (or unzip `ar-menu.zip` first) onto the page. You get an address like `https://random-name.netlify.app/`. Make a free account to keep it permanently.
- **GitHub Pages (free, permanent):** create a public repository, upload the contents of this folder, then Settings → Pages → Deploy from branch → `main` / root. Your address is `https://<username>.github.io/<repo>/`.
- Any other static host (Cloudflare Pages, Vercel, your own web server) works too. If you use your own server, make sure `.glb` is served as `model/gltf-binary` and `.usdz` as `model/vnd.usdz+zip`.

## 2. Make the QR code

Open `https://<your-address>/qr.html`. It fills in its own address and draws one QR code per item. Print the page or download each code as SVG. Each code points to `https://<your-address>/?item=<id>`.

## 3. Try it

- **iPhone (iOS 12+, Safari):** scan with the Camera app, tap the link, tap **View on your table**. Quick Look opens; move the phone slowly over the table.
- **Android (ARCore phone, Chrome):** same flow; Scene Viewer or WebXR opens.
- **Desktop:** you just get a 3D view you can drag around.

## Adding a real dish

1. Get a 3D model of the dish as a `.glb` file. Ways to get one:
   - **Photogrammetry on a phone:** Polycam, Luma AI, KIRI Engine, or RealityScan. Walk around the plate taking photos/video, export as GLB. On an iPhone with LiDAR, Apple's Object Capture (Reality Composer app) also works and exports USDZ.
   - Hire a 3D artist, or buy a model.
2. Keep it small so it loads fast on mobile data: aim for under 5 MB and textures at 2048 px or smaller. https://gltf.report can compress a GLB in the browser.
3. Make sure it's at real-world size in metres (a 26 cm plate = 0.26 units wide) and sits at y = 0.
4. Drop it in `models/` and add an entry to `menu.json`:

```json
{
  "id": "nachos",
  "name": "Loaded Nachos",
  "description": "Corn chips, beans, cheese, salsa, sour cream",
  "price": "€9.50",
  "glb": "models/nachos.glb",
  "usdz": ""
}
```

5. Re-upload the folder and print the new QR code from `qr.html`.

`usdz` is optional. If it's empty, iPhones build a USDZ from the GLB automatically. If a model looks wrong on iPhone (usually with complex materials), export a USDZ (Reality Converter on Mac, or Polycam can export one directly) and put its path there.

## Settings you may want to change (in `index.html`)

- `ar-scale="fixed"` keeps the model at true size. Remove it to let customers pinch to resize.
- `ar-placement="floor"` places on horizontal surfaces (tables). Use `wall` for posters.
- `auto-rotate` spins the model in the preview.
