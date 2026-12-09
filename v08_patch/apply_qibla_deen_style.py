from pathlib import Path
import shutil

root = Path("source/fatiha_android")
screen = root / "lib/screens/qibla_compass_screen.dart"
pubspec = root / "pubspec.yaml"
image_source = Path("v08_patch/kaaba.webp")
if not screen.is_file() or not pubspec.is_file() or not image_source.is_file():
    raise SystemExit("Qibla source or Kaaba image missing; stopping safely.")

asset = root / "assets/images/kaaba.webp"
asset.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(image_source, asset)

text = screen.read_text()
start = text.find("                              Positioned(\n                                top: 5,")
end_marker = "                              const Icon(Icons.circle, size: 13, color: FatihaColors.gold),"
end = text.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Expected old Kaaba marker widget not found; refusing unsafe replacement.")
replacement = """                              Builder(builder: (context) {
                                final dialSize = math.min(
                                  340.0,
                                  MediaQuery.sizeOf(context).width - 36,
                                );
                                final markerRadius = dialSize / 2 - 42;
                                final angle = relative * math.pi / 180;
                                final markerCenter = Offset(
                                  dialSize / 2 + math.sin(angle) * markerRadius,
                                  dialSize / 2 - math.cos(angle) * markerRadius,
                                );
                                return Positioned(
                                  left: markerCenter.dx - 29,
                                  top: markerCenter.dy - 29,
                                  child: Container(
                                    width: 58,
                                    height: 58,
                                    padding: const EdgeInsets.all(7),
                                    decoration: BoxDecoration(
                                      color: const Color(0xFFFFFDF5),
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: FatihaColors.emerald,
                                        width: 2.5,
                                      ),
                                      boxShadow: const [
                                        BoxShadow(
                                          color: Color(0x22000000),
                                          blurRadius: 8,
                                          offset: Offset(0, 3),
                                        ),
                                      ],
                                    ),
                                    child: Image.asset(
                                      'assets/images/kaaba.webp',
                                      fit: BoxFit.contain,
                                    ),
                                  ),
                                );
                              }),
"""
text = text[:start] + replacement + text[end:]
text = text.replace("assets/images/kaaba.png", "assets/images/kaaba.webp")
screen.write_text(text)

yaml = pubspec.read_text()
if "  flutter_map:" not in yaml:
    yaml = yaml.replace("  geolocator: ^14.1.2\n", "  geolocator: ^14.1.2\n  flutter_map: ^8.1.1\n  latlong2: ^0.9.1\n")
if "    - assets/images/kaaba.webp" not in yaml:
    yaml = yaml.replace("  uses-material-design: true\n", "  uses-material-design: true\n  assets:\n    - assets/images/kaaba.webp\n")
pubspec.write_text(yaml)
print("Applied rotating compass dial, live-positioned Kaaba image marker, OSM route map dependencies and asset.")
