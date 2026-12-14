from pathlib import Path
import shutil
root = Path('source/fatiha_android')
source = Path('v08_patch/hadith_advice_screen.dart')
target = root / 'lib/screens/hadith_advice_screen.dart'
if not source.is_file():
    raise SystemExit('Hadith & Advice screen source is missing.')
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, target)
home = root / 'lib/screens/home_screen.dart'
s = home.read_text(encoding='utf-8')
if "import 'hadith_advice_screen.dart';" not in s:
    anchor = "import 'quran_reader_screen.dart';"
    if anchor not in s: anchor = "import 'home_datetime_panel.dart';"
    if anchor not in s: raise SystemExit('Could not find home screen import anchor.')
    s = s.replace(anchor, anchor + "\nimport 'hadith_advice_screen.dart';", 1)
old = "_QuickTile(icon: Icons.menu_book_outlined, title: 'হাদিস ও\\nউপদেশ', subtitle: 'জ্ঞান অর্জন')"
new = "_QuickTile(icon: Icons.menu_book_outlined, title: 'হাদিস ও\\nউপদেশ', subtitle: 'জ্ঞান অর্জন', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const HadithAdviceScreen())))"
if old in s: s = s.replace(old, new, 1)
elif 'HadithAdviceScreen()' not in s: raise SystemExit('Could not find Hadith & Advice home tile.')
home.write_text(s, encoding='utf-8')
print('Installed Hadith & Advice screen and wired the home tile.')
