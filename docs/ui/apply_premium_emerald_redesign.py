from pathlib import Path
import re
root = Path('source/fatiha_android') if Path('source/fatiha_android').exists() else Path('source')
theme = root / 'lib/theme/app_theme.dart'
home = root / 'lib/screens/home_screen.dart'

theme.write_text(r'''import 'package:flutter/material.dart';

abstract final class FatihaColors {
  static const emerald = Color(0xFF174B3A);
  static const forest = Color(0xFF2D7658);
  static const deepEmerald = Color(0xFF103A2E);
  static const gold = Color(0xFFC6A45A);
  static const ivory = Color(0xFFF7F5ED);
  static const mist = Color(0xFFE7EFE8);
  static const ink = Color(0xFF26342E);
  static const muted = Color(0xFF69756E);
  static const white = Color(0xFFFFFFFF);
  static const line = Color(0xFFE4E8E1);
}

abstract final class FatihaBrand {
  static const appName = 'FATIHA Islamic Companion';
  static const bengaliName = 'ফাতিহা';
  static const tagline = 'আল্লাহর স্মরণে, শান্তির পথে';
}

ThemeData buildFatihaTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: FatihaColors.emerald, brightness: Brightness.light, surface: FatihaColors.ivory);
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme.copyWith(primary: FatihaColors.emerald, onPrimary: FatihaColors.white, secondary: FatihaColors.gold, surface: FatihaColors.ivory, onSurface: FatihaColors.ink),
    scaffoldBackgroundColor: FatihaColors.ivory,
    appBarTheme: const AppBarTheme(backgroundColor: FatihaColors.emerald, foregroundColor: FatihaColors.white, centerTitle: true, elevation: 0, scrolledUnderElevation: 0, titleTextStyle: TextStyle(color: FatihaColors.white, fontSize: 18, fontWeight: FontWeight.w700), iconTheme: IconThemeData(color: FatihaColors.white)),
    navigationBarTheme: NavigationBarThemeData(backgroundColor: FatihaColors.white, indicatorColor: FatihaColors.mist, elevation: 5, height: 68,
      labelTextStyle: WidgetStateProperty.resolveWith((s) => TextStyle(fontSize: 11, fontWeight: s.contains(WidgetState.selected) ? FontWeight.w700 : FontWeight.w500, color: s.contains(WidgetState.selected) ? FatihaColors.emerald : FatihaColors.muted)),
      iconTheme: WidgetStateProperty.resolveWith((s) => IconThemeData(color: s.contains(WidgetState.selected) ? FatihaColors.emerald : FatihaColors.muted))),
    cardTheme: CardThemeData(color: FatihaColors.white, elevation: 1, shadowColor: const Color(0x12000000), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)), margin: EdgeInsets.zero),
    inputDecorationTheme: InputDecorationTheme(filled: true, fillColor: FatihaColors.white, contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14), border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.line)), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.line)), focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.forest, width: 1.5))),
    dividerTheme: const DividerThemeData(color: FatihaColors.line, thickness: 1, space: 1),
    tabBarTheme: const TabBarThemeData(labelColor: FatihaColors.emerald, unselectedLabelColor: FatihaColors.muted, indicatorColor: FatihaColors.gold, labelStyle: TextStyle(fontWeight: FontWeight.w700), unselectedLabelStyle: TextStyle(fontWeight: FontWeight.w500)),
    elevatedButtonTheme: ElevatedButtonThemeData(style: ElevatedButton.styleFrom(backgroundColor: FatihaColors.emerald, foregroundColor: FatihaColors.white, elevation: 0, padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 13), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)))),
    textButtonTheme: TextButtonThemeData(style: TextButton.styleFrom(foregroundColor: FatihaColors.emerald)),
    chipTheme: ChipThemeData(backgroundColor: FatihaColors.mist, selectedColor: FatihaColors.emerald.withValues(alpha: .12), side: const BorderSide(color: FatihaColors.line), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)), labelStyle: const TextStyle(color: FatihaColors.ink, fontWeight: FontWeight.w600)),
  );
}
''', encoding='utf-8')

s = home.read_text(encoding='utf-8')
welcome = r'''class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard();
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.fromLTRB(19, 18, 17, 18),
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(22),
      gradient: const LinearGradient(colors: [FatihaColors.emerald, FatihaColors.forest], begin: Alignment.topLeft, end: Alignment.bottomRight),
      border: Border.all(color: FatihaColors.gold.withValues(alpha: .35)),
      boxShadow: const [BoxShadow(color: Color(0x1D174B3A), blurRadius: 14, offset: Offset(0, 6))],
    ),
    child: Row(children: [
      const Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('السَّلَامُ عَلَيْكُمْ', style: TextStyle(color: Color(0xFFE3C98F), fontSize: 19, fontWeight: FontWeight.w600)),
        SizedBox(height: 8), Text('আসসালামু আলাইকুম', style: TextStyle(color: Colors.white, fontSize: 21, fontWeight: FontWeight.w800)),
        SizedBox(height: 5), Text(FatihaBrand.tagline, style: TextStyle(color: Color(0xDFFFFFFF), fontSize: 12.5)),
      ])),
      const SizedBox(width: 8),
      Container(width: 66, height: 66, decoration: BoxDecoration(color: Colors.white.withValues(alpha: .10), shape: BoxShape.circle, border: Border.all(color: FatihaColors.gold.withValues(alpha: .7))), child: const Icon(Icons.mosque_rounded, size: 37, color: Color(0xFFE3C98F))),
    ]),
  );
}'''
s, n = re.subn(r'class _WelcomeCard extends StatelessWidget \{.*?\n\}\n\nclass _PrayerSummaryCard', lambda _: welcome + '\n\nclass _PrayerSummaryCard', s, count=1, flags=re.S)
if n != 1: raise SystemExit('Welcome card target not found')
quick = r'''class _QuickTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback? onTap;
  const _QuickTile({required this.icon, required this.title, required this.subtitle, this.onTap});
  @override
  Widget build(BuildContext context) => Material(
    color: FatihaColors.white,
    borderRadius: BorderRadius.circular(17),
    child: InkWell(
      borderRadius: BorderRadius.circular(17),
      onTap: onTap ?? () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => SimpleSectionScreen(title: title.replaceAll('\n', ' '), subtitle: subtitle))),
      child: Container(
        padding: const EdgeInsets.fromLTRB(7, 7, 7, 6),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(18),
          gradient: const LinearGradient(
            begin: Alignment.topLeft, end: Alignment.bottomRight,
            colors: [Color(0xFFFFFFFF), Color(0xFFF9FBF8), Color(0xFFF0F5EF)],
          ),
          border: Border.all(color: FatihaColors.gold.withValues(alpha: .32), width: 0.8),
          boxShadow: const [
            BoxShadow(color: Color(0x14174B3A), blurRadius: 12, offset: Offset(0, 5)),
            BoxShadow(color: Color(0xBFFFFFFF), blurRadius: 2, offset: Offset(-1, -1)),
          ],
        ),
        child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
          Container(
            width: 40, height: 40,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(13),
              gradient: const LinearGradient(
                begin: Alignment.topLeft, end: Alignment.bottomRight,
                colors: [Color(0xFFF5F8F3), Color(0xFFE3EEE5)],
              ),
              border: Border.all(color: FatihaColors.white, width: 1.2),
              boxShadow: const [BoxShadow(color: Color(0x10174B3A), blurRadius: 5, offset: Offset(0, 2))],
            ),
            child: Icon(icon, color: FatihaColors.emerald, size: 23),
          ),
          const SizedBox(height: 5),
          Text(title, textAlign: TextAlign.center, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 11.2, height: 1.12, color: FatihaColors.ink)),
          const SizedBox(height: 2),
          Text(subtitle, textAlign: TextAlign.center, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 9, height: 1.0, color: FatihaColors.muted)),
        ]),
      ),
    ),
  );
}'''
s, n = re.subn(r'class _QuickTile extends StatelessWidget \{.*?\n\}\n\nclass _DailyVerseCard', lambda _: quick + '\n\nclass _DailyVerseCard', s, count=1, flags=re.S)
if n != 1: raise SystemExit('Quick tile target not found')
s = s.replace('childAspectRatio: 0.94,', 'childAspectRatio: 0.91,')
home.write_text(s, encoding='utf-8')
print('Premium Emerald global theme and home components applied.')
