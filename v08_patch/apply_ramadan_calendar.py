from pathlib import Path

root = Path("source/fatiha_android")
feature = root / "lib/features/ramadan"
(feature / "data/models").mkdir(parents=True, exist_ok=True)
(feature / "data/repositories").mkdir(parents=True, exist_ok=True)
(feature / "presentation").mkdir(parents=True, exist_ok=True)

(feature / "data/models/ramadan_day.dart").write_text("""
class RamadanDay {
  const RamadanDay({
    required this.day,
    required this.date,
    required this.sehriEnd,
    required this.iftar,
    this.sourcePage,
  });

  final int day;
  final DateTime date;
  final String sehriEnd;
  final String iftar;
  final int? sourcePage;
}
""".lstrip(), encoding="utf-8")

(feature / "data/models/ramadan_timetable.dart").write_text("""
import 'ramadan_day.dart';

class RamadanTimetable {
  const RamadanTimetable({
    required this.hijriYear,
    required this.gregorianYear,
    required this.districtName,
    required this.verified,
    required this.sourceTitle,
    required this.days,
  });

  final int hijriYear;
  final int gregorianYear;
  final String districtName;
  final bool verified;
  final String sourceTitle;
  final List<RamadanDay> days;

  bool get isReady => verified && days.isNotEmpty;
}
""".lstrip(), encoding="utf-8")

(feature / "data/repositories/ramadan_timetable_repository.dart").write_text("""
import '../models/ramadan_timetable.dart';

/// No timetable is returned until an official Foundation source is reviewed
/// and imported. Never substitute calculated or third-party times here.
class RamadanTimetableRepository {
  const RamadanTimetableRepository();

  Future<RamadanTimetable?> getVerifiedTimetable(String districtName) async {
    // Official 1448 AH / 2027 data has not yet been verified for this build.
    return null;
  }
}
""".lstrip(), encoding="utf-8")

(feature / "presentation/ramadan_calendar_screen.dart").write_text("""
import 'package:flutter/material.dart';
import '../data/repositories/ramadan_timetable_repository.dart';
import '../data/models/ramadan_timetable.dart';

class RamadanCalendarScreen extends StatefulWidget {
  const RamadanCalendarScreen({super.key, required this.districtName});

  final String districtName;

  @override
  State<RamadanCalendarScreen> createState() => _RamadanCalendarScreenState();
}

class _RamadanCalendarScreenState extends State<RamadanCalendarScreen> {
  final _repository = const RamadanTimetableRepository();
  late Future<RamadanTimetable?> _timetable;

  @override
  void initState() {
    super.initState();
    _timetable = _repository.getVerifiedTimetable(widget.districtName);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('৩০ দিনের রমজান ক্যালেন্ডার')),
      body: FutureBuilder<RamadanTimetable?>(
        future: _timetable,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          final timetable = snapshot.data;
          if (timetable == null || !timetable.isReady) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.calendar_month_outlined, size: 52),
                    const SizedBox(height: 14),
                    const Text(
                      'সরকারি সময়সূচি এখনো যুক্ত হয়নি',
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      '${widget.districtName} জেলার ১৪৪৮ হিজরি / ২০২৭ সালের ইসলামিক ফাউন্ডেশনের যাচাইকৃত সময়সূচি প্রকাশ ও যাচাই হলে এখানে ৩০ দিনের তালিকা দেখা যাবে।',
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 10),
                    const Text(
                      'অনুমানভিত্তিক সময় দেখানো হচ্ছে না।',
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            );
          }
          return ListView.builder(
            itemCount: timetable.days.length,
            itemBuilder: (context, index) {
              final day = timetable.days[index];
              return ListTile(
                title: Text('রমজান ${day.day}'),
                subtitle: Text('${day.date.day}/${day.date.month}/${day.date.year}  •  ফজর ${day.fajrAdhan ?? '--:--'}'),
                trailing: Text('সেহরি ${day.sehriEnd}  •  ইফতার ${day.iftar}'),
              );
            },
          );
        },
      ),
    );
  }
}
""".lstrip(), encoding="utf-8")

home = feature / "presentation/ramadan_home_screen.dart"
s = home.read_text(encoding="utf-8")
if "ramadan_calendar_screen.dart" not in s:
    s = s.replace(
        "import 'package:flutter/material.dart';",
        "import 'package:flutter/material.dart';\nimport 'ramadan_calendar_screen.dart';",
        1,
    )
anchor = "          const SizedBox(height: 16),\n          Row("
button = """          OutlinedButton.icon(
            icon: const Icon(Icons.calendar_month_outlined),
            label: const Text('৩০ দিনের রমজান ক্যালেন্ডার'),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute(
                builder: (_) => RamadanCalendarScreen(districtName: _district),
              ),
            ),
          ),
          const SizedBox(height: 16),
          Row("""
if "RamadanCalendarScreen(districtName:" not in s:
    if anchor not in s:
        raise SystemExit("Ramadan home insertion point not found; refusing unsafe patch.")
    s = s.replace(anchor, button, 1)
home.write_text(s, encoding="utf-8")
print("Added Ramadan calendar screen, verified-data repository boundary, and home navigation.")
