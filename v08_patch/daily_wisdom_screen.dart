import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../theme/app_theme.dart';

class DailyWisdomScreen extends StatefulWidget {
  const DailyWisdomScreen({super.key});
  @override
  State<DailyWisdomScreen> createState() => _DailyWisdomScreenState();
}

class _DailyWisdomScreenState extends State<DailyWisdomScreen> {
  static const _refs = <String>[
    '1:1','2:152','2:153','2:155','2:186','2:286','3:8','3:134','3:159','4:36',
    '5:8','13:28','14:7','16:90','17:23','17:24','20:114','23:1','25:63','29:69',
    '31:17','33:70','39:53','49:10','49:12','49:13','55:13','94:5','94:6','103:1'
  ];
  static const _sayings = <Map<String, String>>[
    {
      'name':'উমর ইবনুল খাত্তাব (রা.)',
      'text':'আমরা এমন এক সম্প্রদায়, যাদের আল্লাহ ইসলাম দ্বারা সম্মানিত করেছেন। তাই আমরা অন্য কিছুর মধ্যে সম্মান খুঁজলে আল্লাহ আমাদের অপমানিত করবেন।',
      'source':'আল-হাকিম, আল-মুস্তাদরাক, ১/১৩০ (প্রচলিত নম্বর: ২০৮–২০৯)',
      'grade':'উমর (রা.)-এর নামে বর্ণনাটি গ্রহণযোগ্য/সহিহ সনদে বর্ণিত বলে উল্লেখ আছে।'
    },
    {
      'name':'আলী ইবনু আবি তালিব (রা.)-এর নামে',
      'text':'মানুষ দুই প্রকার: হয় সে তোমার দ্বীনি ভাই, নয়তো সৃষ্টিগতভাবে তোমার মতোই মানুষ।',
      'source':'নাহজুল বালাগাহ, পত্র ৫৩',
      'grade':'নিসবত/সংকলন-সূত্র নিয়ে আলোচনা আছে; সহিহ হাদিস হিসেবে প্রমাণিত নয়। শিক্ষণীয় উক্তি হিসেবে সতর্ক লেবেলে রাখা হয়েছে।'
    }
  ];
  int _index = 0;
  int _sayingIndex = 0;
  bool _loading = true;
  String? _error;
  String? _arabic;
  String? _meaning;
  String? _reference;

  @override
  void initState() {
    super.initState();
    _loadSavedAndAyah();
  }

  Future<void> _loadSavedAndAyah() async {
    final prefs = await SharedPreferences.getInstance();
    final saved = prefs.getInt('fatiha_daily_wisdom_ayah_index_v1');
    final today = DateTime.now();
    final dayKey = today.year * 1000 + int.parse(DateFormatDay.dayOfYear(today).toString());
    final savedDay = prefs.getInt('fatiha_daily_wisdom_day_v1');
    final initial = savedDay == dayKey && saved != null ? saved : (dayKey % _refs.length);
    if (mounted) setState(() { _index = initial.clamp(0, _refs.length - 1).toInt(); });
    await _fetchAyah();
  }

  Future<void> _fetchAyah() async {
    setState(() { _loading = true; _error = null; });
    try {
      final ref = _refs[_index];
      final uri = Uri.parse('https://api.alquran.cloud/v1/ayah/$ref/editions/quran-uthmani,bn.bengali');
      final response = await http.get(uri).timeout(const Duration(seconds: 25));
      if (response.statusCode != 200) throw Exception('Ayah request failed');
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      final editions = body['data'] as List<dynamic>;
      if (editions.length < 2) throw Exception('Translation missing');
      final ar = editions[0] as Map<String, dynamic>;
      final bn = editions[1] as Map<String, dynamic>;
      if (!mounted) return;
      setState(() {
        _arabic = ar['text'] as String?;
        _meaning = bn['text'] as String?;
        _reference = 'সূরা ${(ar['surah'] as Map)['name']} • আয়াত ${ar['numberInSurah']}';
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() { _loading = false; _error = 'আয়াত লোড করা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'; });
    }
  }

  Future<void> _move(int delta) async {
    setState(() { _index = (_index + delta + _refs.length) % _refs.length; });
    final prefs = await SharedPreferences.getInstance();
    final now = DateTime.now();
    await prefs.setInt('fatiha_daily_wisdom_ayah_index_v1', _index);
    await prefs.setInt('fatiha_daily_wisdom_day_v1', now.year * 1000 + DateFormatDay.dayOfYear(now));
    await _fetchAyah();
  }

  @override
  Widget build(BuildContext context) {
    final saying = _sayings[_sayingIndex];
    return Scaffold(
      appBar: AppBar(title: const Text('আজকের শিক্ষা')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _sectionTitle('আজকের কুরআনের আয়াত', Icons.menu_book_rounded),
          Card(child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              if (_loading) const Padding(padding: EdgeInsets.all(20), child: Center(child: CircularProgressIndicator()))
              else if (_error != null) Column(children: [
                Text(_error!, textAlign: TextAlign.center),
                TextButton(onPressed: _fetchAyah, child: const Text('আবার চেষ্টা করুন')),
              ])
              else ...[
                Text(_arabic ?? '', textAlign: TextAlign.center, textDirection: TextDirection.rtl,
                  style: const TextStyle(fontSize: 27, height: 2, color: FatihaColors.emerald)),
                const SizedBox(height: 14),
                const Text('বাংলা অর্থ', style: TextStyle(fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
                const SizedBox(height: 6),
                Text(_meaning ?? '', style: const TextStyle(fontSize: 16, height: 1.8, color: FatihaColors.ink)),
                const SizedBox(height: 10),
                Text(_reference ?? '', textAlign: TextAlign.end, style: const TextStyle(fontSize: 12, color: FatihaColors.muted)),
                const SizedBox(height: 12),
                Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                  OutlinedButton.icon(onPressed: () => _move(-1), icon: const Icon(Icons.chevron_left), label: const Text('আগের আয়াত')),
                  OutlinedButton.icon(onPressed: () => _move(1), icon: const Icon(Icons.chevron_right), label: const Text('পরের আয়াত')),
                ]),
                const Text('সূত্র: Al Quran Cloud · Uthmani Arabic · Bengali translation', style: TextStyle(fontSize: 10, color: FatihaColors.muted)),
              ]
            ]),
          )),
          const SizedBox(height: 18),
          _sectionTitle('একজন সাহাবির শিক্ষণীয় কথা', Icons.workspace_premium_outlined),
          Card(child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Text(saying['name']!, style: const TextStyle(fontWeight: FontWeight.w800, color: FatihaColors.emerald, fontSize: 16)),
              const SizedBox(height: 12),
              Text(saying['text']!, style: const TextStyle(fontSize: 16, height: 1.8, color: FatihaColors.ink)),
              const SizedBox(height: 12),
              const Divider(),
              const Text('উৎস', style: TextStyle(fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
              const SizedBox(height: 4),
              Text(saying['source']!, style: const TextStyle(fontSize: 12, height: 1.5)),
              const SizedBox(height: 8),
              const Text('বর্ণনার অবস্থা', style: TextStyle(fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
              const SizedBox(height: 4),
              Text(saying['grade']!, style: const TextStyle(fontSize: 12, height: 1.6, color: FatihaColors.muted)),
              const SizedBox(height: 12),
              OutlinedButton.icon(
                onPressed: () => setState(() => _sayingIndex = (_sayingIndex + 1) % _sayings.length),
                icon: const Icon(Icons.swap_horiz),
                label: const Text('অন্য সাহাবির উক্তি দেখুন'),
              ),
            ]),
          )),
          const SizedBox(height: 12),
          const Text('নোট: সাহাবিদের নামে প্রচলিত সব উক্তি নির্ভরযোগ্য নয়। তাই প্রতিটি উক্তির উৎস ও নিসবতের অবস্থা আলাদাভাবে যাচাই করে দেখানো হবে।',
            style: TextStyle(fontSize: 11, height: 1.6, color: FatihaColors.muted)),
        ],
      ),
    );
  }

  Widget _sectionTitle(String title, IconData icon) => Padding(
    padding: const EdgeInsets.only(bottom: 8),
    child: Row(children: [
      Icon(icon, color: FatihaColors.gold),
      const SizedBox(width: 8),
      Text(title, style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w900, color: FatihaColors.deepEmerald)),
    ]),
  );
}

abstract final class DateFormatDay {
  static int dayOfYear(DateTime date) => date.difference(DateTime(date.year, 1, 1)).inDays + 1;
}
