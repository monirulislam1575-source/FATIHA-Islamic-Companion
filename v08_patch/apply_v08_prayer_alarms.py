from pathlib import Path
import re
import shutil
root = Path("source/fatiha_android")
pubspec = root / "pubspec.yaml"
p = pubspec.read_text(encoding="utf-8")
deps = []
if "  flutter_local_notifications:" not in p: deps.append("  flutter_local_notifications: ^19.4.2")
if "  timezone:" not in p: deps.append("  timezone: ^0.10.1")
if deps:
    if "dependencies:\n" not in p: raise SystemExit("Could not find dependencies section")
    p = p.replace("dependencies:\n", "dependencies:\n" + "\n".join(deps) + "\n", 1)
pubspec.write_text(p, encoding="utf-8")

# Configure the exact approved FATIHA logo as the Android launcher icon.
(root / "assets").mkdir(parents=True, exist_ok=True)
shutil.copyfile("v08_patch/assets/fatiha_launcher.jpg", root / "assets/fatiha_launcher.jpg")
p = pubspec.read_text(encoding="utf-8")
if "  flutter_launcher_icons:" not in p:
    if "dev_dependencies:\n" in p:
        p = p.replace("dev_dependencies:\n", "dev_dependencies:\n  flutter_launcher_icons: ^0.14.4\n", 1)
    else:
        p += "\ndev_dependencies:\n  flutter_launcher_icons: ^0.14.4\n"
if "flutter_launcher_icons:\n" not in p:
    p += "\nflutter_launcher_icons:\n  android: true\n  ios: false\n  image_path: \"v08_patch/assets/fatiha_launcher.jpg\"\n  adaptive_icon_background: \"#006B3C\"\n  adaptive_icon_foreground: \"v08_patch/assets/fatiha_launcher.jpg\"\n"
pubspec.write_text(p, encoding="utf-8")

screen = root / "lib/screens/prayer_times_screen.dart"
s = screen.read_text(encoding="utf-8")
imports = [
"import 'package:flutter_local_notifications/flutter_local_notifications.dart';",
"import 'package:timezone/data/latest.dart' as tzdata;",
"import 'package:timezone/timezone.dart' as tz;",
]
for imp in imports:
    if imp not in s: s = s.replace("import 'package:flutter/material.dart';", "import 'package:flutter/material.dart';\n" + imp, 1)

old = """  bool offline = false;

  @override
  void initState() { super.initState(); restoreCache(); }"""
new = """  bool offline = false;
  final FlutterLocalNotificationsPlugin _notifications = FlutterLocalNotificationsPlugin();
  bool _notificationsReady = false;
  final Map<String, bool> _alarmEnabled = {
    'Fajr': false, 'Dhuhr': false, 'Asr': false, 'Maghrib': false, 'Isha': false,
  };
  static const Map<String, String> _alarmNames = {
    'Fajr': 'ফজর', 'Dhuhr': 'যোহর', 'Asr': 'আসর', 'Maghrib': 'মাগরিব', 'Isha': 'ইশা',
  };
  static const Map<String, int> _alarmIds = {
    'Fajr': 2101, 'Dhuhr': 2102, 'Asr': 2103, 'Maghrib': 2104, 'Isha': 2105,
  };

  @override
  void initState() {
    super.initState();
    _initializePrayerAlarms();
    restoreCache();
  }

  Future<void> _initializePrayerAlarms() async {
    try {
      tzdata.initializeTimeZones();
      tz.setLocalLocation(tz.getLocation('Asia/Dhaka'));
      const android = AndroidInitializationSettings('@mipmap/ic_launcher');
      await _notifications.initialize(const InitializationSettings(android: android));
      _notificationsReady = true;
      final prefs = await SharedPreferences.getInstance();
      for (final key in _alarmNames.keys) {
        _alarmEnabled[key] = prefs.getBool('fatiha_alarm_$key') ?? false;
      }
      if (mounted) setState(() {});
      await _scheduleEnabledAlarms();
    } catch (e) {
      debugPrint('Prayer alarm initialization failed: $e');
    }
  }

  Future<bool> _requestNotificationPermission() async {
    final android = _notifications.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    final granted = await android?.requestNotificationsPermission();
    return granted ?? true;
  }

  Future<void> _setPrayerAlarm(String key, bool enabled) async {
    if (enabled) {
      if (!_notificationsReady) await _initializePrayerAlarms();
      final granted = await _requestNotificationPermission();
      if (!granted) {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('নোটিফিকেশন অনুমতি বন্ধ আছে। ফোনের Settings > Apps > FATIHA > Notifications থেকে চালু করুন।')),
        );
        return;
      }
      if (!times.containsKey(key)) {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('আগে আজকের নামাজের সময়সূচি লোড করুন, তারপর অ্যালার্ম চালু করুন।')),
        );
        return;
      }
    }
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('fatiha_alarm_$key', enabled);
    if (!mounted) return;
    setState(() => _alarmEnabled[key] = enabled);
    if (!enabled) {
      await _notifications.cancel(_alarmIds[key]!);
    } else {
      await _scheduleOneAlarm(key);
    }
  }

  Future<void> _scheduleEnabledAlarms() async {
    if (!_notificationsReady || times.isEmpty) return;
    for (final key in _alarmNames.keys) {
      if (_alarmEnabled[key] == true) await _scheduleOneAlarm(key);
    }
  }

  Future<void> _scheduleOneAlarm(String key) async {
    final raw = times[key];
    if (!_notificationsReady || raw == null || _alarmEnabled[key] != true) return;
    final parts = raw.split(':');
    if (parts.length < 2) return;
    final hour = int.tryParse(parts[0]);
    final minute = int.tryParse(parts[1].substring(0, 2));
    if (hour == null || minute == null || hour > 23 || minute > 59) return;
    final now = tz.TZDateTime.now(tz.local);
    var scheduled = tz.TZDateTime(tz.local, now.year, now.month, now.day, hour, minute);
    if (!scheduled.isAfter(now)) scheduled = scheduled.add(const Duration(days: 1));
    const details = NotificationDetails(
      android: AndroidNotificationDetails(
        'fatiha_prayer_reminders',
        'নামাজের অ্যালার্ম',
        channelDescription: 'নির্বাচিত ওয়াক্তে সংক্ষিপ্ত শব্দসহ নামাজের নোটিফিকেশন',
        importance: Importance.high,
        priority: Priority.high,
        playSound: true,
      ),
    );
    await _notifications.zonedSchedule(
      _alarmIds[key]!,
      _alarmNames[key]! + '-এর ওয়াক্ত হয়েছে',
      'এখন ' + _alarmNames[key]! + ' নামাজের সময়।',
      scheduled,
      details,
      androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle,
      matchDateTimeComponents: DateTimeComponents.time,
    );
  }"""
if old not in s: raise SystemExit("Prayer screen state/init insertion anchor not found")
s = s.replace(old, new, 1)

# Reschedule after restoring cached times.
s = s.replace(
"""      });
    } catch (_) {}
  }

  Future<void> loadGps()""",
"""      });
      await _scheduleEnabledAlarms();
    } catch (_) {}
  }

  Future<void> loadGps()""", 1)

# Reschedule after a successful API refresh.
s = s.replace(
"""        status = lat != null ? 'ফোনের GPS অবস্থান অনুযায়ী সময়সূচি পাওয়া গেছে।' : '$district জেলা অনুযায়ী সময়সূচি পাওয়া গেছে।';
      });
    } catch (e) {""",
"""        status = lat != null ? 'ফোনের GPS অবস্থান অনুযায়ী সময়সূচি পাওয়া গেছে।' : '$district জেলা অনুযায়ী সময়সূচি পাওয়া গেছে।';
      });
      await _scheduleEnabledAlarms();
    } catch (e) {""", 1)

anchor = """        const SizedBox(height:10),
        Container(
          padding:const EdgeInsets.all(12),"""
alarm_ui = """        if(times.isNotEmpty) ...[
          const SizedBox(height:12),
          Card(child: Padding(
            padding: const EdgeInsets.fromLTRB(14, 12, 14, 8),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              const Row(children: [
                Icon(Icons.notifications_active_outlined, color: FatihaColors.forest),
                SizedBox(width:8),
                Text('নামাজের অ্যালার্ম ও নোটিফিকেশন', style: TextStyle(fontWeight:FontWeight.bold, fontSize:15)),
              ]),
              const SizedBox(height:4),
              const Text('প্রতিটি ওয়াক্ত আলাদাভাবে চালু বা বন্ধ করুন। সংক্ষিপ্ত নোটিফিকেশন সাউন্ড বাজবে।',
                style:TextStyle(fontSize:11, color:FatihaColors.muted)),
              for (final key in _alarmNames.keys)
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  dense: true,
                  title: Text(_alarmNames[key]!, style: const TextStyle(fontWeight:FontWeight.w600)),
                  subtitle: Text(times[key] ?? '--:--'),
                  value: _alarmEnabled[key] ?? false,
                  onChanged: (value) => _setPrayerAlarm(key, value),
                  activeColor: FatihaColors.emerald,
                ),
            ]),
          )),
        ],
"""
if "নামাজের অ্যালার্ম ও নোটিফিকেশন" not in s:
    if anchor not in s: raise SystemExit("Alarm UI insertion anchor not found")
    s = s.replace(anchor, alarm_ui + anchor, 1)
screen.write_text(s, encoding="utf-8")

manifest = root / "android/app/src/main/AndroidManifest.xml"
m = manifest.read_text(encoding="utf-8")
if "android.permission.POST_NOTIFICATIONS" not in m:
    m = re.sub(r"(<manifest[^>]*>)", r"\1\n    <uses-permission android:name=\"android.permission.POST_NOTIFICATIONS\" />\n    <uses-permission android:name=\"android.permission.RECEIVE_BOOT_COMPLETED\" />", m, count=1)
if "ScheduledNotificationReceiver" not in m:
    receiver = """
        <receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationReceiver" />
        <receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationBootReceiver">
            <intent-filter>
                <action android:name="android.intent.action.BOOT_COMPLETED" />
                <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
                <action android:name="android.intent.action.QUICKBOOT_POWERON" />
            </intent-filter>
        </receiver>
"""
    m = m.replace("</application>", receiver + "    </application>", 1)
manifest.write_text(m, encoding="utf-8")
print("Applied five independent daily prayer alarms, notification permission, and reboot rescheduling receivers.")
