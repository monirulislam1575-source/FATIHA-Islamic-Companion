from pathlib import Path

root = Path('source/fatiha_android')
source = Path('v08_patch/daily_wisdom_screen.dart')
target = root / 'lib/screens/daily_wisdom_screen.dart'
if not source.is_file():
    raise SystemExit('Daily wisdom screen source is missing.')
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(source.read_text(encoding='utf-8'), encoding='utf-8')

home = root / 'lib/screens/home_screen.dart'
s = home.read_text(encoding='utf-8')
if "import 'daily_wisdom_screen.dart';" not in s:
    anchor = "import 'hadith_advice_screen.dart';"
    if anchor not in s:
        anchor = "import 'quran_reader_screen.dart';"
    if anchor not in s:
        raise SystemExit('Could not find a safe home-screen import anchor.')
    s = s.replace(anchor, anchor + "\\nimport 'daily_wisdom_screen.dart';", 1)

needle = "const _DailyAyahCard(), const SizedBox(height: 9),"
addition = """const _DailyAyahCard(), const SizedBox(height: 9),
        _WideActionCard(icon: Icons.lightbulb_outline_rounded, title: 'আজকের শিক্ষা', subtitle: 'প্রতিদিনের আয়াত ও সাহাবিদের বাণী', onTap: () => _go(context, const DailyWisdomScreen())),
        const SizedBox(height: 9),"""
if 'DailyWisdomScreen()' not in s:
    if needle not in s:
        raise SystemExit('Could not locate the daily ayah card insertion point.')
    s = s.replace(needle, addition, 1)
home.write_text(s, encoding='utf-8')
print('Daily Wisdom screen installed and linked from home.')
