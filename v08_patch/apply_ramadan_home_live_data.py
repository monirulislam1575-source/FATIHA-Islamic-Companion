from pathlib import Path
root = Path("source/fatiha_android")
p = root / "lib/features/ramadan/presentation/ramadan_home_screen.dart"
s = p.read_text(encoding="utf-8")
imports = """import 'package:shared_preferences/shared_preferences.dart';
import '../data/models/ramadan_timetable.dart';
import '../data/repositories/ramadan_timetable_repository.dart';
import '../domain/services/ramadan_reminder_scheduler.dart';
"""
if "shared_preferences/shared_preferences.dart" not in s:
    s = s.replace("import 'package:flutter/material.dart';\n", "import 'package:flutter/material.dart';\n" + imports, 1)
anchor = "  String _district = 'ঢাকা';\n"
patch = """  String _district = 'ঢাকা';
  final _repository = const RamadanTimetableRepository();
  RamadanTimetable? _timetable;
  bool _loadingTimetable = true;
  final _reminderScheduler = RamadanReminderScheduler();

  @override
  void initState() { super.initState(); _loadDistrictAndTimetable(); }

  Future<void> _loadDistrictAndTimetable() async {
    final prefs = await SharedPreferences.getInstance();
    final saved = prefs.getString('fatiha_ramadan_selected_district');
    final selected = _districts.contains(saved) ? saved! : _district;
    final data = await _repository.getVerifiedTimetable(selected);
    try {
      if (data?.isReady == true) {
        await _reminderScheduler.schedule(
          timetable: data!,
          sehriEnabled: prefs.getBool('fatiha_ramadan_sehri_${selected}') ?? false,
          iftarEnabled: prefs.getBool('fatiha_ramadan_iftar_${selected}') ?? false,
        );
      } else {
        await _reminderScheduler.cancelAll();
      }
    } catch (e) {
      debugPrint('Ramadan alarms could not be restored: $e');
    }
    if (!mounted) return;
    setState(() { _district = selected; _timetable = data; _loadingTimetable = false; });
  }

  Future<void> _selectDistrict(String value) async {
    await _reminderScheduler.cancelAll();
    setState(() { _district = value; _timetable = null; _loadingTimetable = true; });
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('fatiha_ramadan_selected_district', value);
    final data = await _repository.getVerifiedTimetable(value);
    try {
      if (data?.isReady == true) {
        await _reminderScheduler.schedule(
          timetable: data!,
          sehriEnabled: prefs.getBool('fatiha_ramadan_sehri_${value}') ?? false,
          iftarEnabled: prefs.getBool('fatiha_ramadan_iftar_${value}') ?? false,
        );
      }
    } catch (e) {
      debugPrint('Ramadan district alarm update failed: $e');
    }
    if (!mounted) return;
    setState(() { _timetable = data; _loadingTimetable = false; });
  }

  dynamic _todayRow() {
    final data = _timetable;
    if (data == null) return null;
    final now = DateTime.now();
    for (final day in data.days) {
      if (day.date.year == now.year && day.date.month == now.month && day.date.day == now.day) return day;
    }
    return null;
  }
"""
if "Future<void> _loadDistrictAndTimetable()" not in s:
    if anchor not in s: raise SystemExit("District state anchor missing")
    s = s.replace(anchor, patch, 1)
s = s.replace("onChanged: (value) { if (value != null) setState(() => _district = value); },",
              "onChanged: (value) { if (value != null) _selectDistrict(value); },", 1)
s = s.replace("_timeCard('সেহরির শেষ সময়', '--:--', Icons.nightlight_round)",
              "_timeCard('সেহরির শেষ সময়', _todayRow()?.sehriEnd ?? '--:--', Icons.nightlight_round)", 1)
s = s.replace("_timeCard('ইফতারের সময়', '--:--', Icons.wb_sunny_outlined)",
              "_timeCard('ইফতারের সময়', _todayRow()?.iftar ?? '--:--', Icons.wb_sunny_outlined)", 1)
import re
status_expr = "_loadingTimetable ? 'যাচাইকৃত সময়সূচি লোড হচ্ছে...' : (_timetable != null ? '${_district} জেলার যাচাইকৃত ৩০ দিনের সময়সূচি যুক্ত আছে।' : '${_district} জেলার সময়সূচি এখনো যাচাই করে যুক্ত করা হয়নি.')"
s, replaced = re.subn(r"'[^'\n]*জেলার জন্য[^'\n]*',", status_expr + ",", s, count=1)
if not replaced:
    old_status = "'ঢাকা জেলার ৩০ দিনের সময়সূচি মূল PDF-এর সঙ্গে মিলিয়ে যাচাই করা হয়েছে। অন্য ৬৩ জেলার তথ্য যাচাই চলছে.'"
    s = s.replace(old_status, status_expr, 1)
if "_todayRow()?.sehriEnd" not in s or "_selectDistrict(value)" not in s:
    raise SystemExit("Live timetable patch verification failed")
p.write_text(s, encoding="utf-8")
print("Connected Ramadan home to reviewed daily times and saved district selection.")
