import sys
from pathlib import Path

from PIL import Image, ImageChops

frame_dir, output = map(Path, sys.argv[1:3])
images = []
durations = []
for frame in sorted(frame_dir.glob("*.png")):
    with Image.open(frame) as source:
        image = source.convert("RGB")
    if images and not ImageChops.difference(images[-1], image).getbbox():
        durations[-1] += 100
    else:
        images.append(image)
        durations.append(100)

if not images:
    sys.exit(f"No frames found in {frame_dir}")

palette = images[-1].quantize(colors=255, dither=Image.Dither.NONE)
frames = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images]
frames[0].save(output, save_all=True, append_images=frames[1:], duration=durations, loop=0)
print(f"{output}: {len(frames)} frames, {sum(durations) / 1000:g} seconds")
