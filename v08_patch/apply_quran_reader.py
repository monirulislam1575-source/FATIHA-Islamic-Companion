from pathlib import Path
import shutil
root=Path('source/fatiha_android')
source=Path('v08_patch/quran_reader_screen.dart')
target=root/'lib/screens/quran_reader_screen.dart'
target.parent.mkdir(parents=True, exist_ok=True)
if not source.is_file():
    raise SystemExit('Quran reader source file is missing from v08_patch.')
shutil.copy2(source, target)
p=target
s=p.read_text(encoding='utf-8')
s=s.replace("setState(()=>{surahs=d,bookmarks=(prefs.getStringList('fatiha_quran_bookmarks_v1')??[]).toSet(),loading=false,error=null});","setState(() { surahs=d; bookmarks=(prefs.getStringList('fatiha_quran_bookmarks_v1')??[]).toSet(); loading=false; error=null; });")
s=s.replace("setState(()=>{loading=false,error='কুরআনের সূচি পাওয়া যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'});","setState(() { loading=false; error='কুরআনের সূচি পাওয়া যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'; });")
s=s.replace("setState(()=>{ar=d[0]['ayahs'] as List,bn=d[1]['ayahs'] as List,loading=false});","setState(() { ar=d[0]['ayahs'] as List; bn=d[1]['ayahs'] as List; loading=false; });")
s=s.replace("setState(()=>{loading=false,error='পাঠ লোড করা যায়নি। আবার চেষ্টা করুন।'});","setState(() { loading=false; error='পাঠ লোড করা যায়নি। আবার চেষ্টা করুন।'; });")
p.write_text(s,encoding='utf-8')
shell=root/'lib/screens/app_shell.dart'
s=shell.read_text(encoding='utf-8')
if "import 'quran_reader_screen.dart';" not in s:
 s=s.replace("import 'prayer_times_screen.dart';","import 'prayer_times_screen.dart';\nimport 'quran_reader_screen.dart';")
s=s.replace("const SimpleSectionScreen(title: 'কুরআন ও পাঠ', subtitle: 'কুরআন, সূরা ও নির্বাচিত আয়াত'),","const QuranReaderScreen(),")
shell.write_text(s,encoding='utf-8')
home=root/'lib/screens/home_screen.dart'
s=home.read_text(encoding='utf-8')
if "import 'quran_reader_screen.dart';" not in s:
 s=s.replace("import 'home_datetime_panel.dart';","import 'home_datetime_panel.dart';\nimport 'quran_reader_screen.dart';")
s=s.replace("_QuickTile(icon: Icons.menu_book, title: 'কুরআন\\nপাঠ', subtitle: 'সূরা ও আয়াত'),","_QuickTile(icon: Icons.menu_book, title: 'কুরআন\\nপাঠ', subtitle: 'সূরা ও আয়াত', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const QuranReaderScreen()))),")
if 'QuranReaderScreen()' not in shell.read_text(encoding='utf-8') or 'QuranReaderScreen()' not in home.read_text(encoding='utf-8'):
 raise SystemExit('Quran navigation insertion failed')
print('Quran reader screen and navigation patched.')
