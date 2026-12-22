from pathlib import Path

root = Path("source/fatiha_android")
screen = root / "lib/features/ramadan/presentation/ramadan_home_screen.dart"
screen.parent.mkdir(parents=True, exist_ok=True)
screen.write_text(r"""
import 'package:flutter/material.dart';
import '../../../theme/app_theme.dart';

class RamadanHomeScreen extends StatefulWidget {
  const RamadanHomeScreen({super.key});

  @override
  State<RamadanHomeScreen> createState() => _RamadanHomeScreenState();
}

class _RamadanHomeScreenState extends State<RamadanHomeScreen> {
  static const List<String> _districts = [
    'ঢাকা','গাজীপুর','নারায়ণগঞ্জ','নরসিংদী','মানিকগঞ্জ','মুন্সীগঞ্জ','মাদারীপুর','শরীয়তপুর','গোপালগঞ্জ','ফরিদপুর','রাজবাড়ী','টাঙ্গাইল','কিশোরগঞ্জ',
    'চট্টগ্রাম','কক্সবাজার','কুমিল্লা','ব্রাহ্মণবাড়িয়া','চাঁদপুর','ফেনী','নোয়াখালী','লক্ষ্মীপুর','রাঙামাটি','খাগড়াছড়ি','বান্দরবান',
    'রাজশাহী','নাটোর','নওগাঁ','চাঁপাইনবাবগঞ্জ','পাবনা','সিরাজগঞ্জ','বগুড়া','জয়পুরহাট',
    'খুলনা','বাগেরহাট','সাতক্ষীরা','যশোর','নড়াইল','মাগুরা','ঝিনাইদহ','কুষ্টিয়া','চুয়াডাঙ্গা','মেহেরপুর',
    'বরিশাল','পটুয়াখালী','ভোলা','বরগুনা','ঝালকাঠি','পিরোজপুর',
    'সিলেট','মৌলভীবাজার','হবিগঞ্জ','সুনামগঞ্জ',
    'রংপুর','দিনাজপুর','কুড়িগ্রাম','গাইবান্ধা','লালমনিরহাট','নীলফামারী','পঞ্চগড়','ঠাকুরগাঁও',
    'ময়মনসিংহ','জামালপুর','শেরপুর','নেত্রকোনা',
  ];

  String _district = 'ঢাকা';

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('রমজান'), centerTitle: true),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(22),
              gradient: const LinearGradient(
                colors: [FatihaColors.emerald, FatihaColors.forest],
                begin: Alignment.topLeft, end: Alignment.bottomRight,
              ),
            ),
            child: const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('شَهْرُ رَمَضَانَ', style: TextStyle(color: FatihaColors.gold, fontSize: 25, fontWeight: FontWeight.bold)),
                SizedBox(height: 8),
                Text('রমজান — রহমত, মাগফিরাত ও নাজাতের মাস', style: TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.w600)),
                SizedBox(height: 6),
                Text('সেহরি ও ইফতারের সময়সূচি বাংলাদেশ ইসলামিক ফাউন্ডেশনের প্রকাশিত তথ্য অনুযায়ী দেখানো হবে।', style: TextStyle(color: Colors.white70, height: 1.45)),
              ],
            ),
          ),
          const SizedBox(height: 18),
          Text('আপনার জেলা নির্বাচন করুন', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
          const SizedBox(height: 8),
          DropdownButtonFormField<String>(
            value: _district,
            isExpanded: true,
            decoration: InputDecoration(
              prefixIcon: const Icon(Icons.location_on_outlined),
              filled: true,
              fillColor: FatihaColors.white,
              border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
            ),
            items: _districts.map((d) => DropdownMenuItem(value: d, child: Text(d))).toList(),
            onChanged: (value) { if (value != null) setState(() => _district = value); },
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(child: _timeCard('সেহরির শেষ সময়', '--:--', Icons.nightlight_round)),
              const SizedBox(width: 12),
              Expanded(child: _timeCard('ইফতারের সময়', '--:--', Icons.wb_sunny_outlined)),
            ],
          ),
          const SizedBox(height: 18),
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: FatihaColors.mist,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: FatihaColors.gold.withValues(alpha: 0.7)),
            ),
            child: Column(
              children: [
                const Icon(Icons.event_note_outlined, color: FatihaColors.forest, size: 34),
                SizedBox(height: 9),
                Text('জেলাভিত্তিক সময়সূচির অবস্থা', style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold, color: FatihaColors.ink)),
                SizedBox(height: 7),
                Text(
                  '$_district জেলার জন্য বাংলাদেশ ইসলামিক ফাউন্ডেশনের ইসলামিক ফাউন্ডেশনের ২০২৭ সালের PDF পাওয়া গেছে। আপনার জেলার ৩০ দিনের তথ্য যাচাই ও অ্যাপে যুক্ত করার কাজ চলছে।',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: FatihaColors.muted, height: 1.5),
                ),
                SizedBox(height: 8),
                Text('অনুমানভিত্তিক কোনো সেহরি বা ইফতারের সময় দেখানো হচ্ছে না।', textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.forest, fontWeight: FontWeight.w600, fontSize: 12)),
              ],
            ),
          ),
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: const [
                Text('স্মরণিকা', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                SizedBox(height: 8),
                Text('• সেহরির অ্যালার্ম: প্রকাশিত সেহরির শেষ সময়ের ৫ মিনিট আগে।'),
                SizedBox(height: 5),
                Text('• ইফতারের অ্যালার্ম: প্রকাশিত ইফতারের সময়।'),
                SizedBox(height: 5),
                Text('• সময়সূচি যুক্ত হওয়ার পর অ্যালার্ম চালু করার সুবিধা আসবে।'),
              ]),
            ),
          ),
          const SizedBox(height: 10),
          Text('সময়-তথ্যের কর্তৃপক্ষ: ইসলামিক ফাউন্ডেশন বাংলাদেশ', textAlign: TextAlign.center, style: Theme.of(context).textTheme.bodySmall?.copyWith(color: FatihaColors.muted)),
        ],
      ),
    );
  }

  Widget _timeCard(String label, String time, IconData icon) => Container(
    padding: const EdgeInsets.symmetric(vertical: 18, horizontal: 10),
    decoration: BoxDecoration(color: FatihaColors.white, borderRadius: BorderRadius.circular(17), border: Border.all(color: FatihaColors.mist)),
    child: Column(children: [
      Icon(icon, color: FatihaColors.forest, size: 25),
      const SizedBox(height: 8),
      Text(label, textAlign: TextAlign.center, style: const TextStyle(color: FatihaColors.muted, fontSize: 12)),
      const SizedBox(height: 5),
      Text(time, style: const TextStyle(color: FatihaColors.ink, fontSize: 23, fontWeight: FontWeight.bold)),
    ]),
  );
}
""".replace("'$_district জেলার", "'${_district} জেলার"), encoding="utf-8")

home = root / "lib/screens/home_screen.dart"
s = home.read_text(encoding="utf-8")
if "ramadan_home_screen.dart" not in s:
    s = s.replace("import 'home_datetime_panel.dart';", "import 'home_datetime_panel.dart';\nimport '../features/ramadan/presentation/ramadan_home_screen.dart';")
old = "_QuickTile(icon: Icons.access_time_filled, title: 'নামাজের\\nসময়', subtitle: 'সময় দেখুন', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PrayerTimesScreen()))),"
new = old + "\n              _QuickTile(icon: Icons.nightlight_round, title: 'রমজান', subtitle: 'সেহরি ও ইফতার', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const RamadanHomeScreen()))),"
if "RamadanHomeScreen()" not in s:
    if old not in s:
        raise SystemExit("Home quick-access prayer tile anchor not found; refusing unsafe UI patch.")
    s = s.replace(old, new, 1)
home.write_text(s, encoding="utf-8")
print("Installed Ramadan screen and home quick-access tile.")
