import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../theme/app_theme.dart';
import 'prayer_times_screen.dart';

class HomeDateTimePanel extends StatefulWidget {
  const HomeDateTimePanel({super.key});

  @override
  State<HomeDateTimePanel> createState() => _HomeDateTimePanelState();
}

class _HomeDateTimePanelState extends State<HomeDateTimePanel> {
  Timer? _timer;
  DateTime _now = DateTime.now();
  Map<String, String> _times = {};
  String _hijriArabic = 'التاريخ الهجري جارٍ التحميل';
  String _hijriBangla = 'হিজরি তারিখ লোড হচ্ছে…';
  String _hijriWeekday = '';
  String _loadedDate = '';

  static const _enDays = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
  static const _bnDays = ['সোমবার','মঙ্গলবার','বুধবার','বৃহস্পতিবার','শুক্রবার','শনিবার','রবিবার'];
  static const _arDays = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد'];
  static const _bnMonths = ['বৈশাখ','জ্যৈষ্ঠ','আষাঢ়','শ্রাবণ','ভাদ্র','আশ্বিন','কার্তিক','অগ্রহায়ণ','পৌষ','মাঘ','ফাল্গুন','চৈত্র'];
  static const _hijriMonths = ['মুহাররম','সফর','রবিউল আউয়াল','রবিউস সানি','জমাদিউল আউয়াল','জমাদিউস সানি','রজব','শাবান','রমজান','শাওয়াল','জিলকদ','জিলহজ'];
  static const _prayerNames = {'Fajr':'ফজর','Dhuhr':'যোহর','Asr':'আসর','Maghrib':'মাগরিব','Isha':'ইশা'};

  @override
  void initState() {
    super.initState();
    _readPrayerTimes();
    _readHijriDate();
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (!mounted) return;
      final now = DateTime.now();
      setState(() => _now = now);
      if (now.second == 0) _readPrayerTimes();
      final key = _dateKey(now);
      if (key != _loadedDate) _readHijriDate();
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  String _dateKey(DateTime d) => d.year.toString() + '-' + d.month.toString() + '-' + d.day.toString();

  Future<void> _readPrayerTimes() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString('v08_prayer_cache');
      if (raw == null) return;
      final data = jsonDecode(raw) as Map<String, dynamic>;
      final values = Map<String, String>.from(data['times'] as Map? ?? {});
      if (mounted && values.isNotEmpty) setState(() => _times = values);
    } catch (_) {}
  }

  Future<void> _readHijriDate() async {
    final now = DateTime.now();
    final key = _dateKey(now);
    if (_loadedDate == key) return;
    _loadedDate = key;
    try {
      final date = now.day.toString().padLeft(2, '0') + '-' +
          now.month.toString().padLeft(2, '0') + '-' + now.year.toString();
      final uri = Uri.https('api.aladhan.com', '/v1/gToH', {'date': date});
      final response = await http.get(uri).timeout(const Duration(seconds: 12));
      if (response.statusCode != 200) throw Exception('Unavailable');
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      final hijri = (body['data'] as Map<String, dynamic>)['hijri'] as Map<String, dynamic>;
      final day = hijri['day'].toString();
      final month = hijri['month'] as Map<String, dynamic>;
      final year = hijri['year'].toString();
      final monthNo = int.tryParse(month['number'].toString()) ?? 1;
      final monthBn = _hijriMonths[(monthNo - 1).clamp(0, 11)];
      final weekday = hijri['weekday'] as Map<String, dynamic>?;
      if (!mounted) return;
      setState(() {
        _hijriArabic = _arabicDigits(day) + ' ' + (month['ar']?.toString() ?? '') + ' ' + _arabicDigits(year) + ' هـ';
        _hijriBangla = _bnDigits(day) + ' ' + monthBn + ' ' + _bnDigits(year) + ' হিজরি';
        _hijriWeekday = weekday?['ar']?.toString() ?? '';
      });
    } catch (_) {
      if (mounted) setState(() {
        _hijriArabic = 'التاريخ الهجري غير متاح';
        _hijriBangla = 'হিজরি তারিখ পাওয়া যায়নি';
      });
    }
  }

  String _bnDigits(String s) {
    const a = '0123456789', b = '০১২৩৪৫৬৭৮৯';
    return s.split('').map((c) { final i = a.indexOf(c); return i < 0 ? c : b[i]; }).join();
  }

  String _arabicDigits(String s) {
    const a = '0123456789', b = '٠١٢٣٤٥٦٧٨٩';
    return s.split('').map((c) { final i = a.indexOf(c); return i < 0 ? c : b[i]; }).join();
  }

  bool _leap(int y) => (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;

  String _banglaDate(DateTime date) {
    final newYear = DateTime(date.year, 4, 14);
    final beforeNewYear = date.isBefore(newYear);
    final start = beforeNewYear ? DateTime(date.year - 1, 4, 14) : newYear;
    final year = date.year - (beforeNewYear ? 594 : 593);
    final leapYear = beforeNewYear ? date.year : date.year + 1;
    final lengths = [31,31,31,31,31,31,30,30,30,30,30,_leap(leapYear) ? 30 : 29];
    var remaining = date.difference(start).inDays;
    var index = 0;
    while (index < lengths.length - 1 && remaining >= lengths[index]) {
      remaining -= lengths[index];
      index++;
    }
    return _bnDigits((remaining + 1).toString()) + ' ' + _bnMonths[index] + ' ' + _bnDigits(year.toString());
  }

  String _englishDate(DateTime d) {
    const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    return _enDays[d.weekday - 1] + ', ' + d.day.toString() + ' ' + months[d.month - 1] + ' ' + d.year.toString();
  }

  String _clock(DateTime d, bool bangla) {
    final h = d.hour % 12 == 0 ? 12 : d.hour % 12;
    final m = d.minute.toString().padLeft(2, '0');
    final s = d.second.toString().padLeft(2, '0');
    if (bangla) return _bnDigits(h.toString()) + ':' + _bnDigits(m) + ':' + _bnDigits(s) + (d.hour < 12 ? ' সকাল' : ' রাত');
    return h.toString().padLeft(2, '0') + ':' + m + ':' + s + (d.hour < 12 ? ' AM' : ' PM');
  }

  List<String>? _nextPrayer() {
    const keys = ['Fajr','Dhuhr','Asr','Maghrib','Isha'];
    final nowMinutes = _now.hour * 60 + _now.minute;
    for (final key in keys) {
      final raw = _times[key];
      if (raw == null) continue;
      final match = RegExp(r'^(\d{1,2}):(\d{2})').firstMatch(raw);
      if (match == null) continue;
      final mins = int.parse(match.group(1)!) * 60 + int.parse(match.group(2)!);
      if (mins >= nowMinutes) return [_prayerNames[key]!, _time12(mins), ''];
    }
    final fajr = _times['Fajr'];
    if (fajr != null) {
      final match = RegExp(r'^(\d{1,2}):(\d{2})').firstMatch(fajr);
      if (match != null) {
        final mins = int.parse(match.group(1)!) * 60 + int.parse(match.group(2)!);
        return ['ফজর', _time12(mins), 'আগামীকাল '];
      }
    }
    return null;
  }

  String _time12(int mins) {
    final h = mins ~/ 60;
    final m = mins % 60;
    return (h % 12 == 0 ? 12 : h % 12).toString() + ':' + m.toString().padLeft(2, '0') + (h < 12 ? ' AM' : ' PM');
  }

  @override
  Widget build(BuildContext context) {
    final next = _nextPrayer();
    final weekdayBn = _bnDays[_now.weekday - 1];
    final weekdayEn = _enDays[_now.weekday - 1];
    final weekdayAr = _hijriWeekday.isEmpty ? _arDays[_now.weekday - 1] : _hijriWeekday;
    return Card(
      margin: EdgeInsets.zero,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      child: InkWell(
        onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PrayerTimesScreen())),
        child: Container(
          width: double.infinity,
          padding: const EdgeInsets.all(16),
          decoration: const BoxDecoration(
            gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight,
              colors: [FatihaColors.emerald, FatihaColors.forest]),
          ),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              const Icon(Icons.access_time_rounded, color: Colors.white70, size: 20),
              const SizedBox(width: 8),
              Text(_clock(_now, false), style: const TextStyle(color: Colors.white, fontSize: 25, fontWeight: FontWeight.bold)),
              const Spacer(),
              const Icon(Icons.arrow_forward_ios, color: Colors.white70, size: 14),
            ]),
            const SizedBox(height: 3),
            Text(_clock(_now, true), style: const TextStyle(color: Colors.white70, fontSize: 13)),
            const Divider(color: Colors.white30, height: 20),
            Text(weekdayBn + ' • ' + _banglaDate(_now), style: const TextStyle(color: Colors.white, fontSize: 14, fontWeight: FontWeight.w600)),
            const SizedBox(height: 4),
            Text(_englishDate(_now), style: const TextStyle(color: Colors.white70, fontSize: 12)),
            const SizedBox(height: 4),
            Text(weekdayAr + ' • ' + _hijriArabic, textDirection: TextDirection.rtl,
              style: const TextStyle(color: Colors.white, fontSize: 14, fontWeight: FontWeight.w600)),
            Text(_hijriBangla, style: const TextStyle(color: Colors.white70, fontSize: 12)),
            const Divider(color: Colors.white30, height: 20),
            Row(children: [
              const Icon(Icons.mosque_outlined, color: Colors.white, size: 20),
              const SizedBox(width: 8),
              const Text('পরবর্তী নামাজ', style: TextStyle(color: Colors.white70, fontSize: 12)),
              const Spacer(),
              if (next != null) ...[
                Text(next[2] + next[0], style: const TextStyle(color: Colors.white, fontSize: 15, fontWeight: FontWeight.bold)),
                const SizedBox(width: 7),
                Text(next[1], style: const TextStyle(color: Colors.white, fontSize: 15, fontWeight: FontWeight.bold)),
              ] else
                const Text('নামাজের সময়সূচি খুলুন', style: TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w600)),
            ]),
          ]),
        ),
      ),
    );
  }
}
