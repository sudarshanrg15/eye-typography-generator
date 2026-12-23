import argparse
import math
import os
import random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ============================================================================
# DEFAULT SETTINGS (overridable via CLI flags)
# ============================================================================
DEFAULT_INPUT = "eyes.mp4"
DEFAULT_OUTPUT = "v4.1_eye_typography.mp4"
DEFAULT_RENDER_MODE = "cinematic"
DEFAULT_ORIENTATION = "auto"
DEFAULT_COLOR_PRESET = "cyan_gold"
DEFAULT_STABILIZE = True

STABILIZE_SMOOTHING = 15
STABILIZE_BORDER_ZOOM = 1.04

DEFAULT_FONT_SIZE = 15
DEFAULT_LINE_SPACING = 17
CONTRAST_BOOST = 1.35
DEFAULT_GLOW = 0.55

SCROLL_SPEED_X = 0.6
SCROLL_SPEED_Y = 0.25

PHOTO_DURATION_SEC = 6
PHOTO_FPS = 30
ZOOM_START = 1.45
ZOOM_END = 1.0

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
# CLI ARGUMENT PARSER
# ============================================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transform close-up eye photos or videos into glowing typography MP4s."
    )
    parser.add_argument(
        "-i", "--input",
        default=DEFAULT_INPUT,
        help=f"Input photo or video path (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_OUTPUT,
        help=f"Output MP4 path (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["classic", "cinematic"],
        default=DEFAULT_RENDER_MODE,
        help=f"Render mode: classic or cinematic (default: {DEFAULT_RENDER_MODE})",
    )
    parser.add_argument(
        "-c", "--color",
        choices=["natural", "cyan_gold", "noir", "cyber_blue", "crimson_dusk"],
        default=DEFAULT_COLOR_PRESET,
        help=f"Color-grading preset for cinematic mode (default: {DEFAULT_COLOR_PRESET})",
    )
    parser.add_argument(
        "--orientation",
        choices=["auto", "portrait", "landscape", "original"],
        default=DEFAULT_ORIENTATION,
        help=f"Output orientation lock (default: {DEFAULT_ORIENTATION})",
    )
    parser.add_argument(
        "--stabilize",
        action=argparse.BooleanOptionalAction,
        default=DEFAULT_STABILIZE,
        help="Enable or disable 2-pass video stabilization (--stabilize / --no-stabilize)",
    )
    parser.add_argument(
        "--font-size",
        type=int,
        default=DEFAULT_FONT_SIZE,
        help=f"Typography font size in px (default: {DEFAULT_FONT_SIZE})",
    )
    parser.add_argument(
        "--glow",
        type=float,
        default=DEFAULT_GLOW,
        help=f"Neon glow intensity, 0.0 to disable (default: {DEFAULT_GLOW})",
    )
    return parser.parse_args()


# ============================================================================
# TYPOGRAPHY & COLOR HELPERS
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


def resolve_target_size(src_w: int, src_h: int, orientation: str) -> tuple:
    """Lock output orientation to match source video/photo or user override."""
    if orientation == "original":
        return (src_w, src_h)
    if orientation == "portrait":
        return (1080, 1920)
    if orientation == "landscape":
        return (1920, 1080)
    return (1080, 1920) if src_h >= src_w else (1920, 1080)


def create_text_mask(width: int, height: int, font_size: int, line_spacing: int) -> np.ndarray:
    """Pre-render a dense, edge-to-edge white-on-black wall of words as a float32 mask."""
    img = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(img)
    font = load_windows_font(font_size)
    rng = random.Random(42)

    y = 0
    while y < height:
        line_parts = []
        while len("   ".join(line_parts)) < (width // max(1, font_size // 2)) + 40:
            line_parts.append(rng.choice(QUOTES))
        line_text = "   ".join(line_parts)

        x_offset = -rng.randint(0, 120)
        draw.text((x_offset, y), line_text, font=font, fill=255)
        y += line_spacing

    mask = np.array(img, dtype=np.float32) / 255.0
    return np.stack([mask, mask, mask], axis=-1)


def get_scrolled_mask(text_mask: np.ndarray, frame_idx: int, render_mode: str) -> np.ndarray:
    """Seamlessly shift the text mask in cinematic mode."""
    if render_mode == "classic" or (SCROLL_SPEED_X == 0 and SCROLL_SPEED_Y == 0):
        return text_mask
    shift_x = int(round(frame_idx * SCROLL_SPEED_X))
    shift_y = int(round(frame_idx * SCROLL_SPEED_Y))
    return np.roll(text_mask, shift=(shift_y, shift_x), axis=(0, 1))


def apply_color_grade(f_bgr: np.ndarray, render_mode: str, preset: str) -> np.ndarray:
    """Apply cinematic color grading to a normalized [0.0, 1.0] BGR float32 frame."""
    if render_mode == "classic" or preset == "natural":
        return f_bgr

    luma = 0.114 * f_bgr[:, :, 0] + 0.587 * f_bgr[:, :, 1] + 0.299 * f_bgr[:, :, 2]
    luma3 = np.stack([luma, luma, luma], axis=-1)

    if preset == "noir":
        tint = np.array([1.06, 1.02, 0.98], dtype=np.float32)
        return np.clip(luma3 * tint, 0.0, 1.0)

    if preset == "cyan_gold":
        shadow_col = np.array([0.85, 0.65, 0.10], dtype=np.float32)
        highlight_col = np.array([0.45, 0.88, 1.05], dtype=np.float32)
        graded = shadow_col * (1.0 - luma3) + highlight_col * luma3
        return np.clip(0.35 * f_bgr + 0.65 * (graded * luma3 * 1.45), 0.0, 1.0)

    if preset == "cyber_blue":
        shadow_col = np.array([1.05, 0.35, 0.12], dtype=np.float32)
        highlight_col = np.array([1.05, 0.98, 0.65], dtype=np.float32)
        graded = shadow_col * (1.0 - luma3) + highlight_col * luma3
        return np.clip(graded * luma3 * 1.35, 0.0, 1.0)

    if preset == "crimson_dusk":
        shadow_col = np.array([0.22, 0.14, 0.92], dtype=np.float32)
        highlight_col = np.array([0.42, 0.82, 1.05], dtype=np.float32)
        graded = shadow_col * (1.0 - luma3) + highlight_col * luma3
        return np.clip(0.25 * f_bgr + 0.75 * (graded * luma3 * 1.40), 0.0, 1.0)

    return f_bgr


def fit_frame(frame: np.ndarray, target_size: tuple) -> np.ndarray:
    """Center-crop and resize frame to fill target_size without stretching."""
    tw, th = target_size
    fh, fw = frame.shape[:2]
    if (fw, fh) == (tw, th):
        return frame
    scale = max(tw / fw, th / fh)
    nw, nh = int(fw * scale), int(fh * scale)
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_AREA)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return resized[y0 : y0 + th, x0 : x0 + tw]


def zoom_crop(frame: np.ndarray, zoom: float) -> np.ndarray:
    """Smoothly zoom into the center of the frame."""
    if zoom <= 1.0:
        return frame
    h, w = frame.shape[:2]
    cw, ch = int(w / zoom), int(h / zoom)
    x0 = (w - cw) // 2
    y0 = (h - ch) // 2
    cropped = frame[y0 : y0 + ch, x0 : x0 + cw]
    return cv2.resize(cropped, (w, h), interpolation=cv2.INTER_CUBIC)


def apply_typography_effect(
    frame: np.ndarray,
    text_mask: np.ndarray,
    frame_idx: int,
    render_mode: str,
    color_preset: str,
    glow_strength: float,
) -> np.ndarray:
    """Map real pixel colors & brightness onto the text mask with mode-aware glow."""
    f = frame.astype(np.float32) / 255.0
    f = np.clip((f - 0.12) * CONTRAST_BOOST, 0.0, 1.0)
    f = apply_color_grade(f, render_mode, color_preset)

    active_mask = get_scrolled_mask(text_mask, frame_idx, render_mode)
    typed = f * active_mask

    glow_amt = glow_strength * (0.65 if render_mode == "classic" else 1.0)
    if glow_amt > 0:
        glow = cv2.GaussianBlur(typed, (0, 0), sigmaX=6, sigmaY=6)
        typed = np.clip(typed + glow * glow_amt, 0.0, 1.0)

    return (typed * 255).astype(np.uint8)


# ============================================================================
# AUTO VIDEO STABILIZATION (2-PASS OPTICAL FLOW)
# ============================================================================
def moving_average(curve: np.ndarray, radius: int) -> np.ndarray:
    window_size = 2 * radius + 1
    kernel = np.ones(window_size) / window_size
    padded = np.pad(curve, (radius, radius), mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def compute_stabilization_transforms(video_path: str) -> np.ndarray:
    """Pass 1: Track frame-to-frame camera motion and compute smoothed transforms."""
    cap = cv2.VideoCapture(video_path)
    ret, prev = cap.read()
    if not ret:
        cap.release()
        return np.zeros((0, 3), dtype=np.float32)

    prev_gray = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
    transforms = []

    print("Pass 1/2: Analyzing video motion for stabilization...")
    while True:
        ret, curr = cap.read()
        if not ret:
            break
        curr_gray = cv2.cvtColor(curr, cv2.COLOR_BGR2GRAY)

        prev_pts = cv2.goodFeaturesToTrack(
            prev_gray, maxCorners=200, qualityLevel=0.01, minDistance=30, blockSize=3
        )
        dx, dy, da = 0.0, 0.0, 0.0
        if prev_pts is not None:
            curr_pts, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, curr_gray, prev_pts, None)
            if curr_pts is not None and status is not None:
                valid = status.ravel() == 1
                if np.count_nonzero(valid) >= 6:
                    m, _ = cv2.estimateAffinePartial2D(prev_pts[valid], curr_pts[valid])
                    if m is not None:
                        dx = float(m[0, 2])
                        dy = float(m[1, 2])
                        da = float(math.atan2(m[1, 0], m[0, 0]))

        transforms.append([dx, dy, da])
        prev_gray = curr_gray

    cap.release()
    if not transforms:
        return np.zeros((0, 3), dtype=np.float32)

    transforms = np.array(transforms, dtype=np.float32)
    trajectory = np.cumsum(transforms, axis=0)

    smoothed_trajectory = np.copy(trajectory)
    for i in range(3):
        smoothed_trajectory[:, i] = moving_average(trajectory[:, i], STABILIZE_SMOOTHING)

    difference = smoothed_trajectory - trajectory
    return transforms + difference


def stabilize_frame(frame: np.ndarray, dx: float, dy: float, da: float) -> np.ndarray:
    """Warp a single frame using its smoothed affine transform and trim edge wobble."""
    h, w = frame.shape[:2]
    m = np.array(
        [
            [math.cos(da), -math.sin(da), dx],
            [math.sin(da), math.cos(da), dy],
        ],
        dtype=np.float32,
    )
    warped = cv2.warpAffine(frame, m, (w, h), borderMode=cv2.BORDER_REFLECT)
    return zoom_crop(warped, STABILIZE_BORDER_ZOOM)


# ============================================================================
# MAIN PIPELINE
# ============================================================================
def process_media(args: argparse.Namespace) -> None:
    if not os.path.exists(args.input):
        print(f"Error: '{args.input}' not found. Provide a valid path with --input.")
        return

    ext = os.path.splitext(args.input)[1].lower()
    is_image = ext in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    line_spacing = max(args.font_size + 2, int(round(args.font_size * (DEFAULT_LINE_SPACING / DEFAULT_FONT_SIZE))))

    if is_image:
        img = cv2.imread(args.input)
        src_h, src_w = img.shape[:2]
        target_size = resolve_target_size(src_w, src_h, args.orientation)
        base_frame = fit_frame(img, target_size)
        h, w = base_frame.shape[:2]
        text_mask = create_text_mask(w, h, args.font_size, line_spacing)

        total_frames = PHOTO_DURATION_SEC * PHOTO_FPS
        writer = cv2.VideoWriter(args.output, fourcc, PHOTO_FPS, (w, h))

        print(f"Rendering photo ({w}x{h}) | Mode: {args.mode} | Color: {args.color}")
        for i in range(total_frames):
            t = i / max(1, total_frames - 1)
            ease = 0.5 - 0.5 * math.cos(t * math.pi)
            z = ZOOM_START + (ZOOM_END - ZOOM_START) * ease

            zoomed = zoom_crop(base_frame, z)
            writer.write(
                apply_typography_effect(zoomed, text_mask, i, args.mode, args.color, args.glow)
            )

            if (i + 1) % 30 == 0 or i == total_frames - 1:
                print(f"  Progress: {int((i + 1) / total_frames * 100)}%")

        writer.release()

    else:
        transforms = compute_stabilization_transforms(args.input) if args.stabilize else None

        cap = cv2.VideoCapture(args.input)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        ret, first = cap.read()
        if not ret:
            print("Error: Could not read video file.")
            return

        src_h, src_w = first.shape[:2]
        target_size = resolve_target_size(src_w, src_h, args.orientation)
        first = fit_frame(first, target_size)
        h, w = first.shape[:2]
        text_mask = create_text_mask(w, h, args.font_size, line_spacing)
        writer = cv2.VideoWriter(args.output, fourcc, fps, (w, h))

        stab_label = "ON" if args.stabilize else "OFF"
        print(
            f"Pass 2/2: Rendering video ({w}x{h} @ {fps:.1f} fps) | "
            f"Mode: {args.mode} | Color: {args.color} | Stabilization: {stab_label}"
        )
        writer.write(
            apply_typography_effect(first, text_mask, 0, args.mode, args.color, args.glow)
        )
        idx = 1

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if transforms is not None and (idx - 1) < len(transforms):
                dx, dy, da = transforms[idx - 1]
                frame = stabilize_frame(frame, dx, dy, da)

            frame = fit_frame(frame, target_size)
            writer.write(
                apply_typography_effect(frame, text_mask, idx, args.mode, args.color, args.glow)
            )
            idx += 1

            if idx % 30 == 0:
                pct = f" ({int(idx / total_frames * 100)}%)" if total_frames > 0 else ""
                print(f"  Processed {idx} frames{pct}")

        cap.release()
        writer.release()

    print(f"\nDone! Saved to: {os.path.abspath(args.output)}")


if __name__ == "__main__":
    process_media(parse_args())