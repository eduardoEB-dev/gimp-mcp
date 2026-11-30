"""Strip the beige background from HeartPaws.png, preserving paws + heart.

Uses a color-distance approach with an anti-aliased alpha ramp so edges
between beige and the brown/pink features stay smooth.
"""
from PIL import Image
import numpy as np
import os

SRC = r"G:\gimp-mcp\Projects\Capibara\Images\HeartPaws.png"
DST = r"G:\gimp-mcp\Projects\Capibara\Images\HeartPaws_transparent.png"

im = Image.open(SRC).convert("RGBA")
arr = np.asarray(im, dtype=np.float64)  # H x W x 4 (R,G,B,A)

# Sample the background colour from the four corners (5x5 patches)
h, w = arr.shape[:2]
patches = [arr[:5, :5, :3], arr[:5, -5:, :3], arr[-5:, :5, :3], arr[-5:, -5:, :3]]
bg = np.concatenate([p.reshape(-1, 3) for p in patches], axis=0)
bg_mean = bg.mean(axis=0)
print(f"background mean RGB: {bg_mean}")

# Distance from each pixel's RGB to the background mean
rgb = arr[..., :3]
dist = np.linalg.norm(rgb - bg_mean, axis=2)  # H x W

# Tune the ramp: pixels well above the threshold keep full alpha.
# Beige is ~240,230,210; brown paws are much darker; pink heart is more saturated.
LOW = 25.0    # below this => fully transparent
HIGH = 55.0   # above this => fully opaque

alpha = np.clip((dist - LOW) / (HIGH - LOW), 0.0, 1.0) * 255.0

# Build output: keep original RGB, replace alpha with the mask
out = arr.copy()
out[..., 3] = alpha

result = Image.fromarray(out.astype(np.uint8), "RGBA")

# Verify corner transparency
px = result.getchannel("A")
corners = [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]
for cx, cy in corners:
    print(f"corner ({cx},{cy}) alpha = {px.getpixel((cx, cy))}")

# Verify a centre-of-image pixel (should be a feature, alpha ~255)
print(f"centre ({w//2},{h//2}) alpha = {px.getpixel((w//2, h//2))}")

os.makedirs(os.path.dirname(DST), exist_ok=True)
result.save(DST)
print(f"saved: {DST}  size={result.size}  mode={result.mode}")
