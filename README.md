
# PixelSmith 🎨

**A procedural generative art studio built with Python and PySide6.**

PixelSmith is a desktop application for creating, exploring and collecting unique generative artwork using mathematical algorithms, custom colour palettes and configurable parameters.

**Current version: 0.3.0**

## ✨ Features

### Generative Art
- Spiral, Mandelbrot and Julia generation algorithms.
- Deterministic generation using seeds.
- Adjustable complexity and symmetry.
- Six built-in colour palettes.
- PNG artwork export.

### Artwork Gallery
- Save and organise generated artwork.
- Persistent local artwork collection.
- Thumbnail previews and artwork details.
- Search artworks by name, algorithm or palette.
- Sort by date or name.
- Reopen saved artwork with its original generation settings.
- Delete unwanted artwork.
- Export entire collections as ZIP archives.
- Import collections from ZIP archives.
- Import previews showing new artworks and duplicates before confirmation.
- Archive validation and duplicate detection.

### Interface
- Modern dark desktop interface.
- Interactive generation controls.
- Integrated artwork gallery.

## 🚀 Installation

### Requirements
- Python 3.11 or newer
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Charlie-devman/PixelSmith.git
cd PixelSmith
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -e .
```

### 4. Launch PixelSmith

```bash
pixelsmith
```

## 🎨 Algorithms

| Algorithm | Description |
|---|---|
| Spiral | Geometric patterns using rotational symmetry and seeded randomness. |
| Mandelbrot | Fractal imagery using the Mandelbrot set and smooth colouring. |
| Julia | Fractal imagery using seed-selected complex parameters. |

## ⚙️ Usage

1. Select a generation algorithm.
2. Enter a seed or generate a random one.
3. Adjust complexity.
4. Choose a colour palette.
5. Adjust symmetry when using Spiral.
6. Generate your artwork.
7. Export it as a PNG or save it to your gallery.

Use the gallery to browse, search, sort, reopen and manage saved artwork.

Collections can also be transferred between installations using ZIP import and export.

## 🧪 Tests

Run the automated test suite:

```bash
python -m pytest -v
```

## 🛠️ Technology

- Python
- PySide6
- NumPy
- Pillow
- SQLite
- pytest

## 🗺️ Roadmap

- Additional procedural algorithms.
- Advanced palette controls.
- High-resolution export.
- Further interface improvements.

## 📄 License

MIT License. See [LICENSE](LICENSE).

---

*PixelSmith — turning mathematics into art.*
