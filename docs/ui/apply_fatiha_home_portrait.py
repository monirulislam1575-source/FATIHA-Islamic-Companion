from pathlib import Path
import re
import shutil

root = Path('source/fatiha_android')
asset_source = Path('docs/ui/assets/fatiha_home_portrait.webp')
if not asset_source.is_file():
    raise SystemExit('Original Fatiha portrait asset is missing.')
assets = root / 'assets'
assets.mkdir(parents=True, exist_ok=True)
shutil.copy2(asset_source, assets / 'fatiha_home_portrait.webp')

home = root / 'lib/screens/home_screen.dart'
s = home.read_text(encoding='utf-8')
pattern = r'class _WelcomeCard extends StatelessWidget \{.*?\n\}\nclass _QuickTile'
replacement = r"""class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard();
  @override
  Widget build(BuildContext context) => Container(
    height: 190,
    clipBehavior: Clip.antiAlias,
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(20),
      gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [FatihaColors.deepEmerald, FatihaColors.emerald, Color(0xFF08734D)]),
      border: Border.all(color: FatihaColors.gold, width: 1.4),
      boxShadow: const [BoxShadow(color: Color(0x44043D2D), blurRadius: 12, offset: Offset(0, 5))],
    ),
    child: Row(children: [
      Expanded(
        flex: 5,
        child: SizedBox.expand(
          child: Image.asset('assets/fatiha_home_portrait.webp', fit: BoxFit.cover, alignment: Alignment.topCenter),
        ),
      ),
      Expanded(
        flex: 6,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(8, 12, 12, 12),
          child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
            const Icon(Icons.auto_awesome, color: FatihaColors.paleGold, size: 20),
            const SizedBox(height: 5),
            const Text('السَّلَامُ عَلَيْكُمْ', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 15, fontWeight: FontWeight.w700)),
            const SizedBox(height: 7),
            const Text('আসসালামু আলাইকুম', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w900, height: 1.2)),
            const SizedBox(height: 5),
            const Text('আপনার ইবাদতের সঙ্গী', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 12, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            Container(height: 2, width: 90, decoration: BoxDecoration(gradient: const LinearGradient(colors: [Colors.transparent, FatihaColors.gold, Colors.transparent]), borderRadius: BorderRadius.circular(2))),
            const SizedBox(height: 8),
            const Text('FATIHA', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontFamily: 'serif', fontSize: 22, fontWeight: FontWeight.w900, letterSpacing: 1.0)),
            const Text('Islamic Companion', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.w600)),
          ]),
        ),
      ),
    ]),
  );
}
class _QuickTile"""
s2, n = re.subn(pattern, replacement, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Could not safely replace the existing welcome card.')
home.write_text(s2, encoding='utf-8')

pubspec = root / 'pubspec.yaml'
p = pubspec.read_text(encoding='utf-8')
if 'assets/fatiha_home_portrait.webp' not in p:
    if '  assets:\n' in p:
        p = p.replace('  assets:\n', '  assets:\n    - assets/fatiha_home_portrait.webp\n', 1)
    else:
        p += '\nflutter:\n  assets:\n    - assets/fatiha_home_portrait.webp\n'
pubspec.write_text(p, encoding='utf-8')
print('Added the original, unretouched Fatiha portrait to the home welcome banner.')
