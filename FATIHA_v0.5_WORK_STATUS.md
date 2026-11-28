# FATIHA v0.5 — Work status

Branch: v0.5-daily-adhkar
Base: main (unchanged)

## Changes committed
- Added a separate v0.5 patch area; the main branch has not been changed.
- Added an idempotent starter-content seed for three source-referenced adhkar:
  - Bedtime dua — Sahih al-Bukhari 6312
  - Dua on waking — Sahih al-Bukhari 6312
  - Sayyid al-Istighfar — Sahih al-Bukhari 6306
- Added a patch script that upgrades the local database version to 3, seeds only missing entries, expands search to Arabic/transliteration/source fields, and adds the waking-up category.
- Added a dedicated v0.5 Android CI workflow. It does not contain the v0.4 workflow's audio-control source edits.

## Data safety
The seed checks title plus source reference before inserting, so it does not overwrite existing records or user edits. Existing user content and favorites are retained. No audio or Qibla source changes are included in the v0.5 patch.

## Verification status
The GitHub commits were accepted. Flutter analysis, tests, Android build, and device testing have not yet been confirmed. The v0.5 Actions run must complete successfully before an APK can be claimed as built.
