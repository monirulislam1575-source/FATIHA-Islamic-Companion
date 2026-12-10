# FATIHA Ramadan Module — Foundation

Status: structure/specification only. No official Ramadan timetable has been inserted and no app screen has been wired yet.

## Product rules
- Primary timetable source: Bangladesh Islamic Foundation (Islamic Foundation Bangladesh) published Ramadan timetable / official district-wise notice.
- Never generate, extrapolate, or label calculated times as official Foundation times.
- Store source document URL, publication date, retrieval date, issuing office, district coverage, and a checksum for each imported timetable.
- A timetable row is publishable only after its source and district mapping have been reviewed.
- If an official timetable is not yet available for a year/district, show “সরকারি সময়সূচি এখনো যুক্ত হয়নি”; do not silently fall back to AlAdhan.
- Keep the existing prayer-time and prayer-alarm modules independent; Ramadan Sehri/Iftar reminders must use their own event IDs and must not overwrite the five daily prayer alarms.
- All times are Bangladesh local time (Asia/Dhaka), stored as local wall-clock values with the Ramadan date and district. Do not treat them as UTC timestamps.

## Planned app structure
```
lib/
  features/
    ramadan/
      data/
        models/
          ramadan_day.dart
          ramadan_timetable.dart
          timetable_source.dart
        repositories/
          ramadan_timetable_repository.dart
        importers/
          foundation_timetable_importer.dart
      domain/
        services/
          ramadan_reminder_scheduler.dart
          district_time_resolver.dart
      presentation/
        screens/
          ramadan_home_screen.dart
          ramadan_calendar_screen.dart
        widgets/
          sehri_iftar_card.dart
          ramadan_day_tile.dart
          timetable_source_note.dart
      database/
        ramadan_database_migration.dart
assets/
  data/ramadan/
    districts.json
    timetable-template.csv
docs/ramadan/
  README.md
  timetable-schema.json
  timetable-template.csv
  UI-FLOW.md
```

## First release scope
1. District selection (all 64 Bangladesh districts; district list is metadata, not a substitute for an official time row).
2. Ramadan month overview with day number, Gregorian date, Sehri end, Iftar time.
3. Daily detail and source/verification note.
4. Independent reminders: Sehri reminder 5 minutes before the published Sehri end; Iftar alert at the published Iftar time.
5. Offline cache of the reviewed official timetable.
6. Explicit empty/unavailable state until verified data is imported.

## Import and validation
- Import only from a Foundation-published PDF/notice or a verified official Foundation source.
- Two-person/manual review is recommended for PDF transcription.
- Validate exactly one row per Ramadan date and district; reject duplicate dates, missing times, invalid time strings, and date-order errors.
- Keep source provenance attached to every imported timetable version.
- Do not assume every district has a unique time: preserve the exact official grouping/offsets as published and map districts only after review.

## Reminder behavior
- Sehri reminder: published Sehri end minus 5 minutes.
- Iftar alert: published Iftar time.
- Handle Android notification/exact-alarm permissions transparently.
- Reschedule after reboot, timezone change, district change, timetable update, or reminder-setting change.
- If a reminder time has already passed, do not schedule it for the next day accidentally.
- Use stable IDs scoped by year + district + Ramadan day + event type.

## Not included yet
- No official 2027 timetable data.
- No fabricated sample prayer times.
- No Flutter implementation, database migration, notification registration, or APK build in this foundation commit.
