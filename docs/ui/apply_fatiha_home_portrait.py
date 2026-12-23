from pathlib import Path
import re
import shutil
from PIL import Image

root = Path('source/fatiha_android')
approved_art = Path('docs/ui/assets/fatiha_home_portrait.webp')
if not approved_art.is_file():
    raise SystemExit("The committed approved FATIHA artwork is missing; refusing to substitute unrelated artwork.")

assets = root / 'assets'
assets.mkdir(parents=True, exist_ok=True)
with Image.open(approved_art) as im:
    if im.format != 'WEBP' or im.width / im.height != 2:
        raise SystemExit(f'Expected the committed 2:1 approved WebP, got {im.format} {im.size}.')
shutil.copyfile(approved_art, assets / 'fatiha_home_portrait.webp')

home = root / 'lib/screens/home_screen.dart'
source = home.read_text(encoding='utf-8')
nl = chr(10)
pattern = 'class _WelcomeCard extends StatelessWidget {' + '.*?' + nl + '}' + nl + 'class _QuickTile'
replacement = """class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard();

  @override
  Widget build(BuildContext context) => AspectRatio(
    aspectRatio: 160 / 213,
    child: Container(
      width: double.infinity,
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        boxShadow: const [
          BoxShadow(
            color: Color(0x44043D2D),
            blurRadius: 12,
            offset: Offset(0, 5),
          ),
        ],
      ),
      child: Image.asset(
        'assets/fatiha_home_portrait.webp',
        fit: BoxFit.contain,
        alignment: Alignment.center,
        width: double.infinity,
      ),
    ),
  );
}
class _QuickTile"""
updated, count = re.subn(pattern, lambda _: replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit('Could not safely find and replace the existing welcome card.')
home.write_text(updated, encoding='utf-8')

pubspec = root / 'pubspec.yaml'
manifest = pubspec.read_text(encoding='utf-8')
asset_line = '    - assets/fatiha_home_portrait.webp'
if asset_line not in manifest:
    if '  assets:' + nl in manifest:
        manifest = manifest.replace('  assets:' + nl, '  assets:' + nl + asset_line + nl, 1)
    elif 'flutter:' + nl in manifest:
        manifest = manifest.replace('flutter:' + nl, 'flutter:' + nl + '  assets:' + nl + asset_line + nl, 1)
    else:
        raise SystemExit('Flutter section is missing; refusing to rewrite pubspec.')
pubspec.write_text(manifest, encoding='utf-8')
print('Installed the committed approved artwork without editing or cropping; card preserves its original 160:213 portrait aspect ratio.')
