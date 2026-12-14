from pathlib import Path
import re
import shutil

root = Path('source/fatiha_android')
source = Path('v08_patch/quran_reader_screen.dart')
if not source.is_file():
    raise SystemExit('Quran reader source file is missing from v08_patch.')

target = root / 'lib/screens/quran_reader_screen.dart'
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, target)

shell = root / 'lib/screens/app_shell.dart'
s = shell.read_text(encoding='utf-8')
if "import 'quran_reader_screen.dart';" not in s:
    anchor = "import 'prayer_times_screen.dart';"
    if anchor not in s:
        raise SystemExit('Could not find app_shell import anchor.')
    s = s.replace(anchor, anchor + "\\nimport 'quran_reader_screen.dart';", 1)

# Replace only the Quran tab's placeholder, independent of whitespace/const formatting.
pattern = r"const\\s+SimpleSectionScreen\\(title:\\s*'কুরআন ও পাঠ',\\s*subtitle:\\s*'কুরআন, সূরা ও নির্বাচিত আয়াত'\\)"
s, count = re.subn(pattern, 'const QuranReaderScreen()', s, count=1)
if count != 1 and 'QuranReaderScreen()' not in s:
    raise SystemExit('Could not locate the Quran placeholder in app_shell.dart.')
shell.write_text(s, encoding='utf-8')

home = root / 'lib/screens/home_screen.dart'
h = home.read_text(encoding='utf-8')
if "import 'quran_reader_screen.dart';" not in h:
    anchor = "import 'home_datetime_panel.dart';"
    if anchor not in h:
        raise SystemExit('Could not find home_screen import anchor.')
    h = h.replace(anchor, anchor + "\\nimport 'quran_reader_screen.dart';", 1)

# Match the Quran quick tile even if formatting or line breaks differ.
tile = r"_QuickTile\\(icon:\\s*Icons\\.menu_book,\\s*title:\\s*'কুরআন\\\\nপাঠ',\\s*subtitle:\\s*'সূরা ও আয়াত'\\)"
replacement = "_QuickTile(icon: Icons.menu_book, title: 'কুরআন\\\\nপাঠ', subtitle: 'সূরা ও আয়াত', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const QuranReaderScreen())))"
h, tile_count = re.subn(tile, lambda _: replacement, h, count=1)
if tile_count != 1 and 'QuranReaderScreen()' not in h:
    raise SystemExit('Could not locate the Quran quick-access tile in home_screen.dart.')
home.write_text(h, encoding='utf-8')

# Guard against a partial patch: both destinations must be wired.
if 'QuranReaderScreen()' not in shell.read_text(encoding='utf-8'):
    raise SystemExit('Quran reader is not wired into the bottom navigation.')
if 'QuranReaderScreen()' not in home.read_text(encoding='utf-8'):
    raise SystemExit('Quran reader is not wired into the home quick-access tile.')

print('Quran reader screen, bottom navigation, and home quick-access tile patched.')
