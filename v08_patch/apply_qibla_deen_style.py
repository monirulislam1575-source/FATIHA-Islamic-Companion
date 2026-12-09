from pathlib import Path
import shutil

root = Path("source/fatiha_android")
screen = root / "lib/screens/qibla_compass_screen.dart"
pubspec = root / "pubspec.yaml"
screen_source = Path("v08_patch/qibla_compass_screen_deen_style.dart")
image_source = Path("v08_patch/kaaba.webp")
if not screen_source.is_file() or not image_source.is_file() or not pubspec.is_file():
    raise SystemExit("Deen-style Qibla screen or Kaaba image asset is missing.")
screen.parent.mkdir(parents=True, exist_ok=True)
asset = root / "assets/images/kaaba.webp"
asset.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(screen_source, screen)
shutil.copy2(image_source, asset)

yaml = pubspec.read_text()
if "  flutter_map:" not in yaml:
    yaml = yaml.replace("  geolocator: ^14.1.2\n", "  geolocator: ^14.1.2\n  flutter_map: ^8.1.1\n  latlong2: ^0.9.1\n")
if "    - assets/images/kaaba.webp" not in yaml:
    yaml = yaml.replace("  uses-material-design: true\n", "  uses-material-design: true\n  assets:\n    - assets/images/kaaba.webp\n")
pubspec.write_text(yaml)
print("Installed full Deen-style Qibla screen with live rotating N/E/S/W dial, true bearing-positioned Kaaba photo, and user-to-Makkah map route.")
