import math
import os
import random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ============================================================================
# SETTINGS — Edit these to customize your video
# ============================================================================
INPUT_PATH = "eyes.mp4"                  # Works with .jpg, .png, .mp4, .mov
OUTPUT_PATH = "new_eye_typography.mp4"

# Output resolution (1080x1920 = Instagram Reels / Shorts vertical)
# Set to None to keep the original photo/video aspect ratio
TARGET_SIZE = (1080, 1920)

FONT_SIZE = 15          # Smaller = sharper eye details; Larger = easier to read
LINE_SPACING = 17       # Vertical distance between lines of text
CONTRAST_BOOST = 1.35   # Makes eyes & catchlights pop against dark shadows
GLOW_STRENGTH = 0.55    # 0.0 = crisp text only, 0.6 = cinematic glow

# Photo-only animation settings
PHOTO_DURATION_SEC = 6
PHOTO_FPS = 30
ZOOM_START = 1.45       # Starts zoomed in on the eyes
ZOOM_END = 1.0          # Smoothly pulls back to full frame

# Words / lyrics that form the face (add your own!)
QUOTES = [
    "look beyond what you see",
    "we are made of stars",
    "silence has its own language",
    "the eyes never lie",
    "every thought leaves a trace",
    "nothing is ever truly invisible",
    "your perception creates your world",
    "beauty exists in the details",
    "there is more than meets the eye",
    "even darkness carries meaning",
    "consciousness observing itself",
    "infinite worlds inside a glance",
]


# ============================================================================
# CORE FUNCTIONS
# ============================================================================
def load_windows_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def create_text_mask(width: int, height: int, font_size: int, line_spacing: int) -> np.ndarray:
    """Pre-render a dense, edge-to-edge white-on-black wall of words as a float32 mask."""
    img = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(img)
    font = load_windows_font(font_size)
    rng = random.Random(42)

    y = 0
    while y < height:
        # Build a continuous line of quotes with slight random horizontal offset
        line_parts = []
        while len("  •  ".join(line_parts)) < (width // (font_size // 2)) + 40:
            line_parts.append(rng.choice(QUOTES))
        line_text = "   ".join(line_parts)

        x_offset = -rng.randint(0, 120)
        draw.text((x_offset, y), line_text, font=font, fill=255)
        y += line_spacing

    # Normalize to [0.0, 1.0] with 3 channels for fast RGB multiplication
    mask = np.array(img, dtype=np.float32) / 255.0
    return np.stack([mask, mask, mask], axis=-1)


def fit_frame(frame: np.ndarray, target_size: tuple) -> np.ndarray:
    """Center-crop and resize frame to fill target_size without stretching."""
    if target_size is None:
        return frame
    tw, th = target_size
    fh, fw = frame.shape[:2]
    scale = max(tw / fw, th / fh)
    nw, nh = int(fw * scale), int(fh * scale)
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_AREA)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return resized[y0 : y0 + th, x0 : x0 + tw]


def apply_typography_effect(frame: np.ndarray, text_mask: np.ndarray) -> np.ndarray:
    """Map real pixel colors & brightness onto the text mask with a subtle glow."""
    # 1. Boost contrast & crush deep blacks so the eyes stand out sharply
    f = frame.astype(np.float32) / 255.0
    f = np.clip((f - 0.12) * CONTRAST_BOOST, 0.0, 1.0)

    # 2. Multiply the real face/eyes by the text mask
    typed = f * text_mask

    # 3. Add soft glow on bright areas (iris, sclera, catchlights)
    if GLOW_STRENGTH > 0:
        glow = cv2.GaussianBlur(typed, (0, 0), sigmaX=6, sigmaY=6)
        typed = np.clip(typed + glow * GLOW_STRENGTH, 0.0, 1.0)

    return (typed * 255).astype(np.uint8)


def zoom_crop(frame: np.ndarray, zoom: float) -> np.ndarray:
    """Smoothly zoom into the center of the frame."""
    h, w = frame.shape[:2]
    cw, ch = int(w / zoom), int(h / zoom)
    x0 = (w - cw) // 2
    y0 = (h - ch) // 2
    cropped = frame[y0 : y0 + ch, x0 : x0 + cw]
    return cv2.resize(cropped, (w, h), interpolation=cv2.INTER_CUBIC)


def process_media() -> None:
    if not os.path.exists(INPUT_PATH):
        print(f"Error: '{INPUT_PATH}' not found. Place a photo or video in this folder.")
        return

    ext = os.path.splitext(INPUT_PATH)[1].lower()
    is_image = ext in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    if is_image:
        img = cv2.imread(INPUT_PATH)
        base_frame = fit_frame(img, TARGET_SIZE)
        h, w = base_frame.shape[:2]
        text_mask = create_text_mask(w, h, FONT_SIZE, LINE_SPACING)

        total_frames = PHOTO_DURATION_SEC * PHOTO_FPS
        writer = cv2.VideoWriter(OUTPUT_PATH, fourcc, PHOTO_FPS, (w, h))

        print(f"Rendering {total_frames} frames from photo ({w}x{h})...")
        for i in range(total_frames):
            # Smooth ease-in-out zoom curve
            t = i / max(1, total_frames - 1)
            ease = 0.5 - 0.5 * math.cos(t * math.pi)
            z = ZOOM_START + (ZOOM_END - ZOOM_START) * ease

            zoomed = zoom_crop(base_frame, z)
            out_frame = apply_typography_effect(zoomed, text_mask)
            writer.write(out_frame)

            if (i + 1) % 30 == 0 or i == total_frames - 1:
                print(f"  Progress: {int((i + 1) / total_frames * 100)}%")

        writer.release()

    else:
        cap = cv2.VideoCapture(INPUT_PATH)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        ret, first = cap.read()
        if not ret:
            print("Error: Could not read video file.")
            return

        first = fit_frame(first, TARGET_SIZE)
        h, w = first.shape[:2]
        text_mask = create_text_mask(w, h, FONT_SIZE, LINE_SPACING)
        writer = cv2.VideoWriter(OUTPUT_PATH, fourcc, fps, (w, h))

        print(f"Rendering video ({w}x{h} @ {fps:.1f} fps)...")
        writer.write(apply_typography_effect(first, text_mask))
        idx = 1

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = fit_frame(frame, TARGET_SIZE)
            writer.write(apply_typography_effect(frame, text_mask))
            idx += 1
            if idx % 30 == 0:
                pct = f" ({int(idx / total_frames * 100)}%)" if total_frames > 0 else ""
                print(f"  Processed {idx} frames{pct}")

        cap.release()
        writer.release()

    print(f"\nDone! Saved to: {os.path.abspath(OUTPUT_PATH)}")


if __name__ == "__main__":
    process_media()