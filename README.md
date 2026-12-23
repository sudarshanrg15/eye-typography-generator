# Eye Typography Generator

A Python script that transforms close-up photos or short videos of eyes into high-contrast, glowing typography videos—rendered directly to `.mp4` with no external video editor required.

Instead of drawing eyes geometrically, the script generates a dense wall of readable quotes and maps real pixel colors, shadows, eyelashes, and corneal catchlights directly onto the text with a subtle cinematic glow.

## Features

- **Photo & Video Support:** Works with static images (`.jpg`, `.png`, `.webp`) using a smooth ease-in-out zoom, or short video clips (`.mp4`, `.mov`) so real blinks animate live through the text.
- **Reels / Shorts Ready:** Automatically center-crops and exports to `1080x1920` (9:16 vertical) or preserves the original aspect ratio.
- **Customizable Typography & Glow:** Adjust font size, line spacing, contrast boost, glow intensity, and your own list of quotes or lyrics.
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

1. Place a close-up photo (`eyes.jpg`) or a short blinking video (`eyes.mp4`) inside the project folder.
2. Open `eye_typography.py` and set `INPUT_PATH` to your filename:
   ```python
   INPUT_PATH = "eyes.jpg"
   ```
3. Run the script:
   ```bash
   python eye_typography.py
   ```
   *(Or `py eye_typography.py` on Windows.)*

4. Your rendered video will be saved in the same folder as `viral_eye_typography.mp4`.

## Configuration

You can customize the output by editing the constants at the top of `eye_typography.py`:

| Setting | Default | Description |
| :--- | :--- | :--- |
| `INPUT_PATH` | `"eyes.jpg"` | Path to your input photo or video |
| `OUTPUT_PATH` | `"viral_eye_typography.mp4"` | Output `.mp4` filename |
| `TARGET_SIZE` | `(1080, 1920)` | Output resolution (`None` keeps original dimensions) |
| `FONT_SIZE` | `15` | Smaller = sharper facial detail; larger = more readable text |
| `LINE_SPACING` | `17` | Vertical spacing between lines of text |
| `CONTRAST_BOOST` | `1.35` | Enhances highlights and crushes dark shadows |
| `GLOW_STRENGTH` | `0.55` | Soft neon bloom on bright areas (`0.0` disables glow) |
| `QUOTES` | `[...]` | List of quotes, words, or lyrics used to form the image |

## Tips for Best Results

- **Use dramatic lighting:** High-contrast close-ups showing both eyes, eyebrows, and the bridge of the nose produce the strongest optical illusion.
- **Short blinking clips work best:** A 4–6 second video of someone blinking through stationary glowing text creates the most engaging loop.
- **Match font size to detail:** Try `FONT_SIZE = 11` or `12` for hyper-detailed portraits, or `16–18` if you want viewers to read the quotes easily on mobile screens.

## License

This project is open source and available under the [MIT License](LICENSE).