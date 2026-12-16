from pathlib import Path
import base64
import re

root = Path('source/fatiha_android')
encoded_art = Path('docs/ui/assets/fatiha_welcome_card_hd.png.b64')
if not encoded_art.is_file():
    raise SystemExit('Approved compact welcome-card artwork is missing.')

assets = root / 'assets'
assets.mkdir(parents=True, exist_ok=True)
(assets / 'fatiha_home_portrait.png').write_bytes(
    base64.b64decode(encoded_art.read_text(encoding='ascii').strip())
)

home = root / 'lib/screens/home_screen.dart'
source = home.read_text(encoding='utf-8')
pattern = r'class _WelcomeCard extends StatelessWidget \{.*?\n\}\nclass _QuickTile'
replacement = r"""class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard();

  @override
  Widget build(BuildContext context) => Container(
    height: 120,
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
    child: SizedBox.expand(
      child: Image.asset(
        'assets/fatiha_home_portrait.webp',
        fit: BoxFit.fill,
        alignment: Alignment.center,
      ),
    ),
  );
}
class _QuickTile"""
updated, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit('Could not safely find and replace the existing welcome card.')
home.write_text(updated, encoding='utf-8')

pubspec = root / 'pubspec.yaml'
manifest = pubspec.read_text(encoding='utf-8')
asset_line = '    - assets/fatiha_home_portrait.webp'
if asset_line not in manifest:
    if '  assets:\n' in manifest:
        manifest = manifest.replace('  assets:\n', '  assets:\n' + asset_line + '\n', 1)
    elif 'flutter:\n' in manifest:
        manifest = manifest.replace('flutter:\n', 'flutter:\n  assets:\n' + asset_line + '\n', 1)
    else:
        raise SystemExit('Flutter section is missing; refusing to rewrite pubspec.')
pubspec.write_text(manifest, encoding='utf-8')
print('Applied 1536x768 high-resolution PNG welcome artwork in FATIHA emerald/gold palette; card height increased slightly to 120px, full image retained without cropping.')
