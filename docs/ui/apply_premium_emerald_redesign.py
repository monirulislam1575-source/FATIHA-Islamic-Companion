from pathlib import Path
import re

root = Path('source/fatiha_android') if Path('source/fatiha_android').exists() else Path('source')

(root / 'lib/theme/app_theme.dart').write_text(r'''import 'package:flutter/material.dart';
abstract final class FatihaColors {
  static const emerald = Color(0xFF07583F);
  static const forest = Color(0xFF08734D);
  static const deepEmerald = Color(0xFF033D2D);
  static const gold = Color(0xFFE5BD55);
  static const paleGold = Color(0xFFFFE9A6);
  static const ivory = Color(0xFFFFF8E8);
  static const cream = Color(0xFFFFF0C8);
  static const mist = Color(0xFFE4F1E7);
  static const ink = Color(0xFF1C3028);
  static const muted = Color(0xFF6D786F);
  static const white = Color(0xFFFFFFFF);
  static const line = Color(0xFFE8D8A9);
}
abstract final class FatihaBrand {
  static const appName = 'FATIHA Islamic Companion';
  static const bengaliName = 'ফাতিহা';
  static const tagline = 'আপনার ইবাদতের সঙ্গী';
}
ThemeData buildFatihaTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: FatihaColors.emerald, brightness: Brightness.light, surface: FatihaColors.ivory);
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme.copyWith(primary: FatihaColors.emerald, onPrimary: FatihaColors.white, secondary: FatihaColors.gold, surface: FatihaColors.ivory, onSurface: FatihaColors.ink),
    scaffoldBackgroundColor: FatihaColors.ivory,
    appBarTheme: const AppBarTheme(backgroundColor: FatihaColors.deepEmerald, foregroundColor: FatihaColors.white, centerTitle: false, elevation: 0, scrolledUnderElevation: 0, titleTextStyle: TextStyle(color: FatihaColors.white, fontSize: 18, fontWeight: FontWeight.w700), iconTheme: IconThemeData(color: FatihaColors.paleGold)),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: FatihaColors.deepEmerald, indicatorColor: FatihaColors.gold, elevation: 10, height: 72,
      labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
      labelTextStyle: WidgetStateProperty.resolveWith((s) => TextStyle(fontSize: 10.5, fontWeight: s.contains(WidgetState.selected) ? FontWeight.w800 : FontWeight.w500, color: s.contains(WidgetState.selected) ? FatihaColors.paleGold : FatihaColors.white)),
      iconTheme: WidgetStateProperty.resolveWith((s) => IconThemeData(size: 23, color: s.contains(WidgetState.selected) ? FatihaColors.deepEmerald : FatihaColors.white))),
    cardTheme: CardThemeData(color: FatihaColors.white, elevation: 2, shadowColor: const Color(0x33043D2D), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)), margin: EdgeInsets.zero),
    inputDecorationTheme: InputDecorationTheme(filled: true, fillColor: FatihaColors.white, contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14), border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.line)), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.line)), focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: FatihaColors.forest, width: 1.5))),
    dividerTheme: const DividerThemeData(color: FatihaColors.line, thickness: 1, space: 1),
    tabBarTheme: const TabBarThemeData(labelColor: FatihaColors.emerald, unselectedLabelColor: FatihaColors.muted, indicatorColor: FatihaColors.gold, labelStyle: TextStyle(fontWeight: FontWeight.w700), unselectedLabelStyle: TextStyle(fontWeight: FontWeight.w500)),
    elevatedButtonTheme: ElevatedButtonThemeData(style: ElevatedButton.styleFrom(backgroundColor: FatihaColors.emerald, foregroundColor: FatihaColors.white, elevation: 2, padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 13), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)))),
    textButtonTheme: TextButtonThemeData(style: TextButton.styleFrom(foregroundColor: FatihaColors.emerald)),
    chipTheme: ChipThemeData(backgroundColor: FatihaColors.mist, selectedColor: FatihaColors.emerald.withValues(alpha: .12), side: const BorderSide(color: FatihaColors.line), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)), labelStyle: const TextStyle(color: FatihaColors.ink, fontWeight: FontWeight.w600)),
  );
}
''', encoding='utf-8')

(root / 'lib/screens/home_screen.dart').write_text(r'''import 'package:flutter/material.dart';
import '../theme/app_theme.dart';
import 'simple_section_screen.dart';
import 'dua_amal_screen.dart';
import 'tasbih_counter_screen.dart';
import 'qibla_compass_screen.dart';
import 'prayer_times_screen.dart';
import 'home_datetime_panel.dart';
import 'quran_reader_screen.dart';
import 'hadith_advice_screen.dart';
import '../features/ramadan/presentation/ramadan_home_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: PreferredSize(
      preferredSize: const Size.fromHeight(82),
      child: AppBar(
        automaticallyImplyLeading: false, titleSpacing: 12,
        title: Row(children: [
          Container(width: 58, height: 58, decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: FatihaColors.gold, width: 2), boxShadow: const [BoxShadow(color: Color(0x55000000), blurRadius: 8, offset: Offset(0, 3))]), child: ClipOval(child: Image.asset('assets/fatiha_launcher.jpg', fit: BoxFit.cover))),
          const SizedBox(width: 10),
          const Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.center, children: [
            Text('FATIHA', style: TextStyle(fontFamily: 'serif', color: FatihaColors.paleGold, fontSize: 25, fontWeight: FontWeight.w900, letterSpacing: 1.1, height: 1)),
            SizedBox(height: 3), Text('Islamic Companion', style: TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.w600, letterSpacing: .3)),
            Text('ফাতিহা • আপনার ইবাদতের সঙ্গী', style: TextStyle(color: FatihaColors.paleGold, fontSize: 10, height: 1.4)),
          ])),
        ]),
        actions: [
          IconButton(tooltip: 'নোটিফিকেশন', onPressed: () => _open(context, 'নোটিফিকেশন', 'আপনার স্মরণিকা এখানে দেখা যাবে।'), icon: const Icon(Icons.notifications_active_outlined, size: 25)),
          IconButton(tooltip: 'সেটিংস', onPressed: () => _open(context, 'সেটিংস', 'থিম, ভাষা ও অন্যান্য পছন্দ এখানে থাকবে।'), icon: const Icon(Icons.settings_outlined, size: 25)),
          const SizedBox(width: 4),
        ],
        flexibleSpace: const DecoratedBox(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [FatihaColors.deepEmerald, FatihaColors.emerald, Color(0xFF08734D)]))),
      ),
    ),
    body: Container(
      decoration: const BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0xFFFFFDF6), FatihaColors.ivory, Color(0xFFF5EBD0)])),
      child: ListView(padding: const EdgeInsets.fromLTRB(12, 12, 12, 24), children: [
        const _WelcomeCard(), const SizedBox(height: 12), const HomeDateTimePanel(), const SizedBox(height: 17),
        Row(children: [const _GoldRule(), const SizedBox(width: 8), Text('দ্রুত প্রবেশ', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900, color: FatihaColors.deepEmerald)), const SizedBox(width: 8), const Expanded(child: _GoldRule())]),
        const SizedBox(height: 10),
        LayoutBuilder(builder: (context, c) {
          final columns = c.maxWidth < 310 ? 2 : 4;
          final w = (c.maxWidth - (columns - 1) * 8) / columns;
          final h = columns == 4 ? (w * 1.30).clamp(96.0, 116.0) : 112.0;
          return GridView.count(crossAxisCount: columns, shrinkWrap: true, physics: const NeverScrollableScrollPhysics(), mainAxisSpacing: 9, crossAxisSpacing: 8, childAspectRatio: w / h, children: [
            _QuickTile(icon: Icons.menu_book_rounded, title: 'আল-কুরআন', onTap: () => _go(context, const QuranReaderScreen())),
            _QuickTile(icon: Icons.volunteer_activism_rounded, title: 'দোয়া ও আমল', onTap: () => _go(context, const DuaAmalScreen())),
            _QuickTile(icon: Icons.auto_stories_rounded, title: 'হাদিস', onTap: () => _go(context, const HadithAdviceScreen())),
            _QuickTile(icon: Icons.explore_rounded, title: 'কিবলা', onTap: () => _go(context, const QiblaCompassScreen())),
            _QuickTile(icon: Icons.access_time_filled_rounded, title: 'নামাজের সময়', onTap: () => _go(context, const PrayerTimesScreen())),
            _QuickTile(icon: Icons.headphones_rounded, title: 'অডিও', subtitle: 'কুরআন তিলাওয়াত', onTap: () => _go(context, const QuranReaderScreen())),
            _QuickTile(icon: Icons.fingerprint_rounded, title: 'তাসবিহ', onTap: () => _go(context, const TasbihCounterScreen()), goldIcon: true),
            _QuickTile(icon: Icons.nightlight_round, title: 'রমজান', subtitle: 'সেহরি ও ইফতার', onTap: () => _go(context, const RamadanHomeScreen())),
          ]);
        }),
        const SizedBox(height: 13), const _DailyAyahCard(), const SizedBox(height: 9),
        _WideActionCard(icon: Icons.shield_moon_rounded, title: 'সুরক্ষা ও বিশেষ আমল', subtitle: 'নির্বাচিত দোয়া ও নামাজের নির্দেশনা', onTap: () => _open(context, 'সুরক্ষা ও বিশেষ আমল', 'নির্বাচিত দোয়া ও নামাজের নির্দেশনা')),
        const SizedBox(height: 12),
        const Text('নামাজের সময়সূচি: GPS অথবা জেলা নির্বাচন করে দেখুন। সময়ের উৎস নামাজের সময়সূচি অংশে উল্লেখ থাকে।', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.muted, fontSize: 10.5, height: 1.4)),
      ]),
    ),
  );
  static void _go(BuildContext context, Widget page) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => page));
  static void _open(BuildContext context, String title, String subtitle) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => SimpleSectionScreen(title: title, subtitle: subtitle)));
}

class _GoldRule extends StatelessWidget {
  const _GoldRule();
  @override
  Widget build(BuildContext context) => Container(height: 1.3, decoration: BoxDecoration(gradient: const LinearGradient(colors: [Colors.transparent, FatihaColors.gold]), borderRadius: BorderRadius.circular(2)));
}
class _WelcomeCard extends StatelessWidget {
  const _WelcomeCard();
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.fromLTRB(14, 11, 14, 12),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(20), gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [FatihaColors.deepEmerald, FatihaColors.emerald, Color(0xFF08734D)]), border: Border.all(color: FatihaColors.gold, width: 1.2), boxShadow: const [BoxShadow(color: Color(0x44043D2D), blurRadius: 12, offset: Offset(0, 5)), BoxShadow(color: Color(0x55FFFFFF), blurRadius: 2, offset: Offset(-1, -1))]),
    child: Stack(children: [
      const Positioned(right: 2, top: 1, child: Icon(Icons.auto_awesome, color: FatihaColors.paleGold, size: 19)),
      Column(children: [
        const Text('السَّلَامُ عَلَيْكُمْ', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 17, fontWeight: FontWeight.w700)),
        const SizedBox(height: 3), const Text('আসসালামু আলাইকুম', textAlign: TextAlign.center, style: TextStyle(color: Colors.white, fontSize: 19, fontWeight: FontWeight.w900)),
        const SizedBox(height: 2), const Text('আপনার ইবাদতের সঙ্গী', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.paleGold, fontSize: 13, fontWeight: FontWeight.w700)),
        const SizedBox(height: 6), Container(height: 2, width: 110, decoration: BoxDecoration(gradient: const LinearGradient(colors: [Colors.transparent, FatihaColors.gold, Colors.transparent]), borderRadius: BorderRadius.circular(2))),
      ]),
    ]),
  );
}
class _QuickTile extends StatelessWidget {
  final IconData icon; final String title; final String? subtitle; final VoidCallback onTap; final bool goldIcon;
  const _QuickTile({required this.icon, required this.title, required this.onTap, this.subtitle, this.goldIcon = false});
  @override
  Widget build(BuildContext context) => Material(
    color: Colors.transparent, borderRadius: BorderRadius.circular(17),
    child: InkWell(borderRadius: BorderRadius.circular(17), onTap: onTap, child: Ink(
      decoration: BoxDecoration(borderRadius: BorderRadius.circular(17), gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFFFFFDF4), Color(0xFFFFF0C8), Color(0xFFFFE7A6)]), border: Border.all(color: FatihaColors.gold, width: 1.15), boxShadow: const [BoxShadow(color: Color(0x44043D2D), blurRadius: 8, offset: Offset(0, 4)), BoxShadow(color: Color(0xCCFFFFFF), blurRadius: 2, offset: Offset(-1, -1))]),
      child: Padding(padding: const EdgeInsets.symmetric(horizontal: 3, vertical: 7), child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
        Container(width: 42, height: 42, decoration: BoxDecoration(shape: BoxShape.circle, gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFF0B7B4D), FatihaColors.deepEmerald]), border: Border.all(color: FatihaColors.paleGold, width: 1.4), boxShadow: const [BoxShadow(color: Color(0x55043D2D), blurRadius: 5, offset: Offset(0, 2))]), child: Icon(icon, size: 24, color: goldIcon ? FatihaColors.paleGold : Colors.white)),
        const SizedBox(height: 6), Text(title, textAlign: TextAlign.center, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(color: FatihaColors.deepEmerald, fontSize: 10.8, height: 1.12, fontWeight: FontWeight.w900)),
        if (subtitle != null) ...[const SizedBox(height: 2), Text(subtitle!, textAlign: TextAlign.center, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(color: FatihaColors.muted, fontSize: 8.2, height: 1.0))],
      ])),
    )),
  );
}
class _DailyAyahCard extends StatelessWidget {
  const _DailyAyahCard();
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 11),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(18), gradient: const LinearGradient(colors: [Color(0xFFFFE28A), Color(0xFFFFF2C9), Color(0xFFFFD66C)]), border: Border.all(color: FatihaColors.gold, width: 1.2), boxShadow: const [BoxShadow(color: Color(0x33043D2D), blurRadius: 7, offset: Offset(0, 3))]),
    child: const Row(children: [
      Icon(Icons.menu_book_rounded, color: FatihaColors.deepEmerald, size: 35), SizedBox(width: 10),
      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('আজকের আয়াত', style: TextStyle(color: FatihaColors.deepEmerald, fontWeight: FontWeight.w900, fontSize: 13)),
        SizedBox(height: 3), Text('رَبِّ زِدْنِي عِلْمًا', style: TextStyle(color: FatihaColors.deepEmerald, fontSize: 17, fontWeight: FontWeight.w700)),
        Text('হে আমার রব! আমার জ্ঞান বৃদ্ধি করে দিন। • ত্বা-হা ২০:১১৪', maxLines: 2, overflow: TextOverflow.ellipsis, style: TextStyle(color: FatihaColors.ink, fontSize: 10.5)),
      ])), Icon(Icons.chevron_right_rounded, color: FatihaColors.deepEmerald, size: 27),
    ]),
  );
}
class _WideActionCard extends StatelessWidget {
  final IconData icon; final String title; final String subtitle; final VoidCallback onTap;
  const _WideActionCard({required this.icon, required this.title, required this.subtitle, required this.onTap});
  @override
  Widget build(BuildContext context) => Material(color: Colors.transparent, child: InkWell(onTap: onTap, borderRadius: BorderRadius.circular(18), child: Ink(
    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
    decoration: BoxDecoration(borderRadius: BorderRadius.circular(18), gradient: const LinearGradient(colors: [Color(0xFFE2F3DF), Color(0xFFBDE5C4)]), border: Border.all(color: FatihaColors.forest, width: 1), boxShadow: const [BoxShadow(color: Color(0x22043D2D), blurRadius: 6, offset: Offset(0, 3))]),
    child: Row(children: [Icon(icon, size: 31, color: FatihaColors.deepEmerald), const SizedBox(width: 11), Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(title, style: const TextStyle(color: FatihaColors.deepEmerald, fontSize: 13, fontWeight: FontWeight.w900)), Text(subtitle, style: const TextStyle(color: FatihaColors.ink, fontSize: 10.5))])), const Icon(Icons.chevron_right, color: FatihaColors.deepEmerald)]),
  )));
}
''', encoding='utf-8')

# Keep the existing five destinations and their original page actions; restyle only.
app_shell = root / 'lib/screens/app_shell.dart'
a = app_shell.read_text(encoding='utf-8')
a = a.replace("label: 'হোম')", "label: 'হোম')")
app_shell.write_text(a, encoding='utf-8')

# Preserve the live clock, Bangla/Gregorian/Hijri date and next-prayer calculations.
panel = root / 'lib/screens/home_datetime_panel.dart'
ps = panel.read_text(encoding='utf-8')
new_build = r'''  @override
  Widget build(BuildContext context) {
    final next = _nextPrayer();
    final weekdayBn = _bnDays[_now.weekday - 1];
    final weekdayEn = _enDays[_now.weekday - 1];
    final weekdayAr = _hijriWeekday.isEmpty ? _arDays[_now.weekday - 1] : _hijriWeekday;
    return Container(
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(borderRadius: BorderRadius.circular(22), gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [FatihaColors.deepEmerald, FatihaColors.emerald, Color(0xFF08734D)]), border: Border.all(color: FatihaColors.gold, width: 1.35), boxShadow: const [BoxShadow(color: Color(0x44043D2D), blurRadius: 12, offset: Offset(0, 5))]),
      child: Stack(children: [
        const Positioned(right: -8, bottom: -14, child: Icon(Icons.mosque_rounded, size: 126, color: Color(0x1FFFFFFF))),
        Padding(padding: const EdgeInsets.fromLTRB(15, 13, 15, 13), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [const Icon(Icons.access_time_filled_rounded, color: FatihaColors.paleGold, size: 19), const SizedBox(width: 7), Expanded(child: Text(_clock(_now, false), maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(color: Colors.white, fontSize: 23, fontWeight: FontWeight.w900, letterSpacing: .3))), const Icon(Icons.auto_awesome, color: FatihaColors.paleGold, size: 19)]),
          const SizedBox(height: 2), Text(_clock(_now, true), style: const TextStyle(color: Color(0xFFD7E8DC), fontSize: 11.5)),
          const SizedBox(height: 8), Container(height: 1, color: FatihaColors.paleGold.withValues(alpha: .48)),
          const SizedBox(height: 8), Text(weekdayBn + ' • ' + _banglaDate(_now), style: const TextStyle(color: FatihaColors.paleGold, fontSize: 13, fontWeight: FontWeight.w800)),
          const SizedBox(height: 3), Text(weekdayEn, style: const TextStyle(color: Color(0xFFD7E8DC), fontSize: 11.5)),
          const SizedBox(height: 3), Text(weekdayAr + ' • ' + _hijriArabic, textDirection: TextDirection.rtl, style: const TextStyle(color: Colors.white, fontSize: 13, fontWeight: FontWeight.w700)),
          Text(_hijriBangla, style: const TextStyle(color: Color(0xFFD7E8DC), fontSize: 11.5)),
          const SizedBox(height: 8), Container(height: 1, color: FatihaColors.paleGold.withValues(alpha: .48)), const SizedBox(height: 9),
          Row(children: [
            const Icon(Icons.mosque_rounded, color: FatihaColors.paleGold, size: 21), const SizedBox(width: 7),
            const Text('পরবর্তী নামাজ', style: TextStyle(color: Color(0xFFD7E8DC), fontSize: 11.5)), const Spacer(),
            Flexible(child: Text(next == null ? 'নামাজের সময়সূচি খুলুন' : next[2] + next[0], maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(color: FatihaColors.paleGold, fontSize: 13, fontWeight: FontWeight.w900))),
            if (next != null) ...[const SizedBox(width: 7), Text(next[1], style: const TextStyle(color: Colors.white, fontSize: 14, fontWeight: FontWeight.w900))],
          ]),
        ])),
      ]),
    );
  }
'''
ps, n = re.subn(r'  @override\n  Widget build\(BuildContext context\) \{.*?\n  \}\n\}', lambda _: new_build + '\n}', ps, count=1, flags=re.S)
if n != 1:
    raise SystemExit('HomeDateTimePanel replacement failed')
panel.write_text(ps, encoding='utf-8')

pubspec = root / 'pubspec.yaml'
p = pubspec.read_text(encoding='utf-8')
if '    - assets/fatiha_launcher.jpg' not in p:
    p = p.replace('  assets:\n    - assets/images/kaaba.webp', '  assets:\n    - assets/images/kaaba.webp\n    - assets/fatiha_launcher.jpg')
pubspec.write_text(p, encoding='utf-8')
print('Applied reference-led FATIHA home layout, four-column gold tiles, branded header, prayer card and emerald-gold navigation.')
