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
pip install pillow tqdm
```

### Usage

Create 4K cutouts from an existing local image directory:
```bash
uv run roman/wallpaper_cutouts.py \
  --img-src-dir /path/to/source/images \
  --output-dir /path/to/wallpapers \
  --resolution 4k
```

Download the Roman First Look images first, then generate 5K cutouts:
```bash
uv run wallpaper_cutouts.py --download --resolution 2k --num-cutouts 3 --download-full-mosaic 
```

#### Options

| Flag | Default | Description |
| --- | --- | --- |
| `--img-src-dir` | `/Users/jimartin/Pictures/roman_flo_md` | Directory containing source images |
| `--output-dir` | `/Users/jimartin/Pictures/wallpapers` | Directory to save wallpaper cutouts |
| `--resolution` | `4k` | Cutout size: `2k`, `4k`, or `5k` |
| `--num-cutouts` | `5` | Number of random cutouts to create per image |
| `--download` | `False` | Download Roman First Look images from NASA before cropping |
| `--download-full-mosaic` | `False` | Download low-resolution full mosaic images into `--output-dir` |
