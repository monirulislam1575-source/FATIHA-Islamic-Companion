# FATIHA Ramadan Module — 1448 AH / 2027

Status: Ramadan UI, guide, calendar shell and independent reminder scheduler exist. The Bangladesh Islamic Foundation has published the 1448 AH / 2027 timetable. Eight division-wise PDF documents have been identified; district rows are being transcribed and independently checked before app publication.

## Verified official source documents

The PDFs are hosted in the Ministry of Religious Affairs / Islamic Foundation document storage and identify `www.islamicfoundation.gov.bd` in their headers.

| Division | Official PDF |
|---|---|
| Dhaka | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/ef29291d-9e09-4deb-8e80-f1cffe2ac85c.pdf |
| Chattogram | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/d06e5326-1be8-4aec-8f17-281eff44d328.pdf |
| Khulna | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/a52785c1-2904-426a-ace9-970cb8ee7eb6.pdf |
| Rajshahi | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/abc8e55f-675b-43b6-a7d6-0ecf5fdd668d.pdf |
| Rangpur | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/dfc60e84-cbf5-4089-9f99-1771bfd89a63.pdf |
| Barishal | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/075b7be0-9ba3-409a-a7e0-02789710077c.pdf |
| Sylhet | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/a304ac5f-c7a9-4419-9375-5c6f9396eb66.pdf |
| Mymensingh | https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-islamicfoundation/2026/11/b66223a5-57d9-467d-9141-3d11d873cb9d.pdf |

The timetable was reported by The Daily Star on 17 December 2026; the current official division PDF links are cross-checked against that publication. The expected first fasting day in the timetable is 9 February 2027, subject to the national moon-sighting announcement.

## Product rules
- Use only Bangladesh Islamic Foundation's official district-specific rows.
- Never generate, extrapolate, or label calculated times as official Foundation times.
- Store source document URL, publication date, retrieval date, issuing office, district coverage, and a checksum for each imported timetable.
- A district is publishable only after all 30 daily rows are manually checked against its original PDF page.
- Keep Sehri end, Fajr adhan, and Iftar as three separate fields. The Foundation's note explains district-wide times are taken from different geographic edges; do not derive one from another.
- If an official row is not yet imported and reviewed, show an unavailable/review-in-progress state.
- Keep the existing prayer-time and prayer-alarm modules independent; Ramadan reminders use their own IDs.
- All times are Bangladesh local time (Asia/Dhaka), stored as local wall-clock values with Ramadan date and district.

## Implementation status
- Ramadan home, 64-district selector, guide, calendar screen and reminder settings are present.
- Independent Sehri (5 minutes before published end) and Iftar reminder scheduler is present.
- A build-time importer now creates `assets/data/ramadan/1448.json`; the fail-closed repository returns a district only when all 30 sequential rows are marked reviewed and validate.
- Dhaka district is the first imported set: 30 daily rows, each carrying separate Sehri-end, Fajr-adhan and Iftar values transcribed from page 6 of the currently linked official Dhaka division PDF (the 17 December publication). The remaining 63 districts are not yet imported and must remain unavailable in the app.
- The importer and documentation are committed to the Ramadan feature branch. This is source-code work only: no new APK or CI run has yet verified this change.

## Validation checklist
- Exactly 64 districts, each mapped to its official PDF and page.
- Exactly 30 rows per district; correct dates from 9 February to 10 March 2027.
- Sehri, Fajr and Iftar strings are valid 24-hour local times.
- No missing, duplicate, out-of-order, or silently interpolated rows.
- Cross-check every imported row against the PDF.
- Test district switching, offline loading, reminder toggles, reboot rescheduling, and Android notification/exact-alarm permission behavior.

## Official note about district-wide times
The Foundation states that Sehri end uses the eastern edge's Subh Sadiq time, while Fajr adhan and Iftar use the western edge's times. Preserve all values exactly as printed in each district's PDF.
