from pathlib import Path
import re
import shutil

root = Path("source/fatiha_android")
screen = root / "lib/screens/prayer_times_screen.dart"
screen.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile("v08_patch/prayer_times_screen.dart", screen)
home_panel = root / "lib/screens/home_datetime_panel.dart"
shutil.copyfile("v08_patch/home_datetime_panel.dart", home_panel)

pubspec = root / "pubspec.yaml"
p = pubspec.read_text(encoding="utf-8")
required = {
    "geolocator": "  geolocator: ^14.1.2",
    "http": "  http: ^1.3.0",
    "shared_preferences": "  shared_preferences: ^2.5.3",
}
missing = [line for package, line in required.items()
           if not re.search(r"^\s*" + re.escape(package) + r":", p, re.M)]
if missing:
    match = re.search(r"^dependencies:\s*$", p, re.M)
    if not match:
        raise SystemExit("Could not find dependencies section in pubspec.yaml")
    insert_at = match.end()
    p = p[:insert_at] + "\n" + "\n".join(missing) + p[insert_at:]
pubspec.write_text(p, encoding="utf-8")
home = root / "lib/screens/home_screen.dart"
h = home.read_text(encoding="utf-8")
lines = h.splitlines()
for import_line in ("import 'prayer_times_screen.dart';", "import 'home_datetime_panel.dart';"):
    if import_line not in h:
        last_import = max((i for i, line in enumerate(lines) if line.startswith("import ")), default=-1)
        lines.insert(last_import + 1, import_line)
h = "\n".join(lines) + "\n"
# Preserve the already-integrated date/time panel in the validated v0.7
# source. Older v0.4 packages still need the summary-card replacement.
if "const HomeDateTimePanel()," in h:
    pass
elif "const _PrayerSummaryCard()," in h:
    h = h.replace("const _PrayerSummaryCard(),", "const HomeDateTimePanel(),", 1)
else:
    h, count = re.subn(
        r"_PrayerSummaryCard\\(.*?PrayerTimesScreen\\(\\).*?\\),",
        "const HomeDateTimePanel(),",
        h,
        count=1,
        flags=re.S,
    )
    if count != 1:
        found = [line.strip() for line in h.splitlines() if "PrayerSummaryCard" in line]
        raise SystemExit("Could not locate homepage prayer summary widget. Found: " + repr(found))
h = h.replace("_QuickTile(icon: Icons.access_time_filled, title: 'নামাজের\\nসময়', subtitle: 'সময় দেখুন'),", "_QuickTile(icon: Icons.access_time_filled, title: 'নামাজের\\nসময়', subtitle: 'সময় দেখুন', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PrayerTimesScreen()))),")
h = h.replace("প্রাথমিক ডেমো: নামাজের সময়, সেহরি-ইফতার ও অন্যান্য লাইভ তথ্য এখনো সংযুক্ত নয়।", "নামাজের সময়সূচি: GPS অথবা জেলা নির্বাচন করে দেখুন। গণনাভিত্তিক সময়ের উৎস স্ক্রিনে উল্লেখ থাকে।")
replacement = """class _PrayerSummaryCard extends StatelessWidget {
  final VoidCallback onTap;
  const _PrayerSummaryCard({required this.onTap});
  @override
  Widget build(BuildContext context) => Card(
    clipBehavior: Clip.antiAlias,
    child: InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Row(children: [Icon(Icons.location_on_outlined, color: FatihaColors.forest), SizedBox(width: 6), Text('আপনার এলাকার নামাজের সময়', style: TextStyle(fontWeight: FontWeight.w600)), Spacer(), Icon(Icons.arrow_forward_ios, size: 15, color: FatihaColors.muted)]),
          const SizedBox(height: 12),
          const Text('GPS দিয়ে অবস্থান শনাক্ত করুন অথবা ৬৪ জেলার যেকোনো একটি বেছে নিন।', style: TextStyle(color: FatihaColors.muted, fontSize: 13)),
          const SizedBox(height: 10),
          const Row(children: [Icon(Icons.access_time, color: FatihaColors.gold), SizedBox(width: 8), Text('নামাজের সময়সূচি খুলুন', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: FatihaColors.emerald))]),
        ]),
      ),
    ),
  );
}

"""
if "class _PrayerSummaryCard extends StatelessWidget" in h:
    h, count = re.subn(r"class _PrayerSummaryCard extends StatelessWidget \\{.*?(?=class _QuickTile)", replacement, h, count=1, flags=re.S)
    if count != 1:
        raise SystemExit("Could not safely replace homepage prayer summary card")
elif "const HomeDateTimePanel()," in h:
    print("Premium home already uses HomeDateTimePanel; preserving the existing redesigned home.")
else:
    raise SystemExit("No supported homepage prayer summary layout found; refusing unsafe patch")
home.write_text(h, encoding="utf-8")

shell = root / "lib/screens/app_shell.dart"
s = shell.read_text(encoding="utf-8")
if "import 'prayer_times_screen.dart';" not in s:
    s = s.replace("import 'dua_amal_screen.dart';", "import 'dua_amal_screen.dart';\nimport 'prayer_times_screen.dart';")
s = s.replace("const SimpleSectionScreen(title: 'দৈনিক সূচি', subtitle: 'নামাজের সময় ও দৈনিক স্মরণিকা'),", "const PrayerTimesScreen(),")
shell.write_text(s, encoding="utf-8")

print("Applied v0.8 GPS/district prayer timetable integration.")
