from pathlib import Path
import json

root = Path("source/fatiha_android")
feature = root / "lib/features/ramadan"
assets = root / "assets/data/ramadan"
assets.mkdir(parents=True, exist_ok=True)

source_urls = {
  "Dhaka": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/ef29291d-9e09-4deb-8e80-f1cffe2ac85c.pdf",
  "Chattogram": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/d06e5326-1be8-4aec-8f17-281eff44d328.pdf",
  "Khulna": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/a52785c1-2904-426a-ace9-970cb8ee7eb6.pdf",
  "Rajshahi": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/abc8e55f-675b-43b6-a7d6-0ecf5fdd668d.pdf",
  "Rangpur": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/dfc60e84-cbf5-4089-9f99-1771bfd89a63.pdf",
  "Barishal": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/075b7be0-9ba3-409a-a7e0-02789710077c.pdf",
  "Sylhet": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/a304ac5f-c7a9-4419-9375-5c6f9396eb66.pdf",
  "Mymensingh": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/b66223a5-57d9-467d-9141-3d11d873cb9d.pdf",
}
dataset = {
  "hijri_year": 1448,
  "gregorian_year": 2027,
  "timezone": "Asia/Dhaka",
  "authority": "Islamic Foundation Bangladesh",
  "source": {
    "document_title": "সাহরী-ইফতারের সময়সূচি — পবিত্র মাহে রমযান ১৪৪৮ হিজরী, ২০২৭ খ্রিষ্টাব্দ",
    "source_url": "https://www.islamicfoundation.gov.bd/",
    "published_at": "2026-12-15",
    "retrieved_at": "2026-12-23T00:00:00+06:00",
    "verification_status": "pending_review",
    "review_note": "আটটি বিভাগীয় PDF শনাক্ত হয়েছে। প্রতিটি জেলার ৩০ দিনের তথ্য মূল PDF-এর সঙ্গে মিলিয়ে যাচাই না করা পর্যন্ত কোনো সময় অ্যাপে প্রকাশ করা হবে না।",
    "documents": source_urls
  },
  "districts": []
}
(assets / "1448.json").write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")

model = feature / "data/models/ramadan_day.dart"
s = model.read_text(encoding="utf-8")
if "final String? fajrAdhan;" not in s:
    s = s.replace("    this.sourcePage,\n", "    this.sourcePage,\n    this.fajrAdhan,\n")
    s = s.replace("  final int? sourcePage;\n", "  final int? sourcePage;\n  final String? fajrAdhan;\n")
model.write_text(s, encoding="utf-8")

repository = feature / "data/repositories/ramadan_timetable_repository.dart"
repository.write_text("""
import 'dart:convert';
import 'package:flutter/services.dart' show rootBundle;
import '../models/ramadan_day.dart';
import '../models/ramadan_timetable.dart';

/// Only records explicitly reviewed against an Islamic Foundation PDF are exposed.
class RamadanTimetableRepository {
  const RamadanTimetableRepository();

  static const String assetPath = 'assets/data/ramadan/1448.json';

  Future<RamadanTimetable?> getVerifiedTimetable(String districtName) async {
    try {
      final raw = await rootBundle.loadString(assetPath);
      final root = jsonDecode(raw) as Map<String, dynamic>;
      final source = root['source'] as Map<String, dynamic>;
      if (root['hijri_year'] != 1448 ||
          root['gregorian_year'] != 2027 ||
          root['timezone'] != 'Asia/Dhaka' ||
          root['authority'] != 'Islamic Foundation Bangladesh' ||
          source['verification_status'] != 'verified') {
        return null;
      }
      final districts = root['districts'];
      if (districts is! List) return null;
      for (final entry in districts) {
        if (entry is! Map<String, dynamic> ||
            entry['district_name_bn'] != districtName ||
            entry['reviewed'] != true) {
          continue;
        }
        final daysRaw = entry['days'];
        if (daysRaw is! List || daysRaw.length != 30) return null;
        final days = <RamadanDay>[];
        for (var index = 0; index < daysRaw.length; index++) {
          final row = daysRaw[index];
          if (row is! Map<String, dynamic> ||
              row['reviewed'] != true ||
              row['ramadan_day'] != index + 1) return null;
          final date = DateTime.tryParse(row['gregorian_date']?.toString() ?? '');
          final sehri = row['sehri_end']?.toString() ?? '';
          final iftar = row['iftar']?.toString() ?? '';
          final fajr = row['fajr_adhan']?.toString();
          if (date == null || !_validTime(sehri) || !_validTime(iftar) ||
              (fajr != null && !_validTime(fajr))) return null;
          if (date.year != 2027 || (index > 0 && !date.isAfter(days.last.date))) return null;
          days.add(RamadanDay(
            day: index + 1,
            date: date,
            sehriEnd: sehri,
            iftar: iftar,
            fajrAdhan: fajr,
            sourcePage: row['source_page'] is int ? row['source_page'] as int : null,
          ));
        }
        return RamadanTimetable(
          hijriYear: 1448,
          gregorianYear: 2027,
          districtName: districtName,
          verified: true,
          sourceTitle: source['document_title']?.toString() ?? 'ইসলামিক ফাউন্ডেশন বাংলাদেশ',
          days: days,
        );
      }
    } catch (_) {
      // Missing, malformed, or not-yet-imported data must fail closed.
    }
    return null;
  }

  static bool _validTime(String value) =>
      RegExp(r'^([01][0-9]|2[0-3]):[0-5][0-9]$').hasMatch(value);
}
""".lstrip(), encoding="utf-8")

pubspec = root / "pubspec.yaml"
p = pubspec.read_text(encoding="utf-8")
asset_line = "    - assets/data/ramadan/1448.json"
if asset_line not in p:
    newline = chr(10)
    assets_marker = "  assets:" + newline
    if assets_marker in p:
        p = p.replace(assets_marker, assets_marker + asset_line + newline, 1)
    else:
        flutter_marker = "flutter:" + newline
        if flutter_marker not in p:
            raise SystemExit("Flutter section not found; cannot register Ramadan timetable.")
        p = p.replace(flutter_marker, flutter_marker + "  assets:" + newline + asset_line + newline, 1)
pubspec.write_text(p, encoding="utf-8")
print("Installed fail-closed official timetable JSON loader; only 30-row, district-reviewed records can be returned.")
