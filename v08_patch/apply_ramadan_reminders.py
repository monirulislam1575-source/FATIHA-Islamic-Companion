from pathlib import Path

root = Path("source/fatiha_android")
feature = root / "lib/features/ramadan"
service = feature / "domain/services/ramadan_reminder_scheduler.dart"
service.parent.mkdir(parents=True, exist_ok=True)
service.write_text(r"""import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:timezone/data/latest.dart' as tzdata;
import 'package:timezone/timezone.dart' as tz;
import '../../data/models/ramadan_timetable.dart';

/// Uses its own notification IDs; never touches daily prayer alarms.
class RamadanReminderScheduler {
  final FlutterLocalNotificationsPlugin _plugin = FlutterLocalNotificationsPlugin();
  bool _ready = false;
  static const int _sehriBase = 44100;
  static const int _iftarBase = 44200;

  Future<void> initialize() async {
    if (_ready) return;
    tzdata.initializeTimeZones();
    tz.setLocalLocation(tz.getLocation('Asia/Dhaka'));
    await _plugin.initialize(const InitializationSettings(
      android: AndroidInitializationSettings('@mipmap/ic_launcher'),
    ));
    _ready = true;
  }

  Future<bool> requestPermissions() async {
    await initialize();
    final android = _plugin.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    final notifications = await android?.requestNotificationsPermission();
    if (notifications == false) return false;
    final exact = await android?.requestExactAlarmsPermission();
    return exact ?? true;
  }

  /// Cancels only Ramadan reminder IDs, leaving daily prayer alarms untouched.
  Future<void> cancelAll() async {
    await initialize();
    for (var day = 1; day <= 30; day++) {
      await _plugin.cancel(_sehriBase + day);
      await _plugin.cancel(_iftarBase + day);
    }
  }

  Future<void> schedule({
    required RamadanTimetable timetable,
    required bool sehriEnabled,
    required bool iftarEnabled,
  }) async {
    await initialize();
    for (var day = 1; day <= 30; day++) {
      await _plugin.cancel(_sehriBase + day);
      await _plugin.cancel(_iftarBase + day);
    }
    if (!timetable.isReady) return;
    const sehriDetails = NotificationDetails(android: AndroidNotificationDetails(
      'fatiha_ramadan_sehri', 'রমজান — সেহরির সতর্কবার্তা',
      channelDescription: 'সেহরির শেষ সময়ের পাঁচ মিনিট আগে সতর্কবার্তা',
      importance: Importance.max, priority: Priority.high, playSound: true,
    ));
    const iftarDetails = NotificationDetails(android: AndroidNotificationDetails(
      'fatiha_ramadan_iftar', 'রমজান — ইফতারের নোটিফিকেশন',
      channelDescription: 'প্রকাশিত ইফতারের সময়ে নোটিফিকেশন',
      importance: Importance.max, priority: Priority.high, playSound: true,
    ));
    final now = tz.TZDateTime.now(tz.local);
    for (final day in timetable.days) {
      if (day.day < 1 || day.day > 30) continue;
      final sehri = _at(day.date, day.sehriEnd)?.subtract(const Duration(minutes: 5));
      if (sehriEnabled && sehri != null && sehri.isAfter(now)) {
        await _plugin.zonedSchedule(
          _sehriBase + day.day, 'সেহরির সময় শেষ হতে আর ৫ মিনিট',
          '${timetable.districtName} জেলার প্রকাশিত সময় অনুযায়ী সেহরি শেষ হওয়ার ৫ মিনিট বাকি।',
          sehri, sehriDetails,
          androidScheduleMode: AndroidScheduleMode.exactAllowWhileIdle,
        );
      }
      final iftar = _at(day.date, day.iftar);
      if (iftarEnabled && iftar != null && iftar.isAfter(now)) {
        await _plugin.zonedSchedule(
          _iftarBase + day.day, 'ইফতারের সময় হয়েছে',
          '${timetable.districtName} জেলার প্রকাশিত সময় অনুযায়ী ইফতার করুন।',
          iftar, iftarDetails,
          androidScheduleMode: AndroidScheduleMode.exactAllowWhileIdle,
        );
      }
    }
  }

  tz.TZDateTime? _at(DateTime date, String raw) {
    final p = raw.split(':');
    if (p.length != 2) return null;
    final h = int.tryParse(p[0]), m = int.tryParse(p[1]);
    if (h == null || m == null || h < 0 || h > 23 || m < 0 || m > 59) return null;
    return tz.TZDateTime(tz.local, date.year, date.month, date.day, h, m);
  }
}
""", encoding="utf-8")

screen = feature / "presentation/ramadan_reminder_settings_screen.dart"
screen.write_text(r"""import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../data/models/ramadan_timetable.dart';
import '../data/repositories/ramadan_timetable_repository.dart';
import '../domain/services/ramadan_reminder_scheduler.dart';

class RamadanReminderSettingsScreen extends StatefulWidget {
  const RamadanReminderSettingsScreen({super.key, required this.districtName});
  final String districtName;
  @override
  State<RamadanReminderSettingsScreen> createState() => _RamadanReminderSettingsScreenState();
}

class _RamadanReminderSettingsScreenState extends State<RamadanReminderSettingsScreen> {
  final _repository = const RamadanTimetableRepository();
  final _scheduler = RamadanReminderScheduler();
  RamadanTimetable? _timetable;
  bool _sehri = false, _iftar = false, _loading = true, _busy = false;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    try {
      await _scheduler.initialize();
      final prefs = await SharedPreferences.getInstance();
      final data = await _repository.getVerifiedTimetable(widget.districtName);
      if (!mounted) return;
      setState(() {
        _timetable = data;
        _sehri = prefs.getBool('fatiha_ramadan_sehri_${widget.districtName}') ?? false;
        _iftar = prefs.getBool('fatiha_ramadan_iftar_${widget.districtName}') ?? false;
        _loading = false;
      });
      if (data?.isReady == true) {
        await _scheduler.schedule(timetable: data!, sehriEnabled: _sehri, iftarEnabled: _iftar);
      }
    } catch (e) {
      if (mounted) setState(() => _loading = false);
      debugPrint('Ramadan reminder setup: $e');
    }
  }

  Future<void> _change(bool isSehri, bool value) async {
    final data = _timetable;
    if (data == null || !data.isReady || _busy) return;
    setState(() => _busy = true);
    try {
      if (value && !await _scheduler.requestPermissions()) {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('নোটিফিকেশন ও নির্দিষ্ট অ্যালার্মের অনুমতি চালু করুন।')),
        );
        return;
      }
      final s = isSehri ? value : _sehri;
      final i = isSehri ? _iftar : value;
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool('fatiha_ramadan_sehri_${widget.districtName}', s);
      await prefs.setBool('fatiha_ramadan_iftar_${widget.districtName}', i);
      await _scheduler.schedule(timetable: data, sehriEnabled: s, iftarEnabled: i);
      if (mounted) setState(() { _sehri = s; _iftar = i; });
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('অ্যালার্ম সেট করা যায়নি: $e')));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ready = _timetable?.isReady == true;
    return Scaffold(
      appBar: AppBar(title: const Text('রমজান অ্যালার্ম')),
      body: _loading ? const Center(child: CircularProgressIndicator()) : ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('নির্বাচিত জেলা: ${widget.districtName}', style: const TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              Text(ready ? 'যাচাইকৃত সময়সূচি: ${_timetable!.sourceTitle}' :
                'এই জেলার ১৪৪৮ হিজরি / ২০২৭ সালের ইসলামিক ফাউন্ডেশনের যাচাইকৃত সময়সূচি এখনো অ্যাপে যুক্ত হয়নি।'),
            ],
          ))),
          SwitchListTile(
            value: _sehri, onChanged: ready && !_busy ? (v) => _change(true, v) : null,
            title: const Text('সেহরির ৫ মিনিট আগে অ্যালার্ম'),
            subtitle: const Text('প্রকাশিত সেহরির শেষ সময়ের ৫ মিনিট আগে।'),
          ),
          SwitchListTile(
            value: _iftar, onChanged: ready && !_busy ? (v) => _change(false, v) : null,
            title: const Text('ইফতারের সময় নোটিফিকেশন'),
            subtitle: const Text('প্রকাশিত ইফতারের সময়ে।'),
          ),
          if (!ready) const Padding(
            padding: EdgeInsets.all(12),
            child: Text('সরকারি সময়সূচি যাচাই ও যুক্ত হওয়ার পর অ্যালার্ম চালু করা যাবে। অনুমানভিত্তিক সময় দিয়ে অ্যালার্ম সেট করা হবে না.', textAlign: TextAlign.center),
          ),
          if (_busy) const LinearProgressIndicator(),
        ],
      ),
    );
  }
}
""", encoding="utf-8")

home = feature / "presentation/ramadan_home_screen.dart"
s = home.read_text(encoding="utf-8")
if "ramadan_reminder_settings_screen.dart" not in s:
    s = s.replace("import 'package:flutter/material.dart';",
                  "import 'package:flutter/material.dart';\nimport 'ramadan_reminder_settings_screen.dart';", 1)
anchor = "          OutlinedButton.icon(\n            icon: const Icon(Icons.calendar_month_outlined),"
if "RamadanReminderSettingsScreen(" not in s:
    button = """          OutlinedButton.icon(
            icon: const Icon(Icons.notifications_active_outlined),
            label: const Text('সেহরি ও ইফতারের অ্যালার্ম সেটিংস'),
            onPressed: () => Navigator.of(context).push(MaterialPageRoute(
              builder: (_) => RamadanReminderSettingsScreen(districtName: _district),
            )),
          ),
          const SizedBox(height: 8),
"""
    if anchor not in s: raise SystemExit("Ramadan calendar button anchor missing")
    s = s.replace(anchor, button + anchor, 1)
home.write_text(s, encoding="utf-8")

manifest = root / "android/app/src/main/AndroidManifest.xml"
if manifest.exists():
    m = manifest.read_text(encoding="utf-8")
    permission = '<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />'
    if permission not in m:
        marker = '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />'
        m = m.replace(marker, marker + "\n    " + permission, 1) if marker in m else m.replace("</manifest>", "    " + permission + "\n</manifest>", 1)
        manifest.write_text(m, encoding="utf-8")

print("Added Ramadan reminder UI and independent exact notification scheduling.")
