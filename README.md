# Eye Typography Generator

A Python script that transforms close-up photos or short videos of eyes into high-contrast, glowing typography videos—rendered directly to `.mp4` with no external video editor required.

Instead of drawing eyes geometrically, the script generates a dense wall of readable quotes and maps real pixel colors, shadows, eyelashes, and corneal catchlights directly onto the text with a subtle cinematic glow.

## Features

- **Classic & Cinematic Modes:** Switch between `"classic"` (natural colors, stationary text, clean contrast) and `"cinematic"` (color-graded presets, subtle scrolling text motion, and enhanced glow).
- **Auto Orientation Lock:** Automatically matches your source orientation—portrait inputs export to `1080x1920` (Reels/Shorts), and landscape inputs export to `1920x1080`.
- **Auto Video Stabilization:** Built-in two-pass optical-flow stabilizer smooths out handheld camera shake in video clips without any extra libraries.
- **Photo & Video Support:** Works with static images (`.jpg`, `.png`, `.webp`) using a smooth ease-in-out zoom, or short video clips (`.mp4`, `.mov`) so real blinks animate live through the text.
- **Zero Video Editor Needed:** Compiles frames straight into a ready-to-upload `.mp4` file using OpenCV and Pillow.

## Requirements

- Python 3.9+
- `opencv-python`
- `pillow`
- `numpy`

## Installation

1. Clone this repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/eye-typography-generator.git](https://github.com/YOUR_USERNAME/eye-typography-generator.git)
   cd eye-typography-generator
   ```

2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(On Windows, if `pip` is not recognized, use `py -m pip install -r requirements.txt`.)*

## Usage

Run the script directly from the terminal using command-line flags—no code edits required:

```bash
# Default run (reads eyes.mp4 in cinematic cyan_gold mode with stabilization)
python eye_typography.py

# Cinematic mode with cyber_blue color grade and auto-stabilization
python eye_typography.py -i my_clip.mp4 -m cinematic -c cyber_blue --stabilize

# Classic mode (natural colors, static text) with stabilization disabled
python eye_typography.py -i my_clip.mp4 -m classic --no-stabilize -o classic_out.mp4

# Photo with smaller font for sharper detail, locked to portrait (1080x1920)
python eye_typography.py -i portrait.jpg --font-size 12 --orientation portrait

# View all available flags
python eye_typography.py --help
```

*(On Windows, use `py` instead of `python` if `python` is not in your PATH.)*

## CLI Flags

| Flag | Choices / Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `-i`, `--input` | Path | `eyes.mp4` | Input photo (`.jpg`, `.png`, `.webp`) or video (`.mp4`, `.mov`) |
| `-o`, `--output` | Path | `viral_eye_typography.mp4` | Output `.mp4` filename |
| `-m`, `--mode` | `classic`, `cinematic` | `cinematic` | `classic` (natural colors, static text) or `cinematic` (graded, scrolling text, richer glow) |
| `-c`, `--color` | `natural`, `cyan_gold`, `noir`, `cyber_blue`, `crimson_dusk` | `cyan_gold` | Color-grading preset (used in `cinematic` mode) |
| `--orientation` | `auto`, `portrait`, `landscape`, `original` | `auto` | Locks output orientation (`auto` matches source) |
| `--stabilize` / `--no-stabilize` | Boolean flag | `--stabilize` | Enables or disables 2-pass optical-flow video stabilization |
| `--font-size` | Integer | `15` | Typography font size in px (smaller = sharper detail) |
| `--glow` | Float | `0.55` | Soft neon bloom intensity (`0.0` disables glow) |

To customize the quote pool (`QUOTES`), scrolling speeds (`SCROLL_SPEED_X` / `Y`), or photo zoom settings, edit the constants at the top of `eye_typography.py`.

## Tips for Best Results

- **Use dramatic lighting:** High-contrast close-ups showing both eyes, eyebrows, and the bridge of the nose produce the strongest optical illusion.
- **Short blinking clips work best:** A 4–6 second video of someone blinking through glowing text creates the most engaging loop.
- **Match font size to detail:** Try `FONT_SIZE = 11` or `12` for hyper-detailed portraits, or `16–18` if you want viewers to read the quotes easily on mobile screens.

## License

This project is open source and available under the [MIT License](LICENSE).