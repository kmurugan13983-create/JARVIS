import glob
import os
from PIL import Image


def find_source_image(explicit_name: str = "1000044949.png") -> str | None:
  candidates = [
      explicit_name,
      os.path.join(os.path.expanduser("~"), explicit_name),
      os.path.expanduser(f"~/storage/downloads/{explicit_name}"),
      os.path.expanduser(f"~/storage/pictures/{explicit_name}"),
      os.path.expanduser(f"~/storage/dcim/{explicit_name}"),
  ]
  for path in candidates:
    if os.path.exists(path):
      return path

  # downloads / telegram / storage-ல பொருத்தமான PNG தேடுகிறது
  patterns = [
      os.path.expanduser("~/storage/downloads/**/*44949*.png"),
      os.path.expanduser("~/storage/downloads/**/Telegram/*.png"),
      os.path.expanduser("~/storage/pictures/**/*.png"),
      os.path.expanduser("~/storage/dcim/**/*.png"),
  ]
  for pat in patterns:
    matches = glob.glob(pat, recursive=True)
    if matches:
      return matches[0]
  return None


def split_jarvis_logos(input_path: str, out_dir: str = "jarvis_logos") -> None:
  os.makedirs(out_dir, exist_ok=True)
  img = Image.open(input_path).convert("RGBA")
  width, height = img.size
  mid_x = width // 2

  main_logo = img.crop((0, 0, mid_x, height))
  main_path = os.path.join(out_dir, "main_jarvis_ai_logo.png")
  main_logo.save(main_path, "PNG")

  mini_logo = img.crop((mid_x, 0, width, height))
  mini_path = os.path.join(out_dir, "mini_jarvis_as_logo.png")
  mini_logo.save(mini_path, "PNG")

  print(f"Source used: {input_path}")
  print(f"Saved Main JARVIS logo: {main_path} ({main_logo.size})")
  print(f"Saved Mini JARVIS logo: {mini_path} ({mini_logo.size})")


if __name__ == "__main__":
  found = find_source_image("1000044949.png")
  if found:
    split_jarvis_logos(found)
  else:
    print("1000044949.png கிடைக்கவில்லை. படத்தின் முழு path-ஐ சொல்லவும்.")
