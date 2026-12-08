# NASA-Images

A collection of scripts and downloaded imagery for NASA missions, including **Artemis II** and the **Nancy Grace Roman Space Telescope**.

## Repository Structure

```text
.
├── artemis-ii/
│   ├── get_json_artemis_ii_orion_2026.sh   # Fetch Artemis II Orion image metadata from NASA Images API
│   ├── artemis_ii_orion_2026.json          # Cached API search results (2026, JSC)
│   ├── json_to_wget_fullres.py             # Extract canonical full-res URLs as wget commands
│   ├── download_imgs_org_wget.sh           # Download original-resolution Artemis II images
└── roman/
    └── wallpaper_cutouts.py                # Download Roman Space Telescope images & generate wallpaper cutouts
```

## Artemis II (`artemis-ii/`)

Scripts to query the [NASA Images API](https://images-api.nasa.gov/search) for 2026 Artemis II / Orion imagery from Johnson Space Center (`JSC`) and download original-resolution (`~orig.jpg`) files.

### Usage

1. **Fetch metadata from the NASA Images API:**
   ```bash
   cd artemis-ii
   ./get_json_artemis_ii_orion_2026.sh
   ```

2. **Generate `wget` commands for full-resolution images:**
   ```bash
   python3 json_to_wget_fullres.py > download_imgs_org_wget.sh
   ```

3. **Download the images:**
   ```bash
   ./download_imgs_org_wget.sh
   ```

## Roman Space Telescope (`roman/`)

`wallpaper_cutouts.py` downloads images from the [NASA Roman Space Telescope gallery](https://science.nasa.gov/mission/roman-space-telescope/images/) and crops random wallpaper cutouts at 2K (`2560x1440`), 4K (`3840x2160`), or 5K (`5120x2880`) resolution.

### Requirements

- Python >= 3.10
- [`uv`](https://docs.astral.sh/uv/) (recommended)

Install dependencies with `uv`:

```bash
uv sync
```

Or with `pip`:

```bash
pip install pillow tqdm "imageio[ffmpeg]" numpy
```

### Usage

Create 4K cutouts from an existing local image directory:
```bash
uv run roman/wallpaper_cutouts.py \
  --img-src-dir /path/to/source/images \
  --output-dir /path/to/wallpapers \
  --resolution 4k
```

Download the Roman First Look images first, then generate 2K cutouts and full mosaics:
```bash
uv run wallpaper_cutouts.py --download --resolution 2k --num-cutouts 3 --download-full-mosaic 
```

Create a smooth, looping 5K panning `.mov` live wallpaper (15 seconds):
```bash
uv run roman/wallpaper_cutouts.py --pan-movie --resolution 5k --duration 15 --fps 30
```

#### Options

| Flag | Default | Description |
| --- | --- | --- |
| `--img-src-dir` | `/Users/jimartin/Pictures/roman_flo_md` | Directory containing source images |
| `--output-dir` | `/Users/jimartin/Pictures/wallpapers` | Directory to save wallpaper cutouts |
| `--resolution` | `4k` | Cutout/movie size: `2k`, `4k`, `5k`, `iphone`, `iphone-pro`, `iphone-pro-max`, `pixel`, `pixel-pro`, `pixel-pro-xl`, `galaxy`, `galaxy-ultra` |
| `--num-cutouts` | `5` | Number of random cutouts to create per image |
| `--pan-movie` | `False` | Create a smooth panning `.mov` live wallpaper instead of static cutouts |
| `--duration` | `10.0` | Duration of the panning movie in seconds (max `20.0`) |
| `--fps` | `30` | Frames per second for the panning movie |
| `--download` | `False` | Download Roman First Look images from NASA before cropping |
| `--download-full-mosaic` | `False` | Download low-resolution full mosaic images into `--output-dir` |

#### Using `.mov` Files as macOS Live Wallpapers

macOS does not include a built-in option in **System Settings → Wallpaper** to select a custom `.mov` file as a live desktop background. You can use them with either:

1. **Desktop Live Wallpaper App**: Use **Dynamic Wallpaper**, **Live Wallpaper** (Mac App Store), **Aerial**, or **Wallpaper Engine** to select any generated `.mov` file and loop it as your desktop background.
2. **Screen Saver**: Install **SaveHollywood** (a free macOS `.saver` plugin), then go to **System Settings → Screen Saver**, choose **SaveHollywood**, and point it to your `--output-dir` folder.
