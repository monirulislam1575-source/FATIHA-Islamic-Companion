# FATIHA v0.8 Implementation Plan

## Scope
Build v0.8 on top of the verified v0.7 baseline. Preserve the existing app identity, theme, audio playback controls, Fadilat content, Dua & Amal, and the homepage-only Fingerprint Tasbih entry point.

## Approved features
1. Prayer timetable and configurable Adhan reminders.
2. Location selection: request device location with clear permission handling; also provide manual Bangladesh district selection. Manual selection remains available if GPS is denied or unavailable.
3. Ramadan home-page entry in the existing Quick Access grid, with a dedicated Ramadan section.
4. Ramadan section: Sehri and Iftar timetable, Ramadan calendar, fasting intention and Iftar duas, Taraweeh guidance, daily Ramadan worship, and Zakat/Sadaqah information.
5. Cache the last successfully loaded timetable for offline viewing and clearly show its date/source.

## Data and religious accuracy
- Prefer official Bangladesh Islamic Foundation district-specific Ramadan timetables when published and available.
- Do not present Dhaka times as if they apply to every district.
- Keep calculation method/source visible for daily prayer times. Do not silently assume a Fiqh convention or calculation method.
- Treat the national moon-sighting announcement as authoritative for the Bangladesh Ramadan start date; allow a date adjustment if the official announcement differs from calculated calendar dates.
- Never fabricate a live timetable when data cannot be verified. Show a clear unavailable/stale-data state instead.

## Implementation sequence
1. Reconstruct the exact v0.7 build input through the existing CI workflow and inspect the full Flutter source and pubspec before editing.
2. Add location permission and manual district selection, with persisted user choice and graceful GPS fallback.
3. Add prayer timetable service/UI and notification scheduling; verify timezone, permission, reboot/reschedule behavior, and notification channel settings.
4. Add Ramadan section and homepage Quick Access tile without moving or changing the existing Tasbih entry.
5. Add district-aware Ramadan timetable data/cache and Ramadan content.
6. Run Dart formatting, Flutter analyze, tests, Android debug build, and inspect generated artifacts.
7. Only after CI passes, provide the APK for real-device validation. Do not call the release complete until the user confirms on-device behavior.

## Acceptance checks
- Existing v0.7 features remain available and functional.
- Tasbih remains reachable only from the homepage Fingerprint tile, not from Dua & Amal.
- GPS denied/unavailable -> manual district selection still works.
- District changes refresh the displayed timetable.
- Notification permission denied -> timetable remains usable and the app explains how to enable alerts.
- Offline mode shows cached data with its last-updated date, never implying it is live.
- Ramadan tile and all Ramadan pages are reachable from the homepage.
