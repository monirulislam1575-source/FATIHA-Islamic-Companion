from pathlib import Path

p = Path("source/fatiha_android/lib/screens/home_screen.dart")
s = p.read_text(encoding="utf-8")

replacements = [
    ("padding: const EdgeInsets.fromLTRB(7, 12, 7, 9),",
     "padding: const EdgeInsets.fromLTRB(7, 8, 7, 6),"),
    ("Container(width: 43, height: 43, decoration: BoxDecoration(color: FatihaColors.mist, borderRadius: BorderRadius.circular(14)), child: Icon(icon, color: FatihaColors.emerald, size: 25)),",
     "Container(width: 40, height: 40, decoration: BoxDecoration(color: FatihaColors.mist, borderRadius: BorderRadius.circular(13)), child: Icon(icon, color: FatihaColors.emerald, size: 23)),"),
    ("const SizedBox(height: 8),\n          Text(title,",
     "const SizedBox(height: 5),\n          Text(title,"),
    ("fontSize: 11.5, height: 1.18",
     "fontSize: 11.2, height: 1.12"),
    ("const SizedBox(height: 3),\n          Text(subtitle,",
     "const SizedBox(height: 2),\n          Text(subtitle,"),
    ("fontSize: 9.5, color: FatihaColors.muted",
     "fontSize: 9.0, height: 1.0, color: FatihaColors.muted"),
]
for old, new in replacements:
    if old not in s:
        raise SystemExit(f"Expected home tile layout fragment not found: {old[:90]!r}")
    s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("Reduced quick-entry tile vertical footprint to prevent small-screen bottom overflow.")
