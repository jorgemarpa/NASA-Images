import argparse
import math
import os
import random
import urllib.parse
import urllib.request
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image
from tqdm import tqdm

# Allow large high-resolution images without triggering DecompressionBombError
Image.MAX_IMAGE_PIXELS = None

ROMAN_FIRST_LOOK_URLS = [
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M912197P56F57W76FA1F75HH.jpg/jcr:content/renditions/25-Res.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M91239P2E7R443PXVB8R7Y3H.jpg/jcr:content/renditions/12.5-Res.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg/jcr:content/renditions/50-Res.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M912A0QA0JKBN3A99GAVHWZQ.jpg/jcr:content/renditions/25-Res.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M90ZZTSTZEH4SZN6SVCJZVN4.jpg/jcr:content/renditions/50-Res.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M8YEM6DKGDVYNZAXYC0F3DBX.jpg/jcr:content/renditions/50-Res.jpg",
]

ROMAN_FULL_MOSAIC_URLS = [
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M912197P56F57W76FA1F75HH.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M91239P2E7R443PXVB8R7Y3H.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M8YEM6DKGDVYNZAXYC0F3DBX.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M90ZZTSTZEH4SZN6SVCJZVN4.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg",
    "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/STScI-01M912A0QA0JKBN3A99GAVHWZQ.jpg",
]

RESOLUTIONS = {
    "2k": (2560, 1440),
    "4k": (3840, 2160),
    "5k": (5120, 2880),
    # Vertical phone resolutions (iPhone, Pixel, Galaxy)
    "iphone": (1179, 2556),
    "iphone-pro": (1206, 2622),
    "iphone-pro-max": (1320, 2868),
    "pixel": (1080, 2424),
    "pixel-pro": (1280, 2856),
    "pixel-pro-xl": (1344, 2992),
    "galaxy": (1080, 2340),
    "galaxy-ultra": (1440, 3120),
}


def _filename_from_url(img_url: str) -> str:
    """Derive a unique local filename from a NASA rendition URL."""
    parts = [p for p in urllib.parse.urlparse(img_url).path.split("/") if p]
    if "jcr:content" in parts:
        idx = parts.index("jcr:content")
        asset_stem = Path(parts[idx - 1]).stem if idx > 0 else "roman"
        rendition = parts[-1]
        return f"{asset_stem}_{rendition}"
    return parts[-1] if parts else "roman.jpg"


def download_roman_images(
    output_dir: str = "./roman_flo_md",
    urls: list[str] | None = None,
) -> list[Path]:
    """Download Roman Space Telescope first-look images from NASA."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    candidate_urls = urls if urls is not None else ROMAN_FIRST_LOOK_URLS

    downloaded: list[Path] = []
    for img_url in tqdm(candidate_urls, desc="Downloading images"):
        filename = _filename_from_url(img_url)
        dest = out_path / filename
        if dest.exists():
            downloaded.append(dest)
            continue

        try:
            dl_req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(dl_req, timeout=60) as dl_resp, open(dest, "wb") as f:
                f.write(dl_resp.read())
            downloaded.append(dest)
        except Exception as exc:
            print(f"Skipping {img_url}: {exc}")

    print(f"Downloaded/verified {len(downloaded)} images in {out_path}")
    return downloaded


def create_cutouts(
    input_dir: str = "./roman_flo_md",
    output_dir: str = "./wallpapers",
    num_cutouts: int = 5,
    cutout_width: int = 3840,
    cutout_height: int = 2160,
) -> None:
    """Create random 4K wallpaper cutouts from images in input_dir."""
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    img_files = sorted(
        p
        for ext in ("*.jpg", "*.jpeg", "*.png")
        for p in in_path.glob(ext)
    )
    print(f"Found {len(img_files)} images in {in_path}.")

    for img_file in tqdm(img_files, desc="Creating cutouts"):
        img = Image.open(img_file)
        img_width, img_height = img.size

        if img_width < cutout_width or img_height < cutout_height:
            print(f"Skipping {img_file.name}: smaller than {cutout_width}x{cutout_height}")
            continue

        for i in range(num_cutouts):
            left = random.randint(0, img_width - cutout_width)
            top = random.randint(0, img_height - cutout_height)
            right = left + cutout_width
            bottom = top + cutout_height

            cutout = img.crop((left, top, right, bottom))
            output_file = out_path / f"{img_file.stem}_cutout_{i + 1:02d}.png"
            cutout.save(output_file)


def create_panning_movie(
    input_dir: str = "./roman_flo_md",
    output_dir: str = "./wallpapers",
    width: int = 3840,
    height: int = 2160,
    duration_sec: float = 10.0,
    fps: int = 30,
    ping_pong: bool = False,
) -> Path | None:
    """Create a smooth, seamlessly looping panning .mov live wallpaper from a random image."""
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    duration_sec = max(1.0, min(float(duration_sec), 20.0))
    total_frames = max(2, int(round(duration_sec * fps)))

    img_files = sorted(
        p
        for ext in ("*.jpg", "*.jpeg", "*.png")
        for p in in_path.glob(ext)
    )
    eligible = []
    for p in img_files:
        with Image.open(p) as im:
            if im.width >= width and im.height >= height:
                eligible.append(p)

    if not eligible:
        print(f"No images in {in_path} are at least {width}x{height}.")
        return None

    chosen = random.choice(eligible)
    img = Image.open(chosen).convert("RGB")
    img_w, img_h = img.size
    max_x = img_w - width
    max_y = img_h - height

    # Pick a random start point and a random direction within bounds
    x0 = random.randint(0, max_x)
    y0 = random.randint(0, max_y)
    angle = random.uniform(0, 2 * math.pi)
    dx_dir = math.cos(angle)
    dy_dir = math.sin(angle)

    # Compute maximum valid travel distance along the chosen direction
    t_candidates = []
    if dx_dir > 1e-6:
        t_candidates.append((max_x - x0) / dx_dir)
    elif dx_dir < -1e-6:
        t_candidates.append(-x0 / dx_dir)
    if dy_dir > 1e-6:
        t_candidates.append((max_y - y0) / dy_dir)
    elif dy_dir < -1e-6:
        t_candidates.append(-y0 / dy_dir)

    max_dist = min(t_candidates) if t_candidates else 0.0
    dist = random.uniform(0.35 * max_dist, max_dist) if max_dist > 0 else 0.0
    x1 = x0 + dx_dir * dist
    y1 = y0 + dy_dir * dist

    res_label = next((k for k, v in RESOLUTIONS.items() if v == (width, height)), f"{width}x{height}")
    output_file = out_path / f"{chosen.stem}_pan_{res_label}.mov"

    writer = imageio.get_writer(
        str(output_file),
        fps=fps,
        codec="libx264",
        pixelformat="yuv420p",
        macro_block_size=1,
    )
    try:
        for i in tqdm(range(total_frames), desc=f"Rendering {output_file.name}"):
            t = i / (total_frames - 1) if total_frames > 1 else 0.0
            if ping_pong:
                # 0 -> 1 -> 0 over the duration for a seamless loop
                t_loop = 2.0 * t if t <= 0.5 else 2.0 * (1.0 - t)
            else:
                t_loop = t

            # Cosine ease-in-out for smooth acceleration/deceleration
            t_ease = 0.5 * (1.0 - math.cos(math.pi * t_loop))
            cx = int(round(x0 + (x1 - x0) * t_ease))
            cy = int(round(y0 + (y1 - y0) * t_ease))
            cx = max(0, min(cx, max_x))
            cy = max(0, min(cy, max_y))

            frame = img.crop((cx, cy, cx + width, cy + height))
            writer.append_data(np.asarray(frame))
    finally:
        writer.close()

    print(f"Saved panning movie: {output_file}")
    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download NASA Roman images and create 4K wallpaper cutouts.")
    parser.add_argument(
        "--img-src-dir",
        default="./roman_flo_md",
        help="Directory containing source images",
    )
    parser.add_argument(
        "--output-dir",
        default="./wallpapers",
        help="Directory to save wallpaper cutouts",
    )
    parser.add_argument(
        "--resolution",
        choices=list(RESOLUTIONS.keys()),
        default="4k",
        help="Cutout resolution: 2k (2560x1440), 4k (3840x2160), or 5k (5120x2880) (default: 4k)",
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download Roman first-look images from NASA before creating cutouts",
    )
    parser.add_argument(
        "--download-full-mosaic",
        action="store_true",
        help="Download low-resolution full mosaic image(s) into the wallpaper output directory",
    )
    parser.add_argument(
        "--num-cutouts",
        type=int,
        default=5,
        help="Number of random cutouts to create per image (default: 5)",
    )
    parser.add_argument(
        "--pan-movie",
        action="store_true",
        help="Create a smooth panning .mov live wallpaper from a random image",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Duration of the panning movie in seconds, up to 20s (default: 10.0)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Frames per second for the panning movie (default: 30)",
    )
    args = parser.parse_args()

    if args.download:
        download_roman_images(output_dir=args.img_src_dir)

    if args.download_full_mosaic:
        download_roman_images(output_dir=args.output_dir, urls=ROMAN_FULL_MOSAIC_URLS)

    cutout_width, cutout_height = RESOLUTIONS[args.resolution]
    if args.pan_movie:
        create_panning_movie(
            input_dir=args.img_src_dir,
            output_dir=args.output_dir,
            width=cutout_width,
            height=cutout_height,
            duration_sec=args.duration,
            fps=args.fps,
        )
    else:
        create_cutouts(
            input_dir=args.img_src_dir,
            output_dir=args.output_dir,
            num_cutouts=args.num_cutouts,
            cutout_width=cutout_width,
            cutout_height=cutout_height,
        )
