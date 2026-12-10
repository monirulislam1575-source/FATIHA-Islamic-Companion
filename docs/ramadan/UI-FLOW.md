# Ramadan screens — UI flow

## Entry point
Add a “রমজান” tile to the existing home/quick-access area without changing the five-section bottom navigation or removing existing shortcuts.

## Ramadan home
- Emerald/ivory/gold visual language, consistent with FATIHA.
- Selected district and “জেলা পরিবর্তন” action.
- Current Ramadan day and Gregorian date (only when timetable dates are confirmed).
- Two prominent cards: “সেহরির শেষ সময়” and “ইফতারের সময়”.
- Source label: “বাংলাদেশ ইসলামিক ফাউন্ডেশন — যাচাইকৃত সময়সূচি”.
- If no reviewed official data exists: show a clear unavailable state, not guessed times.

## Calendar
- Month grid/list with Ramadan day, date, Sehri end and Iftar.
- Today highlight only when the Gregorian date is inside the imported timetable range.
- Day details show source page and verification state.

## Reminder settings
- Sehri reminder toggle (default off until user enables it); fixed lead time 5 minutes.
- Iftar alert toggle (default off until user enables it); exact published time.
- Explain notification and exact-alarm permissions before requesting them.
- Display next scheduled event and selected district.
- Do not alter Fajr/Dhuhr/Asr/Maghrib/Isha prayer alarm preferences.

## Accessibility and safety
- Bengali-first labels, scalable text, large touch targets.
- Use local cached data after first verified import.
- Clearly identify stale/missing data and never silently substitute a calculated timetable.
