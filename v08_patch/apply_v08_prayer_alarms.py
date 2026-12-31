from pathlib import Path
import re
import shutil
root = Path("source/fatiha_android")
pubspec = root / "pubspec.yaml"
screen_check = root / "lib/screens/prayer_times_screen.dart"
manifest_check = root / "android/app/src/main/AndroidManifest.xml"
if (screen_check.exists() and pubspec.exists() and manifest_check.exists()
        and "_initializePrayerAlarms()" in screen_check.read_text(encoding="utf-8")
        and "flutter_local_notifications:" in pubspec.read_text(encoding="utf-8")
        and "ScheduledNotificationBootReceiver" in manifest_check.read_text(encoding="utf-8")):
    print("Prayer alarms, notification dependencies, and reboot receiver are already installed; keeping existing implementation.")
    raise SystemExit(0)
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
    p += "\nflutter_launcher_icons:\n  android: true\n  ios: false\n  image_path: \"assets/fatiha_launcher.jpg\"\n  adaptive_icon_background: \"#006B3C\"\n  adaptive_icon_foreground: \"assets/fatiha_launcher.jpg\"\n"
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
# Edit the generated manifest as XML (not regex/string insertion) so it remains
# well-formed regardless of Flutter template formatting.
import xml.etree.ElementTree as ET
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
android_ns = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
manifest_root = tree.getroot()
if manifest_root.tag != "manifest":
    raise SystemExit("Unexpected AndroidManifest root element")
permissions = {
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.RECEIVE_BOOT_COMPLETED",
    # Required by the foreground live Qibla compass and GPS-based prayer times.
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_FINE_LOCATION",
}
existing_permissions = {
    node.get(android_ns + "name")
    for node in manifest_root.findall("uses-permission")
}
for permission in sorted(permissions - existing_permissions):
    ET.SubElement(manifest_root, "uses-permission", {android_ns + "name": permission})
application = manifest_root.find("application")
if application is None:
    raise SystemExit("AndroidManifest has no application element")
receiver_names = {
    node.get(android_ns + "name")
    for node in application.findall("receiver")
}
scheduled_receiver = "com.dexterous.flutterlocalnotifications.ScheduledNotificationReceiver"
boot_receiver = "com.dexterous.flutterlocalnotifications.ScheduledNotificationBootReceiver"
if scheduled_receiver not in receiver_names:
    ET.SubElement(application, "receiver", {
        android_ns + "exported": "false",
        android_ns + "name": scheduled_receiver,
    })
if boot_receiver not in receiver_names:
    receiver = ET.SubElement(application, "receiver", {
        android_ns + "exported": "false",
        android_ns + "name": boot_receiver,
    })
    intent_filter = ET.SubElement(receiver, "intent-filter")
    for action_name in (
        "android.intent.action.BOOT_COMPLETED",
        "android.intent.action.MY_PACKAGE_REPLACED",
        "android.intent.action.QUICKBOOT_POWERON",
    ):
        ET.SubElement(intent_filter, "action", {android_ns + "name": action_name})
ET.indent(tree, space="    ")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
# Fail immediately if the final manifest is malformed.
ET.parse(manifest)
print("AndroidManifest.xml parsed successfully after adding notification permissions and receivers.")
print("Applied five independent daily prayer alarms, notification permission, and reboot rescheduling receivers.")
