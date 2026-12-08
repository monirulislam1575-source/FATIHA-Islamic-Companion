from pathlib import Path
root = Path("source/fatiha_android")

p = root / "pubspec.yaml"
s = p.read_text(encoding="utf-8")
if "flutter_compass:" not in s:
    s = s.replace("  audioplayers: ^6.5.0\n", "  audioplayers: ^6.5.0\n  flutter_compass: ^0.8.1\n  geolocator: ^14.1.2\n")
p.write_text(s, encoding="utf-8")

p = root / "android/app/src/main/AndroidManifest.xml"
s = p.read_text(encoding="utf-8")
marker = '    <uses-permission android:name="android.permission.INTERNET" />'
if "android.permission.ACCESS_FINE_LOCATION" not in s:
    if marker not in s:
        raise SystemExit("Manifest insertion point missing")
    s = s.replace(marker, marker + '\n    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />\n    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />', 1)
p.write_text(s, encoding="utf-8")

screen = r'''import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter_compass/flutter_compass.dart';
import 'package:geolocator/geolocator.dart';
import '../theme/app_theme.dart';

class QiblaCompassScreen extends StatefulWidget {
  const QiblaCompassScreen({super.key});
  @override
  State<QiblaCompassScreen> createState() => _QiblaCompassScreenState();
}

class _QiblaCompassScreenState extends State<QiblaCompassScreen> {
  static const double kaabaLat = 21.422487;
  static const double kaabaLon = 39.826206;
  Position? position;
  double? bearing;
  bool loading = false;
  String? error;

  Future<void> locate() async {
    if (loading) return;
    setState(() { loading = true; error = null; });
    try {
      if (!await Geolocator.isLocationServiceEnabled()) {
        throw Exception('ফোনের Location/GPS চালু করে আবার চেষ্টা করুন।');
      }
      var permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }
      if (permission == LocationPermission.denied) {
        throw Exception('কিবলার দিক নির্ণয়ের জন্য Location অনুমতি প্রয়োজন।');
      }
      if (permission == LocationPermission.deniedForever) {
        throw Exception('Location অনুমতি বন্ধ। অ্যাপ সেটিংস থেকে অনুমতি দিন।');
      }
      final current = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(
          accuracy: LocationAccuracy.high,
          timeLimit: Duration(seconds: 25),
        ),
      );
      final direction = Geolocator.bearingBetween(
        current.latitude, current.longitude, kaabaLat, kaabaLon,
      );
      if (!mounted) return;
      setState(() {
        position = current;
        bearing = (direction + 360) % 360;
        loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() { loading = false; error = e.toString().replaceFirst('Exception: ', ''); });
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('কিবলা কম্পাস')),
    body: SafeArea(child: ListView(
      padding: const EdgeInsets.all(20),
      children: [
        const Text('কাবা শরিফের দিক নির্ণয়', textAlign: TextAlign.center,
          style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
        const SizedBox(height: 8),
        const Text('সঠিক দিক পেতে ফোনটি সমতল রাখুন এবং চুম্বক/ধাতব বস্তু থেকে দূরে রাখুন।',
          textAlign: TextAlign.center, style: TextStyle(color: FatihaColors.muted)),
        const SizedBox(height: 24),
        if (bearing == null)
          Column(children: [
            const Icon(Icons.explore_outlined, size: 110, color: FatihaColors.gold),
            const SizedBox(height: 18),
            FilledButton.icon(
              onPressed: loading ? null : locate,
              icon: loading ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2)) : const Icon(Icons.my_location),
              label: Text(loading ? 'অবস্থান নির্ণয় হচ্ছে…' : 'আমার কিবলার দিক নির্ণয় করুন'),
            ),
          ])
        else
          StreamBuilder<CompassEvent>(
            stream: FlutterCompass.events,
            builder: (context, snapshot) {
              final heading = snapshot.data?.heading;
              if (heading == null) {
                return const Padding(
                  padding: EdgeInsets.all(30),
                  child: Text('এই ফোনে কম্পাস সেন্সর পাওয়া যাচ্ছে না। সেন্সর-সমর্থিত ডিভাইসে চেষ্টা করুন।',
                    textAlign: TextAlign.center),
                );
              }
              final relative = (bearing! - heading + 360) % 360;
              return Column(children: [
                SizedBox(width: 280, height: 280, child: Stack(
                  alignment: Alignment.center,
                  children: [
                    Container(width: 260, height: 260,
                      decoration: BoxDecoration(shape: BoxShape.circle, color: FatihaColors.mist,
                        border: Border.all(color: FatihaColors.gold, width: 5))),
                    const Positioned(top: 14, child: Text('উত্তর', style: TextStyle(fontWeight: FontWeight.bold))),
                    const Positioned(bottom: 14, child: Text('দক্ষিণ')),
                    const Positioned(left: 14, child: Text('পশ্চিম')),
                    const Positioned(right: 14, child: Text('পূর্ব')),
                    Transform.rotate(angle: relative * math.pi / 180,
                      child: const Align(alignment: Alignment.topCenter,
                        child: Padding(padding: EdgeInsets.only(top: 48),
                          child: Icon(Icons.navigation, size: 100, color: FatihaColors.forest)))),
                    Container(width: 16, height: 16,
                      decoration: const BoxDecoration(color: FatihaColors.gold, shape: BoxShape.circle)),
                  ],
                )),
                const SizedBox(height: 18),
                Text('কিবলার দিক: ' + bearing!.round().toString() + '°',
                  style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
                Text('ফোন ঘোরানোর নির্দেশক: ' + relative.round().toString() + '°',
                  style: const TextStyle(color: FatihaColors.muted)),
                Text('কম্পাস হেডিং: ' + heading.round().toString() + '°',
                  style: const TextStyle(color: FatihaColors.muted)),
              ]);
            },
          ),
        if (position != null)
          Padding(padding: const EdgeInsets.only(top: 12),
            child: Text('অবস্থান: ' + position!.latitude.toStringAsFixed(4) + ', ' + position!.longitude.toStringAsFixed(4),
              textAlign: TextAlign.center, style: const TextStyle(fontSize: 12, color: FatihaColors.muted))),
        if (bearing != null)
          TextButton.icon(onPressed: loading ? null : locate, icon: const Icon(Icons.refresh), label: const Text('অবস্থান আবার নির্ণয় করুন')),
        if (error != null) ...[
          const SizedBox(height: 12),
          Text(error!, textAlign: TextAlign.center, style: const TextStyle(color: Colors.red)),
          if (error!.contains('অ্যাপ সেটিংস'))
            TextButton(onPressed: Geolocator.openAppSettings, child: const Text('অ্যাপ সেটিংস খুলুন')),
          OutlinedButton(onPressed: loading ? null : locate, child: const Text('আবার চেষ্টা করুন')),
        ],
        const SizedBox(height: 18),
        const Text('দ্রষ্টব্য: কম্পাসের নির্ভুলতা ফোনের সেন্সর ও আশপাশের চৌম্বকীয় প্রভাবের ওপর নির্ভর করে। প্রয়োজনে ফোনটি ৮ আকৃতিতে নেড়ে ক্যালিব্রেট করুন।',
          textAlign: TextAlign.center, style: TextStyle(fontSize: 12, color: FatihaColors.muted)),
      ],
    )),
  );
}
'''
(root / "lib/screens/qibla_compass_screen.dart").write_text(screen, encoding="utf-8")

p = root / "lib/screens/home_screen.dart"
s = p.read_text(encoding="utf-8")
if "qibla_compass_screen.dart" not in s:
    s = s.replace("import 'tasbih_counter_screen.dart';", "import 'tasbih_counter_screen.dart';\nimport 'qibla_compass_screen.dart';")
old = "_QuickTile(icon: Icons.explore, title: 'কিবলা\\nকম্পাস', subtitle: 'দিক নির্ণয়'),"
new = "_QuickTile(icon: Icons.explore, title: 'কিবলা\\nকম্পাস', subtitle: 'দিক নির্ণয়', onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const QiblaCompassScreen()))),"
if old in s:
    s = s.replace(old, new, 1)
elif "QiblaCompassScreen()" not in s:
    raise SystemExit("Qibla quick tile not found")
p.write_text(s, encoding="utf-8")
print("Qibla compass implementation applied.")
