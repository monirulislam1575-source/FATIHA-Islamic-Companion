from pathlib import Path
import base64
import re
from PIL import Image, ImageFilter

root = Path('source/fatiha_android')
encoded_art = Path('docs/ui/assets/fatiha_welcome_card_compact.webp.b64')
if not encoded_art.is_file():
    raise SystemExit('Approved compact welcome-card artwork is missing.')

assets = root / 'assets'
assets.mkdir(parents=True, exist_ok=True)
decoded = base64.b64decode(encoded_art.read_text(encoding='ascii').strip())
source_image = assets / 'fatiha_home_portrait_source.webp'
source_image.write_bytes(decoded)
with Image.open(source_image) as im:
    im = im.convert('RGB').resize((1536, 768), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=3))
    im.save(assets / 'fatiha_home_portrait.png', format='PNG', optimize=True)
source_image.unlink()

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
asset_line = '    - assets/fatiha_home_portrait.png'
if asset_line not in manifest:
    if '  assets:\n' in manifest:
        manifest = manifest.replace('  assets:\n', '  assets:\n' + asset_line + '\n', 1)
    elif 'flutter:\n' in manifest:
        manifest = manifest.replace('flutter:\n', 'flutter:\n  assets:\n' + asset_line + '\n', 1)
    else:
        raise SystemExit('Flutter section is missing; refusing to rewrite pubspec.')
pubspec.write_text(manifest, encoding='utf-8')
print('Converted the supplied welcome artwork to PNG, enlarged and lightly sharpened for display; card height increased to 120px, preserving the full image and FATIHA emerald/gold palette.')
