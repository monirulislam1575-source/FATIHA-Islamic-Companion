import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter_compass/flutter_compass.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';
import '../theme/app_theme.dart';

class QiblaCompassScreen extends StatefulWidget {
  const QiblaCompassScreen({super.key});
  @override
  State<QiblaCompassScreen> createState() => _QiblaCompassScreenState();
}

class _QiblaCompassScreenState extends State<QiblaCompassScreen> {
  static const _kaaba = LatLng(21.422487, 39.826206);
  Position? _position;
  double? _bearing, _distance;
  bool _loading = false;
  String? _error;

  Future<void> _locate() async {
    if (_loading) return;
    setState(() { _loading = true; _error = null; });
    try {
      if (!await Geolocator.isLocationServiceEnabled()) {
        throw Exception('ফোনের Location/GPS চালু করুন।');
      }
      var permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied || permission == LocationPermission.deniedForever) {
        throw Exception('কিবলার দিক জানতে Location অনুমতি প্রয়োজন।');
      }
      final p = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(accuracy: LocationAccuracy.high, timeLimit: Duration(seconds: 25)),
      );
      final b = Geolocator.bearingBetween(p.latitude, p.longitude, _kaaba.latitude, _kaaba.longitude);
      final d = Geolocator.distanceBetween(p.latitude, p.longitude, _kaaba.latitude, _kaaba.longitude) / 1000;
      if (!mounted) return;
      setState(() { _position = p; _bearing = (b + 360) % 360; _distance = d; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _loading = false; _error = e.toString().replaceFirst('Exception: ', ''); });
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('কিবলা কম্পাস')),
    body: SafeArea(child: _position == null ? _locationPrompt() :
      StreamBuilder<CompassEvent>(
        stream: FlutterCompass.events,
        builder: (context, snapshot) {
          final heading = snapshot.data?.heading;
          if (heading == null) return const Center(child: Text('এই ফোনে কম্পাস সেন্সর পাওয়া যাচ্ছে না।'));
          final relative = (_bearing! - heading + 360) % 360;
          return ListView(
            padding: const EdgeInsets.fromLTRB(14, 12, 14, 22),
            children: [
              _routeMap(_position!),
              const SizedBox(height: 8),
              Text('আপনার অবস্থান থেকে কাবা শরিফ', textAlign: TextAlign.center,
                style: TextStyle(color: FatihaColors.muted, fontSize: 13)),
              const SizedBox(height: 16),
              Center(child: _compass(heading, relative)),
              const SizedBox(height: 16),
              Text('ভৌগোলিক উত্তর থেকে ${_bearing!.round()}°', textAlign: TextAlign.center,
                style: const TextStyle(fontSize: 23, fontWeight: FontWeight.bold, color: FatihaColors.emerald)),
              const SizedBox(height: 5),
              Text('কাবা থেকে দূরত্ব ${_distance!.toStringAsFixed(1)} কিমি', textAlign: TextAlign.center,
                style: TextStyle(fontSize: 16, color: FatihaColors.muted)),
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(color: FatihaColors.mist, borderRadius: BorderRadius.circular(16)),
                child: Text('ফোনের দিক: ${heading.round()}°   •   কিবলার দিকে ঘুরুন: ${relative.round()}°',
                  textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w600)),
              ),
              TextButton.icon(onPressed: _loading ? null : _locate,
                icon: const Icon(Icons.my_location), label: const Text('অবস্থান আবার নির্ণয় করুন')),
              Text('নির্ভুলতার জন্য ফোন সমতল রাখুন এবং চুম্বকীয় বস্তু থেকে দূরে থাকুন।',
                textAlign: TextAlign.center, style: TextStyle(fontSize: 12, color: FatihaColors.muted)),
            ],
          );
        },
      )),
  );

  Widget _locationPrompt() => Center(child: Padding(
    padding: const EdgeInsets.all(24),
    child: Column(mainAxisSize: MainAxisSize.min, children: [
      const Icon(Icons.explore, size: 76, color: FatihaColors.gold),
      const SizedBox(height: 16),
      const Text('আপনার অবস্থান থেকে কিবলার দিক জানতে Location চালু করুন।', textAlign: TextAlign.center),
      const SizedBox(height: 16),
      FilledButton.icon(
        onPressed: _loading ? null : _locate,
        icon: _loading ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2)) : const Icon(Icons.my_location),
        label: Text(_loading ? 'অবস্থান নির্ণয় হচ্ছে…' : 'কিবলার দিক নির্ণয় করুন'),
      ),
      if (_error != null) ...[
        const SizedBox(height: 12), Text(_error!, textAlign: TextAlign.center, style: const TextStyle(color: Colors.red)),
        TextButton(onPressed: Geolocator.openAppSettings, child: const Text('অ্যাপ সেটিংস')),
      ],
    ]),
  ));

  Widget _compass(double heading, double relative) {
    const size = 330.0;
    final markerRadius = size / 2 - 43;
    final a = relative * math.pi / 180;
    final c = Offset(size / 2 + math.sin(a) * markerRadius, size / 2 - math.cos(a) * markerRadius);
    return SizedBox(width: size, height: size, child: Stack(children: [
      Positioned.fill(child: Transform.rotate(
        angle: -heading * math.pi / 180,
        child: CustomPaint(painter: _DialPainter()),
      )),
      Positioned(left: c.dx - 29, top: c.dy - 29, child: Container(
        width: 58, height: 58, padding: const EdgeInsets.all(6),
        decoration: BoxDecoration(color: const Color(0xFFFFFDF5), shape: BoxShape.circle,
          border: Border.all(color: FatihaColors.emerald, width: 2.5),
          boxShadow: const [BoxShadow(color: Color(0x22000000), blurRadius: 8, offset: Offset(0, 3))]),
        child: Image.asset('assets/images/kaaba.webp', fit: BoxFit.contain),
      )),
      const Center(child: Icon(Icons.circle, size: 13, color: FatihaColors.gold)),
    ]));
  }

  Widget _routeMap(Position p) {
    final user = LatLng(p.latitude, p.longitude);
    final center = LatLng((p.latitude + _kaaba.latitude) / 2, (p.longitude + _kaaba.longitude) / 2);
    return ClipRRect(borderRadius: BorderRadius.circular(18), child: SizedBox(height: 158,
      child: FlutterMap(
        options: MapOptions(initialCenter: center, initialZoom: 2.2),
        children: [
          TileLayer(urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
            userAgentPackageName: 'com.fatiha.fatiha_islamic_companion'),
          PolylineLayer(polylines: [Polyline(points: [user, _kaaba], color: FatihaColors.emerald, strokeWidth: 3.5)]),
          MarkerLayer(markers: [
            Marker(point: user, width: 38, height: 38, child: const Icon(Icons.location_pin, size: 36, color: FatihaColors.emerald)),
            Marker(point: _kaaba, width: 38, height: 38, child: Container(padding: const EdgeInsets.all(5),
              decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle),
              child: Image.asset('assets/images/kaaba.webp'))),
          ]),
          RichAttributionWidget(attributions: [TextSourceAttribution('© OpenStreetMap contributors')]),
        ],
      )));
  }
}

class _DialPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final r = size.width / 2 - 5;
    canvas.drawCircle(center, r, Paint()..color = FatihaColors.emerald);
    canvas.drawCircle(center, r - 8, Paint()..color = const Color(0xFFFFFDF7));
    canvas.drawCircle(center, r - 10, Paint()..color = FatihaColors.gold..style = PaintingStyle.stroke..strokeWidth = 2);
    for (var i = 0; i < 360; i += 5) {
      final a = i * math.pi / 180;
      final major = i % 30 == 0;
      final p1 = Offset(center.dx + math.sin(a) * (r - 15), center.dy - math.cos(a) * (r - 15));
      final p2 = Offset(center.dx + math.sin(a) * (r - (major ? 30 : 21)), center.dy - math.cos(a) * (r - (major ? 30 : 21)));
      canvas.drawLine(p1, p2, Paint()..color = const Color(0xFFB7C8C0)..strokeWidth = major ? 2.4 : 1.1);
    }
    const labels = ['N', 'E', 'S', 'W'];
    for (var i = 0; i < 4; i++) {
      final a = i * math.pi / 2;
      final tp = TextPainter(text: TextSpan(text: labels[i], style: const TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.bold)), textDirection: TextDirection.ltr)..layout();
      tp.paint(canvas, Offset(center.dx + math.sin(a) * (r - 22) - tp.width / 2, center.dy - math.cos(a) * (r - 22) - tp.height / 2));
    }
  }
  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
