from pathlib import Path
import re
import shutil

root = Path('source/fatiha_android')
asset_source = Path('docs/ui/assets/fatiha_home_portrait.webp')
if not asset_source.is_file():
    raise SystemExit('Blended Fatiha home banner asset is missing.')
assets = root / 'assets'
assets.mkdir(parents=True, exist_ok=True)
shutil.copy2(asset_source, assets / 'fatiha_home_portrait_source.webp')

# Build a seamless, full-bleed home banner from the original photo.
# The portrait pixels are not retouched; only the surrounding background is softened.
from PIL import Image, ImageFilter
import numpy as np

portrait = Image.open(asset_source).convert('RGB')
W, H = 1200, 600
# Use the same photo as a heavily softened, dark emerald backdrop.
cover_scale = max(W / portrait.width, H / portrait.height)
cover = portrait.resize((int(portrait.width * cover_scale), int(portrait.height * cover_scale)), Image.Resampling.LANCZOS)
left = (cover.width - W) // 2
top = (cover.height - H) // 2
bg = cover.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(34))
emerald = Image.new('RGB', (W, H), (4, 67, 49))
bg = Image.blend(bg, emerald, 0.70)

# Fade the emerald text-side over the blurred photo instead of using a hard split.
x = np.linspace(0.0, 1.0, W, dtype=np.float32)
fade = np.clip((x - 0.28) / 0.48, 0.0, 1.0)
fade = (fade * fade * (3.0 - 2.0 * fade) * 0.96)[None, :, None]
bg_arr = np.asarray(bg, dtype=np.float32)
green_arr = np.array([4.0, 67.0, 49.0], dtype=np.float32)[None, None, :]
blended = (bg_arr * (1.0 - fade) + green_arr * fade).clip(0, 255).astype('uint8')
banner = Image.fromarray(blended, 'RGB')

# Keep the original photo crisp on the left; feather only its right/bottom/top edges.
fg_h = 580
fg_w = int(portrait.width * fg_h / portrait.height)
fg = portrait.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
yy, xx = np.mgrid[0:fg_h, 0:fg_w]
right_fade = np.clip((fg_w * 0.88 - xx) / (fg_w * 0.22), 0.0, 1.0)
top_fade = np.clip(yy / 20.0, 0.0, 1.0)
bottom_fade = np.clip((fg_h - 1 - yy) / 24.0, 0.0, 1.0)
alpha = (right_fade * top_fade * bottom_fade * 255).astype('uint8')
mask = Image.fromarray(alpha, 'L').filter(ImageFilter.GaussianBlur(5))
banner.paste(fg, (0, 10), mask)
banner.save(assets / 'fatiha_home_portrait.webp', 'WEBP', quality=94, method=6)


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
      border: Border.all(color: const Color(0x334FC3A1), width: 0.6),
      boxShadow: const [BoxShadow(color: Color(0x44043D2D), blurRadius: 12, offset: Offset(0, 5))],
    ),
    child: Stack(fit: StackFit.expand, children: [
      Image.asset('assets/fatiha_home_portrait.webp', fit: BoxFit.cover),
      const DecoratedBox(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0x00043D2D), Color(0xCC043D2D), Color(0xF2043D2D)]))),
      Align(alignment: Alignment.bottomCenter, child: SizedBox(width: double.infinity, child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 14),
        child: Column(mainAxisSize: MainAxisSize.min, mainAxisAlignment: MainAxisAlignment.end, children: [
              const Icon(Icons.auto_awesome, color: FatihaColors.paleGold, size: 20),
              const SizedBox(height: 5),
              const Text('السَّلَامُ عَلَيْكُمْ', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 15, fontWeight: FontWeight.w700)),
              const SizedBox(height: 7),
              const Text('আসসালামু আলাইকুম', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w900, height: 1.2)),
              const SizedBox(height: 5),
              const Text('আপনার ইবাদতের সঙ্গী', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 12, fontWeight: FontWeight.w700)),
              const SizedBox(height: 10),
              const Text('FATIHA', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontFamily: 'serif', fontSize: 22, fontWeight: FontWeight.w900, letterSpacing: 1.0)),
              const Text('Islamic Companion', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.w600)),
        ]),
      )),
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
print('Applied the seamless emerald Fatiha welcome banner with no gold divider.')
