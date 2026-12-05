import os
from PIL import Image


def make_square_icon(src_file: str, dst_file: str, size: int = 512) -> None:
  img = Image.open(src_file).convert("RGBA")
  w, h = img.size
  side = min(w, h)
  left = (w - side) // 2
  top = (h - side) // 2
  square = img.crop((left, top, left + side, top + side))
  resized = square.resize((size, size), Image.Resampling.LANCZOS)
  resized.save(dst_file, "PNG")
  print(f"Created icon: {dst_file} ({size}x{size})")


def build_both_app_icons(logos_dir: str = "jarvis_logos") -> None:
  main_src = os.path.join(logos_dir, "main_jarvis_ai_logo.png")
  mini_src = os.path.join(logos_dir, "mini_jarvis_as_logo.png")

  if not (os.path.exists(main_src) and os.path.exists(mini_src)):
    print("முதலில் python split_logos.py ரன் செய்யவும்.")
    return

  os.makedirs("app_icons/main_jarvis", exist_ok=True)
  os.makedirs("app_icons/mini_jarvis", exist_ok=True)

  for sz in (192, 512):
    make_square_icon(main_src, f"app_icons/main_jarvis/icon_{sz}.png", sz)
    make_square_icon(mini_src, f"app_icons/mini_jarvis/icon_{sz}.png", sz)


if __name__ == "__main__":
  build_both_app_icons()
