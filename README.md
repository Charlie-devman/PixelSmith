# PixelSmith 🎨

**A procedural generative art studio built with Python and PySide6.**

PixelSmith is a desktop application for creating unique generative artwork using mathematical algorithms, custom colour palettes and configurable parameters.

## ✨ Features

- Spiral, Mandelbrot and Julia generation algorithms.
- Deterministic generation using seeds.
- Adjustable complexity and symmetry.
- Six built-in colour palettes.
- PNG artwork export.
- Modern dark desktop interface.

## 🚀 Installation

### Requirements
- Python 3.11 or newer
- Git

### 1. Clone the repository

Replace the placeholders with your GitHub details.

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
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

1. Select an algorithm.
2. Enter a seed or randomise it.
3. Adjust complexity.
4. Choose a colour palette.
5. Adjust symmetry when using Spiral.
6. Generate and export your artwork.

## 🧪 Tests

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

## 🛠️ Technology

- Python
- PySide6
- NumPy
- Pillow
- unittest

## 🗺️ Roadmap

- Additional procedural algorithms.
- Artwork gallery and saved creations.
- Advanced palette controls.
- High-resolution export.
- Further interface improvements.

## 📄 License

MIT License. See [LICENSE](LICENSE).

---

*PixelSmith — turning mathematics into art.*